package ph.fdg.feis.mpreviewer.data.pack

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

/**
 * The content pack produced by scripts/build_pack.py. Field names follow the JSON exactly.
 * Unknown fields are ignored so that older apps can read newer packs of the same format version.
 */
@Serializable
data class ContentPack(
    val format: String,
    @SerialName("format_version") val formatVersion: Int,
    val channel: String,
    @SerialName("pack_version") val packVersion: Int,
    @SerialName("released_at") val releasedAt: String,
    @SerialName("min_app_version_code") val minAppVersionCode: Int,
    val disclaimer: String,
    @SerialName("preview_notice") val previewNotice: String? = null,
    @SerialName("practice_settings_note") val practiceSettingsNote: String,
    val topics: List<PackTopic>,
    val sources: List<PackSource>,
    val questions: List<PackQuestion>,
    val sets: List<PackSet>,
)

@Serializable
data class PackTopic(
    val id: String,
    val code: String,
    val title: String,
    @SerialName("official_weight_percent") val officialWeightPercent: Double,
    val description: String,
    val subtopics: List<PackSubtopic>,
)

@Serializable
data class PackSubtopic(val id: String, val title: String)

@Serializable
data class PackSource(
    val id: String,
    @SerialName("source_type") val sourceType: String,
    val title: String,
    val issuer: String,
    val edition: String,
    val url: String? = null,
    @SerialName("accessed_at") val accessedAt: String,
    val copyright: String,
    @SerialName("verification_status") val verificationStatus: String,
    @SerialName("verification_note") val verificationNote: String,
)

@Serializable
data class PackOption(val key: String, val text: String)

@Serializable
data class PackRef(
    @SerialName("source_id") val sourceId: String,
    val locator: String,
    @SerialName("source_title") val sourceTitle: String = "",
)

@Serializable
data class PackReviewer(val name: String, val role: String, val credential: String? = null)

@Serializable
data class PackQuestion(
    val id: String,
    @SerialName("topic_id") val topicId: String,
    val subtopic: String,
    val tags: List<String> = emptyList(),
    val difficulty: String,
    val classification: String,
    @SerialName("question_text") val questionText: String,
    val options: List<PackOption>,
    @SerialName("correct_option") val correctOption: String,
    val explanation: String,
    @SerialName("distractor_notes") val distractorNotes: Map<String, String> = emptyMap(),
    @SerialName("given_data") val givenData: List<String> = emptyList(),
    val assumptions: List<String> = emptyList(),
    val formula: String? = null,
    @SerialName("solution_steps") val solutionSteps: List<String> = emptyList(),
    @SerialName("source_id") val sourceId: String,
    @SerialName("source_locator") val sourceLocator: String,
    @SerialName("source_quote") val sourceQuote: String? = null,
    @SerialName("secondary_refs") val secondaryRefs: List<PackRef> = emptyList(),
    @SerialName("provenance_note") val provenanceNote: String,
    @SerialName("provenance_label") val provenanceLabel: String,
    @SerialName("review_status") val reviewStatus: String,
    val reviewer: PackReviewer? = null,
    @SerialName("last_verified_at") val lastVerifiedAt: String? = null,
    @SerialName("content_version") val contentVersion: Int,
    @SerialName("source_type") val sourceType: String,
    @SerialName("source_title") val sourceTitle: String,
    @SerialName("source_edition") val sourceEdition: String,
    @SerialName("source_url") val sourceUrl: String? = null,
    @SerialName("source_accessed_at") val sourceAccessedAt: String,
    @SerialName("source_verification") val sourceVerification: String,
)

@Serializable
data class PackSelection(
    val mode: String,
    @SerialName("question_ids") val questionIds: List<String> = emptyList(),
    @SerialName("topic_ids") val topicIds: List<String> = emptyList(),
)

@Serializable
data class PackSet(
    val id: String,
    val title: String,
    val description: String = "",
    val kind: String,
    val selection: PackSelection,
    @SerialName("time_limit_minutes") val timeLimitMinutes: Int? = null,
    @SerialName("shuffle_questions") val shuffleQuestions: Boolean,
    @SerialName("shuffle_options") val shuffleOptions: Boolean,
)

@Serializable
data class PackManifest(
    val format: String,
    @SerialName("format_version") val formatVersion: Int,
    val channel: String,
    @SerialName("pack_version") val packVersion: Int,
    @SerialName("released_at") val releasedAt: String,
    @SerialName("min_app_version_code") val minAppVersionCode: Int,
    @SerialName("pack_file") val packFile: String,
    val sha256: String,
    @SerialName("size_bytes") val sizeBytes: Long,
    @SerialName("question_count") val questionCount: Int,
)

val PackJson: Json = Json {
    ignoreUnknownKeys = true
    explicitNulls = false
}

/** Shared list/map codecs for JSON columns in the database. */
val ColumnJson: Json = Json { ignoreUnknownKeys = true }
