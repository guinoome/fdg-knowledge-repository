package ph.fdg.feis.mpreviewer.data

import ph.fdg.feis.mpreviewer.data.pack.PackJson
import androidx.room.withTransaction
import kotlinx.coroutines.flow.Flow
import ph.fdg.feis.mpreviewer.data.db.AppDatabase
import ph.fdg.feis.mpreviewer.data.db.AttemptEntity
import ph.fdg.feis.mpreviewer.data.db.AttemptItemEntity
import ph.fdg.feis.mpreviewer.data.db.AttemptMode
import ph.fdg.feis.mpreviewer.data.db.AttemptStatus
import ph.fdg.feis.mpreviewer.data.db.FinishReason
import ph.fdg.feis.mpreviewer.data.db.StudyProgressEntity
import ph.fdg.feis.mpreviewer.domain.ExamEngine
import ph.fdg.feis.mpreviewer.domain.ItemOutcome
import ph.fdg.feis.mpreviewer.domain.Question
import ph.fdg.feis.mpreviewer.domain.Score
import ph.fdg.feis.mpreviewer.domain.TimeSource

sealed interface FinishOutcome {
    data class Finished(val attemptId: Long, val score: Score, val reason: String) : FinishOutcome
    data object AlreadyFinished : FinishOutcome
    data object NotFound : FinishOutcome
}

sealed interface AnswerOutcome {
    data object Saved : AnswerOutcome
    /** The time ran out; the attempt has been finalized and nothing more was recorded. */
    data object TimeUp : AnswerOutcome
    /** The attempt is over, or this answer is already checked. */
    data object Closed : AnswerOutcome
}

class AttemptRepository(
    private val db: AppDatabase,
    private val time: TimeSource,
) {
    private val dao = db.attemptDao()
    private val study = db.studyDao()

    val inProgress: Flow<List<AttemptEntity>> = dao.inProgressFlow()
    val finished: Flow<List<AttemptEntity>> = dao.finishedFlow()
    fun attemptFlow(id: Long): Flow<AttemptEntity?> = dao.attemptFlow(id)
    fun itemsFlow(id: Long): Flow<List<AttemptItemEntity>> = dao.itemsFlow(id)
    suspend fun attempt(id: Long): AttemptEntity? = dao.attempt(id)
    suspend fun items(id: Long): List<AttemptItemEntity> = dao.items(id)

    suspend fun startPractice(title: String, questions: List<Question>, shuffle: Boolean, seed: Long, packVersion: Int, passMark: Int): Long =
        create(AttemptMode.PRACTICE, null, title, questions, null, shuffle, false, seed, packVersion, passMark)

    suspend fun startExam(
        title: String,
        setId: String?,
        questions: List<Question>,
        timeLimitSeconds: Int?,
        shuffleQuestions: Boolean,
        shuffleOptions: Boolean,
        seed: Long,
        packVersion: Int,
        passMark: Int,
    ): Long = create(AttemptMode.EXAM, setId, title, questions, timeLimitSeconds, shuffleQuestions, shuffleOptions, seed, packVersion, passMark)

    private suspend fun create(
        mode: String, setId: String?, title: String, questions: List<Question>, limit: Int?,
        shuffleQuestions: Boolean, shuffleOptions: Boolean, seed: Long, packVersion: Int, passMark: Int,
    ): Long {
        require(questions.isNotEmpty()) { "an attempt needs at least one question" }
        val plan = ExamEngine.plan(questions, shuffleQuestions, shuffleOptions, seed)
        val now = time.now()
        return db.withTransaction {
            val id = dao.insertAttempt(
                AttemptEntity(
                    mode = mode, setId = setId, title = title, status = AttemptStatus.IN_PROGRESS, finishReason = null,
                    seed = seed, startedAtWall = now.wallMillis, startedAtElapsed = now.elapsedRealtimeMillis,
                    bootCount = now.bootCount, timeLimitSeconds = limit, finishedAtWall = null, elapsedSeconds = null,
                    questionCount = plan.size, correctCount = null, scorePercent = null, passMarkPercent = passMark,
                    packVersion = packVersion, currentIndex = 0,
                ),
            )
            val byId = questions.associateBy { it.id }
            dao.insertItems(
                plan.map {
                    val snapshot = PackJson.encodeToString(Question.serializer(), byId.getValue(it.questionId))
                    AttemptItemEntity(id, it.position, it.questionId, it.topicId, it.optionOrder, it.correctKey, it.contentVersion, snapshot)
                },
            )
            id
        }
    }

    fun remainingMillis(a: AttemptEntity): Long? =
        ExamEngine.remainingMillis(a.timeLimitSeconds, a.startedAtWall, a.startedAtElapsed, a.bootCount, time.now(), a.elapsedFloorMs)

    fun elapsedMillis(a: AttemptEntity): Long =
        ExamEngine.elapsedMillis(a.startedAtWall, a.startedAtElapsed, a.bootCount, time.now(), a.elapsedFloorMs)

    /** An exam answer stays changeable until it is checked or the exam ends, but never after the time runs out. */
    suspend fun selectExamAnswer(attemptId: Long, position: Int, key: String?): AnswerOutcome {
        val a = dao.attempt(attemptId) ?: return AnswerOutcome.Closed
        if (a.status != AttemptStatus.IN_PROGRESS) return AnswerOutcome.Closed
        if (remainingMillis(a) == 0L) {
            finish(attemptId, FinishReason.TIMED_OUT)
            return AnswerOutcome.TimeUp
        }
        val changed = dao.setSelection(attemptId, position, key, if (key == null) null else time.now().wallMillis)
        if (changed != 1) return AnswerOutcome.Closed
        dao.raiseElapsedFloor(attemptId, elapsedMillis(a))
        return AnswerOutcome.Saved
    }

    /**
     * Marks the selected exam answer right or wrong straight away, as study mode does. The
     * answer is then final for this exam and goes into the learner's progress now, so [finish]
     * leaves it alone. A non-null isCorrect in an open exam means "checked".
     */
    suspend fun checkExamAnswer(attemptId: Long, position: Int): AnswerOutcome {
        val a = dao.attempt(attemptId) ?: return AnswerOutcome.Closed
        if (a.status != AttemptStatus.IN_PROGRESS) return AnswerOutcome.Closed
        if (remainingMillis(a) == 0L) {
            finish(attemptId, FinishReason.TIMED_OUT)
            return AnswerOutcome.TimeUp
        }
        return db.withTransaction {
            val item = dao.items(attemptId).firstOrNull { it.position == position }
            val key = item?.selectedKey ?: return@withTransaction AnswerOutcome.Closed
            val correct = key == item.correctKey
            if (dao.checkExamAnswer(attemptId, position, key, correct) != 1) return@withTransaction AnswerOutcome.Closed
            recordProgress(item.questionId, item.topicId, correct, time.now().wallMillis)
            dao.raiseElapsedFloor(attemptId, elapsedMillis(a))
            AnswerOutcome.Saved
        }
    }

    /**
     * Study mode: the first check of a question is final for that slot (until Retry) and is
     * recorded in the learner's progress immediately. Returns whether the answer was correct,
     * or null if nothing was recorded.
     */
    suspend fun checkPracticeAnswer(attemptId: Long, position: Int, key: String): Boolean? = db.withTransaction {
        val item = dao.items(attemptId).firstOrNull { it.position == position } ?: return@withTransaction null
        val correct = key == item.correctKey
        val now = time.now().wallMillis
        if (dao.checkPracticeAnswer(attemptId, position, key, now, correct) != 1) return@withTransaction null
        recordProgress(item.questionId, item.topicId, correct, now)
        correct
    }

    suspend fun retryPractice(attemptId: Long, position: Int) {
        dao.clearPracticeAnswer(attemptId, position)
    }

    suspend fun setFlag(attemptId: Long, position: Int, flagged: Boolean) = dao.setFlag(attemptId, position, flagged)
    suspend fun setCurrentIndex(attemptId: Long, index: Int) {
        dao.setCurrentIndex(attemptId, index)
        checkpoint(attemptId)
    }

    /** Records the time used so far; see [AttemptEntity.elapsedFloorMs]. */
    suspend fun checkpoint(attemptId: Long) {
        val a = dao.attempt(attemptId) ?: return
        if (a.status == AttemptStatus.IN_PROGRESS) dao.raiseElapsedFloor(attemptId, elapsedMillis(a))
    }

    /** The question as it was when the attempt began, or null if the snapshot cannot be read. */
    fun snapshot(item: AttemptItemEntity): Question? =
        runCatching { PackJson.decodeFromString(Question.serializer(), item.questionSnapshot) }.getOrNull()

    /**
     * Closes an attempt and scores it against the keys frozen when it started. Safe to call
     * more than once or from two places at the same moment: the conditional update lets only
     * the first call through, and the rest get AlreadyFinished.
     */
    suspend fun finish(attemptId: Long, reason: String): FinishOutcome = db.withTransaction {
        val a = dao.attempt(attemptId) ?: return@withTransaction FinishOutcome.NotFound
        if (a.status != AttemptStatus.IN_PROGRESS) return@withTransaction FinishOutcome.AlreadyFinished
        val items = dao.items(attemptId)
        val score = ExamEngine.score(items.map { ItemOutcome(it.topicId, it.selectedKey, it.correctKey) })
        val now = time.now().wallMillis
        var elapsed = (elapsedMillis(a) / 1000L).toInt()
        a.timeLimitSeconds?.let { elapsed = minOf(elapsed, it) }
        val rows = dao.finish(attemptId, reason, now, elapsed, score.correct, score.percent)
        if (rows != 1) return@withTransaction FinishOutcome.AlreadyFinished
        if (a.mode == AttemptMode.EXAM) {
            for (item in items) {
                if (item.isCorrect != null) continue // checked during the exam, so already recorded
                val correct = item.selectedKey != null && item.selectedKey == item.correctKey
                dao.setCorrectness(attemptId, item.position, correct)
                recordProgress(item.questionId, item.topicId, correct, now)
            }
        }
        FinishOutcome.Finished(attemptId, score, reason)
    }

    /** Called at start-up and on resume: any timed exam whose time ran out is submitted as timed out. */
    suspend fun finalizeExpired(): List<Long> {
        val closed = mutableListOf<Long>()
        for (a in dao.inProgress()) {
            if (a.mode == AttemptMode.EXAM && remainingMillis(a) == 0L) {
                if (finish(a.id, FinishReason.TIMED_OUT) is FinishOutcome.Finished) closed += a.id
            }
        }
        return closed
    }

    suspend fun discardPractice(attemptId: Long): Boolean = db.withTransaction {
        val deleted = dao.deleteInProgressPractice(attemptId)
        if (deleted == 1) dao.deleteItems(attemptId)
        deleted == 1
    }

    private suspend fun recordProgress(questionId: String, topicId: String, correct: Boolean, now: Long) {
        val old = study.progress(questionId)
        study.upsertProgress(
            StudyProgressEntity(
                questionId = questionId,
                topicId = topicId,
                attempts = (old?.attempts ?: 0) + 1,
                correctCount = (old?.correctCount ?: 0) + if (correct) 1 else 0,
                lastCorrect = correct,
                lastAnsweredAt = now,
                needsReview = !correct,
            ),
        )
    }
}
