package ph.fdg.feis.mpreviewer.data

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import ph.fdg.feis.mpreviewer.data.db.AppDatabase
import ph.fdg.feis.mpreviewer.data.db.BookmarkEntity
import ph.fdg.feis.mpreviewer.data.db.QuestionReportEntity
import ph.fdg.feis.mpreviewer.data.db.StudyProgressEntity
import ph.fdg.feis.mpreviewer.domain.PracticeFilter
import ph.fdg.feis.mpreviewer.domain.Question
import kotlin.random.Random

data class TopicProgress(val topicId: String, val answered: Int, val correct: Int, val questionsSeen: Int, val needsReview: Int) {
    val accuracy: Double get() = if (answered == 0) 0.0 else correct * 100.0 / answered
}

class StudyRepository(private val db: AppDatabase, private val clock: () -> Long) {
    private val dao = db.studyDao()

    val bookmarkIds: Flow<Set<String>> = dao.bookmarkIdsFlow().map { it.toSet() }
    val progress: Flow<List<StudyProgressEntity>> = dao.allProgressFlow()
    val reports: Flow<List<QuestionReportEntity>> = dao.reportsFlow()

    val topicProgress: Flow<Map<String, TopicProgress>> = dao.allProgressFlow().map { rows ->
        rows.groupBy { it.topicId }.mapValues { (topic, list) ->
            TopicProgress(topic, list.sumOf { it.attempts }, list.sumOf { it.correctCount }, list.size, list.count { it.needsReview })
        }
    }

    suspend fun setBookmark(questionId: String, on: Boolean) {
        if (on) dao.upsertBookmark(BookmarkEntity(questionId, clock())) else dao.deleteBookmark(questionId)
    }

    suspend fun report(questionId: String, contentVersion: Int, reason: String, note: String): Long =
        dao.insertReport(QuestionReportEntity(questionId = questionId, contentVersion = contentVersion, reason = reason, note = note.take(2000), createdAt = clock()))

    /** Chooses practice questions from [pool] according to the learner's history. */
    suspend fun select(pool: List<Question>, filter: PracticeFilter, randomCount: Int, seed: Long): List<Question> =
        applyFilter(pool, filter, dao.allProgress().associateBy { it.questionId }, dao.bookmarkIds().toSet(), randomCount, seed)

    companion object {
        /** Pure selection rule, shared by the live count on the setup screen and by [select]. */
        fun applyFilter(
            pool: List<Question>,
            filter: PracticeFilter,
            progress: Map<String, StudyProgressEntity>,
            bookmarks: Set<String>,
            randomCount: Int,
            seed: Long,
        ): List<Question> = when (filter) {
            PracticeFilter.ALL -> pool
            PracticeFilter.UNANSWERED -> pool.filter { it.id !in progress }
            PracticeFilter.INCORRECT -> pool.filter { progress[it.id]?.lastCorrect == false }
            PracticeFilter.NEEDS_REVIEW -> pool.filter { progress[it.id]?.needsReview == true }
            PracticeFilter.BOOKMARKED -> pool.filter { it.id in bookmarks }
            PracticeFilter.RANDOM -> pool.shuffled(Random(seed)).take(randomCount.coerceAtLeast(1))
        }
    }
}
