package ph.fdg.feis.mpreviewer.data

import kotlinx.coroutines.withContext
import kotlinx.coroutines.Dispatchers
import androidx.room.withTransaction
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import ph.fdg.feis.mpreviewer.data.db.AppDatabase
import ph.fdg.feis.mpreviewer.data.db.ContentReleaseEntity
import ph.fdg.feis.mpreviewer.data.db.QuestionSetEntity
import ph.fdg.feis.mpreviewer.data.pack.PackJson
import ph.fdg.feis.mpreviewer.data.pack.PackManifest
import ph.fdg.feis.mpreviewer.data.pack.PackValidator
import ph.fdg.feis.mpreviewer.domain.Question
import ph.fdg.feis.mpreviewer.domain.Topic

sealed interface ImportOutcome {
    data class Imported(val channel: String, val packVersion: Int, val questionCount: Int) : ImportOutcome
    data class AlreadyCurrent(val channel: String, val packVersion: Int) : ImportOutcome
    data class Rejected(val errors: List<String>) : ImportOutcome
}

/** Reads the bundled pack from the APK. Separated so tests can supply bytes directly. */
interface BundledPackSource {
    fun manifestBytes(): ByteArray
    fun packBytes(): ByteArray
}

class ContentRepository(
    private val db: AppDatabase,
    private val appVersionCode: Int,
    private val clock: () -> Long,
) {
    private val dao = db.contentDao()

    val latestRelease: Flow<ContentReleaseEntity?> = dao.latestReleaseFlow()
    val releases: Flow<List<ContentReleaseEntity>> = dao.releasesFlow()
    val topics: Flow<List<Topic>> = dao.topicsFlow().map { list -> list.map { it.toDomain() } }
    val sources = dao.sourcesFlow()
    val sets: Flow<List<QuestionSetEntity>> = dao.setsFlow()
    val activeCount: Flow<Int> = dao.activeCountFlow()
    val activeCountByTopic: Flow<Map<String, Int>> = dao.activeCountByTopicFlow().map { rows -> rows.associate { it.topicId to it.count } }

    suspend fun currentRelease(): ContentReleaseEntity? = dao.latestRelease()
    suspend fun topicsNow(): List<Topic> = dao.topics().map { it.toDomain() }
    suspend fun activeQuestions(): List<Question> = dao.activeQuestions().map { it.toDomain() }
    suspend fun activeQuestionsInTopic(topicId: String): List<Question> = dao.activeQuestionsInTopic(topicId).map { it.toDomain() }
    suspend fun question(id: String): Question? = dao.question(id)?.toDomain()
    suspend fun set(id: String): QuestionSetEntity? = dao.set(id)

    /** Loads questions by id in the given order, in chunks below SQLite's variable limit. */
    suspend fun questions(ids: List<String>): List<Question> {
        val found = ids.distinct().chunked(500).flatMap { dao.questions(it) }.associateBy { it.id }
        return ids.mapNotNull { found[it]?.toDomain() }
    }

    /** The questions a set selects, from the active content. */
    suspend fun questionsForSet(set: QuestionSetEntity): List<Question> = when (set.selectionMode) {
        "explicit" -> questions(set.questionIds()).filter { it.active }
        "topics" -> set.topicIds().flatMap { activeQuestionsInTopic(it) }
        else -> activeQuestions()
    }

    /**
     * Imports the pack that ships inside the APK when the device has no content yet, or when
     * the bundled pack is a newer version of the same channel than the one installed.
     */
    suspend fun ensureBundled(source: BundledPackSource): ImportOutcome {
        val manifest = try {
            PackJson.decodeFromString(PackManifest.serializer(), source.manifestBytes().toString(Charsets.UTF_8))
        } catch (e: Exception) {
            return ImportOutcome.Rejected(listOf("bundled manifest unreadable: ${e.message?.take(120)}"))
        }
        val manifestErrors = PackValidator.validateManifest(manifest, appVersionCode)
        if (manifestErrors.isNotEmpty()) return ImportOutcome.Rejected(manifestErrors)
        val current = dao.latestRelease()
        if (current != null && (current.channel != manifest.channel || current.packVersion >= manifest.packVersion)) {
            return ImportOutcome.AlreadyCurrent(current.channel, current.packVersion)
        }
        return importPack(source.packBytes(), manifest.sha256, manifest.channel, origin = "bundled")
    }

    /**
     * Validates a pack and, only if it is valid and newer, replaces the live content in one
     * transaction. Attempts, answers, bookmarks, reports and progress are never touched; a
     * question missing from the new pack is retired (inactive), not deleted.
     *
     * @param allowChannelSwitch true when the learner chose a different channel; a pack for
     *   another channel is otherwise refused.
     */
    suspend fun importPack(
        bytes: ByteArray,
        expectedSha256: String?,
        expectedChannel: String?,
        origin: String,
        allowChannelSwitch: Boolean = false,
    ): ImportOutcome {
        val checked = withContext(Dispatchers.Default) { PackValidator.validate(bytes, appVersionCode, expectedSha256, expectedChannel) }
        val pack = when (val r = checked) {
            is PackValidator.Result.Invalid -> return ImportOutcome.Rejected(r.errors)
            is PackValidator.Result.Valid -> r
        }
        val p = pack.pack
        return db.withTransaction {
            val current = dao.latestRelease()
            if (current != null) {
                if (current.channel == p.channel && p.packVersion <= current.packVersion) {
                    return@withTransaction ImportOutcome.AlreadyCurrent(current.channel, current.packVersion)
                }
                if (current.channel != p.channel && !allowChannelSwitch) {
                    return@withTransaction ImportOutcome.Rejected(listOf("pack is for channel '${p.channel}', but '${current.channel}' is installed"))
                }
            }
            val floor = dao.maxPackVersion(p.channel)
            if (floor != null && p.packVersion < floor) {
                return@withTransaction ImportOutcome.Rejected(listOf("pack v${p.packVersion} is older than v$floor, already installed on the ${p.channel} channel"))
            }
            dao.deactivateAllQuestions()
            dao.deactivateAllSets()
            dao.upsertTopics(p.topics.mapIndexed { i, t -> t.toEntity(i) })
            dao.upsertSources(p.sources.map { it.toEntity() })
            dao.upsertQuestions(p.questions.map { it.toEntity(p.packVersion) })
            dao.upsertSets(p.sets.mapIndexed { i, s -> s.toEntity(i) })
            dao.insertRelease(
                ContentReleaseEntity(
                    channel = p.channel, packVersion = p.packVersion, releasedAt = p.releasedAt, sha256 = pack.sha256,
                    questionCount = p.questions.size, importedAt = clock(), origin = origin, disclaimer = p.disclaimer,
                    previewNotice = p.previewNotice, practiceSettingsNote = p.practiceSettingsNote,
                ),
            )
            ImportOutcome.Imported(p.channel, p.packVersion, p.questions.size)
        }
    }
}
