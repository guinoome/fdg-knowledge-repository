package ph.fdg.feis.mpreviewer.data.db

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey

@Entity(tableName = "topics")
data class TopicEntity(
    @PrimaryKey val id: String,
    val code: String,
    val title: String,
    @ColumnInfo(name = "weight_percent") val weightPercent: Double,
    val description: String,
    @ColumnInfo(name = "subtopics_json") val subtopicsJson: String,
    @ColumnInfo(name = "sort_order") val sortOrder: Int,
)

@Entity(tableName = "sources")
data class SourceEntity(
    @PrimaryKey val id: String,
    @ColumnInfo(name = "source_type") val sourceType: String,
    val title: String,
    val issuer: String,
    val edition: String,
    val url: String?,
    @ColumnInfo(name = "accessed_at") val accessedAt: String,
    val copyright: String,
    @ColumnInfo(name = "verification_status") val verificationStatus: String,
    @ColumnInfo(name = "verification_note") val verificationNote: String,
)

/**
 * A question as last imported. A question removed from a newer pack is kept with
 * active = 0 so that history, bookmarks and reports that point at it stay readable.
 */
@Entity(tableName = "questions", indices = [Index("topic_id"), Index("active")])
data class QuestionEntity(
    @PrimaryKey val id: String,
    @ColumnInfo(name = "topic_id") val topicId: String,
    val subtopic: String,
    @ColumnInfo(name = "tags_json") val tagsJson: String,
    val difficulty: String,
    val classification: String,
    @ColumnInfo(name = "question_text") val questionText: String,
    @ColumnInfo(name = "options_json") val optionsJson: String,
    @ColumnInfo(name = "correct_option") val correctOption: String,
    val explanation: String,
    @ColumnInfo(name = "distractor_notes_json") val distractorNotesJson: String,
    @ColumnInfo(name = "given_data_json") val givenDataJson: String,
    @ColumnInfo(name = "assumptions_json") val assumptionsJson: String,
    val formula: String?,
    @ColumnInfo(name = "solution_steps_json") val solutionStepsJson: String,
    @ColumnInfo(name = "source_id") val sourceId: String,
    @ColumnInfo(name = "source_locator") val sourceLocator: String,
    @ColumnInfo(name = "source_quote") val sourceQuote: String?,
    @ColumnInfo(name = "secondary_refs_json") val secondaryRefsJson: String,
    @ColumnInfo(name = "provenance_note") val provenanceNote: String,
    @ColumnInfo(name = "provenance_label") val provenanceLabel: String,
    @ColumnInfo(name = "review_status") val reviewStatus: String,
    @ColumnInfo(name = "reviewer_name") val reviewerName: String?,
    @ColumnInfo(name = "reviewer_role") val reviewerRole: String?,
    @ColumnInfo(name = "last_verified_at") val lastVerifiedAt: String?,
    @ColumnInfo(name = "content_version") val contentVersion: Int,
    @ColumnInfo(name = "source_type") val sourceType: String,
    @ColumnInfo(name = "source_title") val sourceTitle: String,
    @ColumnInfo(name = "source_edition") val sourceEdition: String,
    @ColumnInfo(name = "source_url") val sourceUrl: String?,
    @ColumnInfo(name = "source_accessed_at") val sourceAccessedAt: String,
    @ColumnInfo(name = "source_verification") val sourceVerification: String,
    val active: Boolean,
    @ColumnInfo(name = "pack_version") val packVersion: Int,
)

@Entity(tableName = "question_sets")
data class QuestionSetEntity(
    @PrimaryKey val id: String,
    val title: String,
    val description: String,
    val kind: String,
    @ColumnInfo(name = "selection_mode") val selectionMode: String,
    @ColumnInfo(name = "question_ids_json") val questionIdsJson: String,
    @ColumnInfo(name = "topic_ids_json") val topicIdsJson: String,
    @ColumnInfo(name = "time_limit_minutes") val timeLimitMinutes: Int?,
    @ColumnInfo(name = "shuffle_questions") val shuffleQuestions: Boolean,
    @ColumnInfo(name = "shuffle_options") val shuffleOptions: Boolean,
    val active: Boolean,
    @ColumnInfo(name = "sort_order") val sortOrder: Int,
)

/** One row per content pack successfully imported; the newest row is the live content. */
@Entity(tableName = "content_releases")
data class ContentReleaseEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val channel: String,
    @ColumnInfo(name = "pack_version") val packVersion: Int,
    @ColumnInfo(name = "released_at") val releasedAt: String,
    val sha256: String,
    @ColumnInfo(name = "question_count") val questionCount: Int,
    @ColumnInfo(name = "imported_at") val importedAt: Long,
    val origin: String,
    val disclaimer: String,
    @ColumnInfo(name = "preview_notice") val previewNotice: String?,
    @ColumnInfo(name = "practice_settings_note") val practiceSettingsNote: String,
)

object AttemptMode {
    const val EXAM = "EXAM"
    const val PRACTICE = "PRACTICE"
}

object AttemptStatus {
    const val IN_PROGRESS = "IN_PROGRESS"
    const val FINISHED = "FINISHED"
}

object FinishReason {
    const val SUBMITTED = "SUBMITTED"
    const val TIMED_OUT = "TIMED_OUT"
    const val COMPLETED = "COMPLETED"
}

/**
 * A practice session or an exam. Timing is stored three ways so the countdown survives
 * app restarts and clock changes: wall-clock start, a monotonic (elapsedRealtime) anchor,
 * and the boot count the anchor belongs to.
 */
@Entity(tableName = "attempts", indices = [Index("status"), Index("mode")])
data class AttemptEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val mode: String,
    @ColumnInfo(name = "set_id") val setId: String?,
    val title: String,
    val status: String,
    @ColumnInfo(name = "finish_reason") val finishReason: String?,
    val seed: Long,
    @ColumnInfo(name = "started_at_wall") val startedAtWall: Long,
    @ColumnInfo(name = "started_at_elapsed") val startedAtElapsed: Long,
    @ColumnInfo(name = "boot_count") val bootCount: Int,
    @ColumnInfo(name = "time_limit_seconds") val timeLimitSeconds: Int?,
    @ColumnInfo(name = "finished_at_wall") val finishedAtWall: Long?,
    @ColumnInfo(name = "elapsed_seconds") val elapsedSeconds: Int?,
    @ColumnInfo(name = "question_count") val questionCount: Int,
    @ColumnInfo(name = "correct_count") val correctCount: Int?,
    @ColumnInfo(name = "score_percent") val scorePercent: Double?,
    @ColumnInfo(name = "pass_mark_percent") val passMarkPercent: Int,
    @ColumnInfo(name = "pack_version") val packVersion: Int,
    @ColumnInfo(name = "current_index") val currentIndex: Int,
    /** Largest time used ever recorded, so a reboot plus a clock set backwards cannot hand time back. */
    @ColumnInfo(name = "elapsed_floor_ms", defaultValue = "0") val elapsedFloorMs: Long = 0,
)

/**
 * One question slot in an attempt. The display order of options and the correct key are
 * frozen when the attempt is created, so a later content update cannot change a result.
 */
@Entity(
    tableName = "attempt_items",
    primaryKeys = ["attempt_id", "position"],
    indices = [Index("question_id")],
)
data class AttemptItemEntity(
    @ColumnInfo(name = "attempt_id") val attemptId: Long,
    val position: Int,
    @ColumnInfo(name = "question_id") val questionId: String,
    @ColumnInfo(name = "topic_id") val topicId: String,
    @ColumnInfo(name = "option_order") val optionOrder: String,
    @ColumnInfo(name = "correct_key") val correctKey: String,
    @ColumnInfo(name = "content_version") val contentVersion: Int,
    /** The question exactly as shown when the attempt began (JSON), so a later pack never changes what was asked. */
    @ColumnInfo(name = "question_snapshot") val questionSnapshot: String,
    @ColumnInfo(name = "selected_key") val selectedKey: String? = null,
    val flagged: Boolean = false,
    @ColumnInfo(name = "answered_at") val answeredAt: Long? = null,
    @ColumnInfo(name = "is_correct") val isCorrect: Boolean? = null,
)

@Entity(tableName = "bookmarks")
data class BookmarkEntity(
    @PrimaryKey @ColumnInfo(name = "question_id") val questionId: String,
    @ColumnInfo(name = "created_at") val createdAt: Long,
)

@Entity(tableName = "question_reports", indices = [Index("question_id")])
data class QuestionReportEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    @ColumnInfo(name = "question_id") val questionId: String,
    @ColumnInfo(name = "content_version") val contentVersion: Int,
    val reason: String,
    val note: String,
    @ColumnInfo(name = "created_at") val createdAt: Long,
)

/** Per-question study record used for "unanswered", "incorrect" and "needs review". */
@Entity(tableName = "study_progress", indices = [Index("needs_review")])
data class StudyProgressEntity(
    @PrimaryKey @ColumnInfo(name = "question_id") val questionId: String,
    @ColumnInfo(name = "topic_id") val topicId: String,
    val attempts: Int,
    @ColumnInfo(name = "correct_count") val correctCount: Int,
    @ColumnInfo(name = "last_correct") val lastCorrect: Boolean,
    @ColumnInfo(name = "last_answered_at") val lastAnsweredAt: Long,
    @ColumnInfo(name = "needs_review") val needsReview: Boolean,
)
