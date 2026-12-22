package ph.fdg.feis.mpreviewer.data.db

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.Query
import androidx.room.Upsert
import kotlinx.coroutines.flow.Flow

@Dao
interface ContentDao {
    @Upsert suspend fun upsertTopics(items: List<TopicEntity>)
    @Upsert suspend fun upsertSources(items: List<SourceEntity>)
    @Upsert suspend fun upsertQuestions(items: List<QuestionEntity>)
    @Upsert suspend fun upsertSets(items: List<QuestionSetEntity>)

    /** Retire everything; the import that follows re-activates what the new pack contains. */
    @Query("UPDATE questions SET active = 0") suspend fun deactivateAllQuestions()
    @Query("UPDATE question_sets SET active = 0") suspend fun deactivateAllSets()

    @Insert suspend fun insertRelease(item: ContentReleaseEntity): Long
    @Query("SELECT * FROM content_releases ORDER BY id DESC LIMIT 1") suspend fun latestRelease(): ContentReleaseEntity?
    @Query("SELECT MAX(pack_version) FROM content_releases WHERE channel = :channel") suspend fun maxPackVersion(channel: String): Int?
    @Query("SELECT * FROM content_releases ORDER BY id DESC LIMIT 1") fun latestReleaseFlow(): Flow<ContentReleaseEntity?>
    @Query("SELECT * FROM content_releases ORDER BY id DESC") fun releasesFlow(): Flow<List<ContentReleaseEntity>>

    @Query("SELECT * FROM topics ORDER BY sort_order") fun topicsFlow(): Flow<List<TopicEntity>>
    @Query("SELECT * FROM topics ORDER BY sort_order") suspend fun topics(): List<TopicEntity>
    @Query("SELECT * FROM sources ORDER BY title") fun sourcesFlow(): Flow<List<SourceEntity>>

    @Query("SELECT * FROM questions WHERE active = 1 ORDER BY id") suspend fun activeQuestions(): List<QuestionEntity>
    @Query("SELECT * FROM questions WHERE active = 1 AND topic_id = :topicId ORDER BY id") suspend fun activeQuestionsInTopic(topicId: String): List<QuestionEntity>
    @Query("SELECT * FROM questions WHERE id = :id") suspend fun question(id: String): QuestionEntity?
    @Query("SELECT * FROM questions WHERE id IN (:ids)") suspend fun questions(ids: List<String>): List<QuestionEntity>
    @Query("SELECT COUNT(*) FROM questions WHERE active = 1") fun activeCountFlow(): Flow<Int>
    @Query("SELECT topic_id AS topicId, COUNT(*) AS count FROM questions WHERE active = 1 GROUP BY topic_id") fun activeCountByTopicFlow(): Flow<List<TopicCount>>

    @Query("SELECT * FROM question_sets WHERE active = 1 ORDER BY sort_order") fun setsFlow(): Flow<List<QuestionSetEntity>>
    @Query("SELECT * FROM question_sets WHERE id = :id") suspend fun set(id: String): QuestionSetEntity?
}

data class TopicCount(val topicId: String, val count: Int)

@Dao
interface AttemptDao {
    @Insert suspend fun insertAttempt(item: AttemptEntity): Long
    @Insert suspend fun insertItems(items: List<AttemptItemEntity>)

    @Query("SELECT * FROM attempts WHERE id = :id") suspend fun attempt(id: Long): AttemptEntity?
    @Query("SELECT * FROM attempts WHERE id = :id") fun attemptFlow(id: Long): Flow<AttemptEntity?>
    @Query("SELECT * FROM attempt_items WHERE attempt_id = :attemptId ORDER BY position") suspend fun items(attemptId: Long): List<AttemptItemEntity>
    @Query("SELECT * FROM attempt_items WHERE attempt_id = :attemptId ORDER BY position") fun itemsFlow(attemptId: Long): Flow<List<AttemptItemEntity>>

    @Query("SELECT * FROM attempts WHERE status = 'IN_PROGRESS' ORDER BY started_at_wall DESC") suspend fun inProgress(): List<AttemptEntity>
    @Query("SELECT * FROM attempts WHERE status = 'IN_PROGRESS' ORDER BY started_at_wall DESC") fun inProgressFlow(): Flow<List<AttemptEntity>>
    @Query("SELECT * FROM attempts WHERE status = 'FINISHED' ORDER BY finished_at_wall DESC") fun finishedFlow(): Flow<List<AttemptEntity>>

    /** Records an answer only while the attempt is in progress and the answer is not checked yet. Returns rows changed. */
    @Query(
        """UPDATE attempt_items SET selected_key = :key, answered_at = :at
           WHERE attempt_id = :attemptId AND position = :position AND is_correct IS NULL
           AND EXISTS (SELECT 1 FROM attempts WHERE id = :attemptId AND status = 'IN_PROGRESS')""",
    )
    suspend fun setSelection(attemptId: Long, position: Int, key: String?, at: Long?): Int

    /** Marks the saved exam answer right or wrong, once. From then on [setSelection] leaves it alone. Returns rows changed. */
    @Query(
        """UPDATE attempt_items SET is_correct = :isCorrect
           WHERE attempt_id = :attemptId AND position = :position AND selected_key = :key AND is_correct IS NULL
           AND EXISTS (SELECT 1 FROM attempts WHERE id = :attemptId AND status = 'IN_PROGRESS' AND mode = 'EXAM')""",
    )
    suspend fun checkExamAnswer(attemptId: Long, position: Int, key: String, isCorrect: Boolean): Int

    @Query(
        """UPDATE attempt_items SET selected_key = :key, answered_at = :at, is_correct = :isCorrect
           WHERE attempt_id = :attemptId AND position = :position AND selected_key IS NULL
           AND EXISTS (SELECT 1 FROM attempts WHERE id = :attemptId AND status = 'IN_PROGRESS')""",
    )
    suspend fun checkPracticeAnswer(attemptId: Long, position: Int, key: String, at: Long, isCorrect: Boolean): Int

    @Query(
        """UPDATE attempt_items SET selected_key = NULL, answered_at = NULL, is_correct = NULL
           WHERE attempt_id = :attemptId AND position = :position
           AND EXISTS (SELECT 1 FROM attempts WHERE id = :attemptId AND status = 'IN_PROGRESS' AND mode = 'PRACTICE')""",
    )
    suspend fun clearPracticeAnswer(attemptId: Long, position: Int): Int

    @Query("UPDATE attempt_items SET flagged = :flagged WHERE attempt_id = :attemptId AND position = :position")
    suspend fun setFlag(attemptId: Long, position: Int, flagged: Boolean)

    @Query("UPDATE attempts SET current_index = :index WHERE id = :id AND status = 'IN_PROGRESS'")
    suspend fun setCurrentIndex(id: Long, index: Int)

    @Query("UPDATE attempts SET elapsed_floor_ms = MAX(elapsed_floor_ms, :ms) WHERE id = :id AND status = 'IN_PROGRESS'")
    suspend fun raiseElapsedFloor(id: Long, ms: Long): Int

    @Query("UPDATE attempt_items SET is_correct = :isCorrect WHERE attempt_id = :attemptId AND position = :position")
    suspend fun setCorrectness(attemptId: Long, position: Int, isCorrect: Boolean)

    /** The single place an attempt is closed. Only the first caller changes the row. */
    @Query(
        """UPDATE attempts SET status = 'FINISHED', finish_reason = :reason, finished_at_wall = :finishedAt,
           elapsed_seconds = :elapsedSeconds, correct_count = :correct, score_percent = :score
           WHERE id = :id AND status = 'IN_PROGRESS'""",
    )
    suspend fun finish(id: Long, reason: String, finishedAt: Long, elapsedSeconds: Int, correct: Int, score: Double): Int

    @Query("DELETE FROM attempt_items WHERE attempt_id = :id") suspend fun deleteItems(id: Long)
    @Query("DELETE FROM attempts WHERE id = :id AND status = 'IN_PROGRESS' AND mode = 'PRACTICE'") suspend fun deleteInProgressPractice(id: Long): Int
}

@Dao
interface StudyDao {
    @Upsert suspend fun upsertBookmark(item: BookmarkEntity)
    @Query("DELETE FROM bookmarks WHERE question_id = :questionId") suspend fun deleteBookmark(questionId: String)
    @Query("SELECT question_id FROM bookmarks") fun bookmarkIdsFlow(): Flow<List<String>>
    @Query("SELECT question_id FROM bookmarks") suspend fun bookmarkIds(): List<String>

    @Query("SELECT * FROM study_progress WHERE question_id = :questionId") suspend fun progress(questionId: String): StudyProgressEntity?
    @Upsert suspend fun upsertProgress(item: StudyProgressEntity)
    @Query("SELECT * FROM study_progress") suspend fun allProgress(): List<StudyProgressEntity>
    @Query("SELECT * FROM study_progress") fun allProgressFlow(): Flow<List<StudyProgressEntity>>

    @Insert suspend fun insertReport(item: QuestionReportEntity): Long
    @Query("SELECT * FROM question_reports ORDER BY created_at DESC") fun reportsFlow(): Flow<List<QuestionReportEntity>>
}
