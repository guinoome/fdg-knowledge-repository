package ph.fdg.feis.mpreviewer.domain

import kotlinx.serialization.Serializable

@Serializable
data class AnswerOption(val key: String, val text: String)

@Serializable
data class SourceRef(val sourceId: String, val locator: String, val sourceTitle: String)

@Serializable
data class Question(
    val id: String,
    val topicId: String,
    val subtopic: String,
    val tags: List<String>,
    val difficulty: String,
    val classification: String,
    val text: String,
    val options: List<AnswerOption>,
    val correctKey: String,
    val explanation: String,
    val distractorNotes: Map<String, String>,
    val givenData: List<String>,
    val assumptions: List<String>,
    val formula: String?,
    val solutionSteps: List<String>,
    val sourceId: String,
    val sourceLocator: String,
    val sourceQuote: String?,
    val secondaryRefs: List<SourceRef>,
    val provenanceNote: String,
    val provenanceLabel: String,
    val reviewStatus: String,
    val reviewerName: String?,
    val reviewerRole: String?,
    val lastVerifiedAt: String?,
    val contentVersion: Int,
    val sourceType: String,
    val sourceTitle: String,
    val sourceEdition: String,
    val sourceUrl: String?,
    val sourceAccessedAt: String,
    val sourceVerification: String,
    val active: Boolean,
) {
    val isCalculation: Boolean get() = classification == "calculation"
    fun option(key: String): AnswerOption? = options.firstOrNull { it.key == key }
}

data class Topic(
    val id: String,
    val code: String,
    val title: String,
    val weightPercent: Double,
    val description: String,
)

enum class PracticeFilter { ALL, UNANSWERED, INCORRECT, BOOKMARKED, NEEDS_REVIEW, RANDOM }

data class TopicScore(val topicId: String, val correct: Int, val total: Int) {
    val percent: Double get() = if (total == 0) 0.0 else correct * 100.0 / total
}

data class Score(val correct: Int, val total: Int, val byTopic: List<TopicScore>) {
    val percent: Double get() = if (total == 0) 0.0 else correct * 100.0 / total
    fun passed(passMarkPercent: Int): Boolean = percent >= passMarkPercent
}
