package ph.fdg.feis.mpreviewer.library

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.serialization.SerializationException
import ph.fdg.feis.mpreviewer.data.HttpFetcher
import ph.fdg.feis.mpreviewer.data.pack.PackJson
import java.io.File
import java.io.FileOutputStream
import java.security.MessageDigest
import kotlin.math.abs
import kotlin.math.max

/** An installed library, ready to use. */
class Library(val pack: LibraryPack, val formulas: Formulas, val downloaded: Boolean) {
    val items: Map<String, LibItem> = pack.items.associateBy { it.id }
    val tools: Map<String, LibTool> = pack.items.flatMap { it.tools }.associateBy { it.id }
    val registers: Map<String, LibRegister> = pack.items.flatMap { it.registers }.associateBy { it.id }
    val checklists: Map<String, LibChecklist> = pack.items.flatMap { it.checklists }.associateBy { it.id }
    val sources: Map<String, LibSource> = pack.sources.associateBy { it.id }

    /** Everything searchable in each item: where it is, and the text in lower case. */
    private val index: Map<String, List<Pair<String, String>>> by lazy {
        pack.items.associate { i ->
            i.id to buildList {
                add("" to "${i.title} ${i.summary}")
                i.tools.forEach { t -> add(t.title to "${t.title} ${t.intro} ${t.inputs.joinToString(" ") { it.label }} ${t.outputs.joinToString(" ") { it.label }}") }
                i.registers.forEach { r -> add(r.title to "${r.title} ${r.intro} ${r.fields.joinToString(" ") { it.label }}") }
                i.checklists.forEach { c -> add(c.title to "${c.title} ${c.intro} ${c.groups.joinToString(" ") { g -> g.checks.joinToString(" ") { "${it.text} ${it.detail}" } }}") }
                i.sections.forEach { s -> add(s.title to (s.title + " " + s.blocks.joinToString(" ") { b -> "${b.title} ${b.text} ${b.items.joinToString(" ")} ${b.rows.joinToString(" ") { it.joinToString(" ") }}" })) }
            }.map { (where, text) -> where to text.lowercase() }
        }
    }

    /** Items that contain every word, best match first, with the part of the item it was found in. */
    fun search(query: String): List<Pair<LibItem, String>> {
        val words = query.lowercase().split(Regex("\\s+")).filter { it.isNotEmpty() }
        if (words.isEmpty()) return pack.items.map { it to "" }
        return pack.items.mapNotNull { item ->
            val parts = index.getValue(item.id)
            val best = parts.withIndex().maxByOrNull { (n, p) -> words.count { it in p.second } * 1000 - n }!!.value
            val rank = when {
                words.all { it in item.title.lowercase() } -> 0
                words.all { it in best.first.lowercase() } -> 1
                words.all { it in best.second } -> 2
                words.all { w -> parts.any { w in it.second } } -> 3
                else -> return@mapNotNull null
            }
            Triple(rank, item, best.first)
        }.sortedBy { it.first }.map { it.second to it.third }
    }
}

object LibraryValidator {
    const val FORMAT = "fdg-mep-library"
    const val FORMAT_VERSION = 1
    const val MAX_BYTES = 16L * 1024 * 1024
    private val PACK_FILE = Regex("library-v\\d{1,9}\\.json")

    fun manifest(m: LibraryManifest, appVersionCode: Int): String? = when {
        m.format != FORMAT || m.formatVersion != FORMAT_VERSION -> "this library needs a newer app version"
        m.minAppVersionCode > appVersionCode -> "this library needs a newer app version"
        !PACK_FILE.matches(m.packFile) || !Regex("[0-9a-f]{64}").matches(m.sha256) -> "the library manifest is not valid"
        m.packVersion < 1 || m.sizeBytes !in 1..MAX_BYTES -> "the library manifest is not valid"
        else -> null
    }

    /** Problems that would make the library unusable or give wrong answers; empty when it is sound. */
    fun pack(p: LibraryPack, m: LibraryManifest): List<String> {
        val errors = mutableListOf<String>()
        if (p.format != FORMAT || p.formatVersion != FORMAT_VERSION || p.packVersion != m.packVersion || p.items.size != m.itemCount) errors += "the library does not match its manifest"
        fun unique(what: String, ids: List<String>) { if (ids.size != ids.toSet().size) errors += "two $what share an id" }
        unique("items", p.items.map { it.id })
        unique("calculators", p.items.flatMap { it.tools }.map { it.id })
        unique("trackers", p.items.flatMap { it.registers }.map { it.id })
        unique("checklists", p.items.flatMap { it.checklists }.map { it.id })
        val sources = p.sources.map { it.id }.toSet()
        p.items.forEach { i -> if (i.sources.isEmpty() || i.sources.any { it.sourceId !in sources }) errors += "${i.id}: a source is missing" }
        val f = try {
            Formulas(p.functions).also { it.checkFunctions() }
        } catch (e: FormulaException) {
            return errors + (e.message ?: "a formula is not valid")
        }
        p.items.forEach { item ->
            item.tools.forEach { t -> check(t.id, errors) { tool(t, f) } }
            item.registers.forEach { r -> check(r.id, errors) { register(r, f) } }
        }
        return errors
    }

    private inline fun check(id: String, errors: MutableList<String>, block: () -> Unit) {
        try { block() } catch (e: Exception) { errors += "$id: ${e.message ?: "not valid"}" }
    }

    private fun need(formula: String, known: Set<String>, f: Formulas) {
        val unknown = f.names(formula) - known
        if (unknown.isNotEmpty()) throw FormulaException("unknown name ${unknown.first()}")
    }

    private fun tool(t: LibTool, f: Formulas) {
        val known = t.inputs.map { it.id }.toMutableSet()
        t.inputs.forEach { i -> i.shownWhen?.let { need(it, known, f) } }
        t.steps.forEach { need(it.expr, known, f); known += it.id }
        t.outputs.forEach { need(it.expr, known, f); known += it.id }
        t.alerts.forEach { need(it.shownWhen, known, f) }
        t.cases.forEach { c ->
            val got = LibraryCalc.tool(t, c.inputs, f).values
            c.results.forEach { (id, want) ->
                val g = got[id] ?: throw FormulaException("result $id is missing")
                val same = if (want == null) !g.isFinite() else abs(g - want) <= 1e-7 * max(1.0, abs(want))
                if (!same) throw FormulaException("$id gives $g instead of $want")
            }
        }
    }

    private fun register(r: LibRegister, f: Formulas) {
        val base = r.settings.map { it.id }.toSet() + "today"
        val numbers = r.fields.filter { !it.isText }.map { it.id }.toMutableSet()
        r.columns.forEach { need(it.expr, base + numbers, f); numbers += it.id }
        val totals = (base + "n" + numbers.flatMap { listOf("sum_$it", "max_$it", "min_$it") }).toMutableSet()
        r.totals.forEach { need(it.expr, totals, f); totals += it.id }
        LibraryCalc.register(r, emptyMap(), listOf(emptyMap()), f, 0.0)
    }
}

class LibraryCheck(val ok: Boolean, val message: String)

/**
 * Keeps the newest valid library: the one built into the app, or a newer one downloaded from the
 * repository. A download is checked in full (size, SHA-256, structure and every solved case)
 * before it replaces anything, so a bad file changes nothing. The user's own records live in
 * [LibraryDatabase] and are never touched by an update.
 */
class LibraryRepository(
    private val dir: File,
    private val bundled: (String) -> ByteArray,
    private val fetcher: HttpFetcher,
    private val baseUrl: String,
    private val appVersionCode: Int,
) {
    private val lock = Mutex()
    private val _library = MutableStateFlow<Library?>(null)
    val library: StateFlow<Library?> = _library

    suspend fun load(): Library = lock.withLock {
        _library.value ?: withContext(Dispatchers.Default) {
            val built = parseManifest(bundled("manifest.json"))
            val saved = runCatching { openSaved(built.packVersion) }.getOrNull()
            saved ?: open(bundled("library.json"), built, downloaded = false, full = false)
        }.also { _library.value = it }
    }

    private fun openSaved(newerThan: Int): Library? {
        val file = File(dir, MANIFEST)
        if (!file.isFile) return null
        val m = parseManifest(file.readBytes())
        if (m.packVersion <= newerThan || LibraryValidator.manifest(m, appVersionCode) != null) return null
        return open(File(dir, m.packFile).readBytes(), m, downloaded = true, full = false)
    }

    private fun parseManifest(bytes: ByteArray) = PackJson.decodeFromString(LibraryManifest.serializer(), bytes.toString(Charsets.UTF_8))

    private fun open(bytes: ByteArray, m: LibraryManifest, downloaded: Boolean, full: Boolean): Library {
        val sha = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
        if (sha != m.sha256) throw FormulaException("the file is damaged or was changed")
        val pack = PackJson.decodeFromString(LibraryPack.serializer(), bytes.toString(Charsets.UTF_8))
        if (full) LibraryValidator.pack(pack, m).firstOrNull()?.let { throw FormulaException(it) }
        return Library(pack, Formulas(pack.functions), downloaded)
    }

    suspend fun check(): LibraryCheck {
        val current = try { load() } catch (e: Exception) { return failed(e) }
        return try {
            val manifestBytes = fetcher.get("$baseUrl/manifest.json", 64 * 1024) ?: return LibraryCheck(true, "The library has no online copy yet.")
            val m = parseManifest(manifestBytes)
            LibraryValidator.manifest(m, appVersionCode)?.let { return LibraryCheck(false, "Library not updated: $it.") }
            if (m.packVersion <= current.pack.packVersion) return LibraryCheck(true, "Library is up to date (v${current.pack.packVersion}).")
            val bytes = fetcher.get("$baseUrl/${m.packFile}", m.sizeBytes) ?: return LibraryCheck(false, "Library not updated: the file is missing.")
            withContext(Dispatchers.Default) {
                val next = open(bytes, m, downloaded = true, full = true)
                lock.withLock {
                    save(bytes, manifestBytes, m)
                    _library.value = next
                }
            }
            LibraryCheck(true, "Library updated to v${m.packVersion} (${m.itemCount} items).")
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            failed(e)
        }
    }

    private fun failed(e: Exception) = LibraryCheck(
        false, "Library not updated: ${if (e is SerializationException) "the file could not be read" else e.message ?: "unexpected error"}.",
    )

    /** The pack is written first and the manifest last, so an interrupted save leaves the old library in use. */
    private fun save(pack: ByteArray, manifest: ByteArray, m: LibraryManifest) {
        dir.mkdirs()
        write(File(dir, m.packFile), pack)
        write(File(dir, MANIFEST), manifest)
        dir.listFiles()?.forEach { if (it.name != MANIFEST && it.name != m.packFile) it.delete() }
    }

    private fun write(target: File, bytes: ByteArray) {
        val tmp = File(dir, target.name + ".tmp")
        FileOutputStream(tmp).use { it.write(bytes); it.fd.sync() }
        if (!tmp.renameTo(target)) throw java.io.IOException("could not save ${target.name}")
    }

    private companion object { const val MANIFEST = "manifest.json" }
}
