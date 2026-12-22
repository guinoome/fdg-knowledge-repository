package ph.fdg.feis.mpreviewer.data.pack

import java.security.MessageDigest

/**
 * Checks a content pack before anything is written to the database. Mirrors the
 * structural rules of scripts/mpr_content.py, so a pack that fails here never
 * replaces content the learner already has.
 */
object PackValidator {
    const val FORMAT = "feis-mpr-pack"
    const val SUPPORTED_FORMAT_VERSION = 1
    const val MAX_PACK_BYTES = 10L * 1024 * 1024
    const val MAX_QUESTIONS = 20_000

    val TOPIC_PREFIX = mapOf(
        "arithmetic" to "ARI",
        "code" to "CODE",
        "design_installation" to "SDI",
        "practical" to "PRP",
    )
    private val ID_RE = Regex("^MP-(ARI|CODE|SDI|PRP)-\\d{4}$")
    private val SET_ID_RE = Regex("^SET-[A-Z0-9-]{2,40}$")
    private val SHA_RE = Regex("^[0-9a-f]{64}$")
    private val PACK_FILE_RE = Regex("^pack-v\\d{1,6}\\.json$")
    private val DIFFICULTIES = setOf("basic", "intermediate", "advanced")
    val CHANNEL_STATUSES = mapOf(
        "release" to setOf("approved"),
        "preview" to setOf("ai_checked", "technically_reviewed", "code_checked", "approved"),
    )
    private val FORBIDDEN = listOf(
        "past board", "actual board", "board exam question", "leaked", "prc-approved", "prc approved",
        "approved by the prc", "endorsed by the prc", "prc-endorsed", "official prc question",
    )

    sealed interface Result {
        data class Valid(val pack: ContentPack, val sha256: String) : Result
        data class Invalid(val errors: List<String>) : Result
    }

    fun sha256Hex(bytes: ByteArray): String =
        MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }

    fun validateManifest(manifest: PackManifest, appVersionCode: Int): List<String> {
        val errors = mutableListOf<String>()
        if (manifest.format != FORMAT) errors += "manifest: unknown format '${manifest.format}'"
        if (manifest.formatVersion != SUPPORTED_FORMAT_VERSION) errors += "manifest: format_version ${manifest.formatVersion} is not supported"
        if (manifest.channel !in CHANNEL_STATUSES) errors += "manifest: unknown channel '${manifest.channel}'"
        if (manifest.packVersion < 1) errors += "manifest: pack_version must be >= 1"
        if (!PACK_FILE_RE.matches(manifest.packFile)) errors += "manifest: pack_file must be a plain file name like pack-v2.json"
        if (!SHA_RE.matches(manifest.sha256)) errors += "manifest: sha256 must be 64 lowercase hex characters"
        if (manifest.sizeBytes !in 1..MAX_PACK_BYTES) errors += "manifest: size_bytes out of range"
        if (manifest.minAppVersionCode > appVersionCode) errors += "manifest: needs app version ${manifest.minAppVersionCode} or later"
        return errors
    }

    /**
     * @param expectedSha256 when given (from a manifest), the bytes must hash to it.
     * @param expectedChannel when given, the pack must be for this channel.
     */
    fun validate(
        bytes: ByteArray,
        appVersionCode: Int,
        expectedSha256: String? = null,
        expectedChannel: String? = null,
    ): Result {
        if (bytes.isEmpty() || bytes.size > MAX_PACK_BYTES) return Result.Invalid(listOf("pack size ${bytes.size} bytes is out of range"))
        val sha = sha256Hex(bytes)
        if (expectedSha256 != null && !sha.equals(expectedSha256, ignoreCase = true)) {
            return Result.Invalid(listOf("pack checksum does not match the manifest"))
        }
        val pack = try {
            PackJson.decodeFromString(ContentPack.serializer(), bytes.toString(Charsets.UTF_8))
        } catch (e: Exception) {
            return Result.Invalid(listOf("pack is not valid JSON for this format: ${e.message?.take(200)}"))
        }
        val errors = check(pack, appVersionCode)
        if (expectedChannel != null && pack.channel != expectedChannel) errors += "pack is for channel '${pack.channel}', expected '$expectedChannel'"
        return if (errors.isEmpty()) Result.Valid(pack, sha) else Result.Invalid(errors)
    }

    fun check(pack: ContentPack, appVersionCode: Int): MutableList<String> {
        val errors = mutableListOf<String>()
        fun err(msg: String) { if (errors.size < 50) errors += msg }

        if (pack.format != FORMAT) err("unknown format '${pack.format}'")
        if (pack.formatVersion != SUPPORTED_FORMAT_VERSION) err("format_version ${pack.formatVersion} is not supported")
        val allowed = CHANNEL_STATUSES[pack.channel]
        if (allowed == null) err("unknown channel '${pack.channel}'")
        if (pack.packVersion < 1) err("pack_version must be >= 1")
        if (pack.minAppVersionCode > appVersionCode) err("pack needs app version ${pack.minAppVersionCode} or later")
        if (pack.disclaimer.isBlank()) err("missing disclaimer")
        if (pack.channel == "preview" && pack.previewNotice.isNullOrBlank()) err("preview pack needs a preview_notice")
        if (pack.questions.isEmpty()) err("pack has no questions")
        if (pack.questions.size > MAX_QUESTIONS) err("pack has too many questions")

        val topicIds = pack.topics.map { it.id }
        if (topicIds.toSet() != TOPIC_PREFIX.keys) err("pack must define exactly the four MPLE topics")
        val subtopics = pack.topics.associate { t -> t.id to t.subtopics.map { it.id }.toSet() }
        val sourceIds = pack.sources.map { it.id }.toSet()
        if (sourceIds.size != pack.sources.size) err("duplicate source id")

        val seen = HashSet<String>()
        for (q in pack.questions) {
            val where = q.id
            val m = ID_RE.matchEntire(q.id)
            if (m == null) err("$where: bad id")
            if (!seen.add(q.id)) err("$where: duplicate id")
            val prefix = TOPIC_PREFIX[q.topicId]
            if (prefix == null) err("$where: unknown topic ${q.topicId}")
            else if (m != null && m.groupValues[1] != prefix) err("$where: id prefix does not match topic")
            if (subtopics[q.topicId]?.contains(q.subtopic) != true) err("$where: unknown subtopic ${q.subtopic}")
            if (q.difficulty !in DIFFICULTIES) err("$where: bad difficulty")
            if (allowed != null && q.reviewStatus !in allowed) err("$where: status ${q.reviewStatus} not allowed in channel ${pack.channel}")
            if (q.questionText.isBlank() || q.questionText.length > 1200) err("$where: question text missing or too long")
            if (q.explanation.isBlank() || q.explanation.length > 3000) err("$where: explanation missing or too long")
            val keys = q.options.map { it.key }
            if (q.options.size !in 2..6) err("$where: needs 2 to 6 options")
            if (keys != "ABCDEF".take(keys.size).map { it.toString() }) err("$where: option keys must run A, B, C...")
            if (q.options.any { it.text.isBlank() || it.text.length > 400 }) err("$where: option text missing or too long")
            if (q.options.map { it.text.trim().lowercase() }.toSet().size != q.options.size) err("$where: duplicate option text")
            if (q.correctOption !in keys) err("$where: correct option is not an option")
            if (q.distractorNotes.keys.any { it !in keys || it == q.correctOption }) err("$where: distractor note for a non-distractor")
            if (q.sourceId !in sourceIds) err("$where: unknown source ${q.sourceId}")
            if (q.sourceLocator.isBlank() || q.sourceTitle.isBlank()) err("$where: missing source metadata")
            if (q.sourceUrl != null && !q.sourceUrl.startsWith("https://")) err("$where: source url must be https")
            if (q.contentVersion < 1) err("$where: bad content_version")
            if (q.sourceType in setOf("law", "regulation", "code") && q.sourceQuote.isNullOrBlank()) err("$where: law-based question needs its source quote")
            val texts = buildList {
                add(q.questionText); add(q.explanation); addAll(q.options.map { it.text })
                addAll(q.distractorNotes.values); addAll(q.solutionSteps)
            }
            for (t in texts) {
                val lower = t.lowercase()
                FORBIDDEN.firstOrNull { it in lower }?.let { err("$where: forbidden phrase '$it'") }
                if ("<script" in lower || "javascript:" in lower || t.any { it < ' ' && it != '\n' && it != '\t' }) err("$where: markup or control characters")
            }
        }
        val setIds = HashSet<String>()
        for (s in pack.sets) {
            if (!SET_ID_RE.matches(s.id)) err("set ${s.id}: bad id")
            if (!setIds.add(s.id)) err("set ${s.id}: duplicate id")
            if (s.kind !in setOf("topic", "mock", "mixed")) err("set ${s.id}: bad kind")
            val limit = s.timeLimitMinutes
            if (limit != null && limit !in 1..600) err("set ${s.id}: bad time limit")
            when (s.selection.mode) {
                "explicit" -> {
                    if (s.selection.questionIds.isEmpty()) err("set ${s.id}: no questions")
                    s.selection.questionIds.firstOrNull { it !in seen }?.let { err("set ${s.id}: missing question $it") }
                }
                "topics" -> if (s.selection.topicIds.isEmpty() || s.selection.topicIds.any { it !in TOPIC_PREFIX }) err("set ${s.id}: bad topics")
                "all" -> Unit
                else -> err("set ${s.id}: bad selection mode")
            }
        }
        return errors
    }
}
