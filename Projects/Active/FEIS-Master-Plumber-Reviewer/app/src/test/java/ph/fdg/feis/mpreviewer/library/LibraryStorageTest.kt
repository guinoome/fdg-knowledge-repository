package ph.fdg.feis.mpreviewer.library

import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import org.junit.runner.RunWith
import ph.fdg.feis.mpreviewer.data.HttpFetcher
import java.io.File
import java.io.IOException

/** Syncing the library, and keeping the person's own records. */
@RunWith(AndroidJUnit4::class)
class LibraryStorageTest {
    @get:Rule val folder = TemporaryFolder()
    private val base = "https://example.test/library"
    private val files = mutableMapOf<String, ByteArray>()
    private var offline = false
    private val fetcher = object : HttpFetcher {
        override suspend fun get(url: String, maxBytes: Long): ByteArray? {
            if (offline) throw IOException("offline")
            return files[url]?.also { if (it.size > maxBytes) throw IOException("too large") }
        }
    }
    private val dir get() = File(folder.root, "library")
    private fun repository(appVersion: Int = 3) = LibraryRepository(dir, TestLibrary::bundled, fetcher, base, appVersion)
    private val built = TestLibrary.pack.packVersion

    private fun publish(p: LibraryPack, tamper: Boolean = false) {
        val bytes = TestLibrary.encode(p)
        files["$base/manifest.json"] = TestLibrary.manifestFor(p, bytes)
        files["$base/library-v${p.packVersion}.json"] = if (tamper) bytes.copyOf().also { it[it.size / 2]++ } else bytes
    }

    private fun next(by: Int = 1, change: (LibItem) -> LibItem = { it }) =
        TestLibrary.pack.let { p -> p.copy(packVersion = p.packVersion + by, items = p.items.map(change)) }

    @Test fun aNewerLibraryIsDownloadedKeptAndUsedOffline() = runBlocking {
        val r = repository()
        assertFalse(r.load().downloaded)
        publish(next { if (it.id == "duct-design") it.copy(title = "Duct design, revised") else it })
        val c = r.check()
        assertTrue(c.message, c.ok)
        assertEquals("Library updated to v${built + 1} (22 items).", c.message)
        assertEquals("Duct design, revised", r.library.value!!.items.getValue("duct-design").title)
        assertEquals("Library is up to date (v${built + 1}).", r.check().message)

        offline = true
        val reopened = repository()
        assertTrue(reopened.load().downloaded)
        assertEquals(built + 1, reopened.load().pack.packVersion)
        assertFalse(reopened.check().ok)
        assertEquals(built + 1, reopened.library.value!!.pack.packVersion)

        offline = false
        publish(next(by = 2))
        assertTrue(reopened.check().ok)
        assertEquals(setOf("manifest.json", "library-v${built + 2}.json"), dir.list()!!.toSet())
    }

    @Test fun aBadLibraryChangesNothing() = runBlocking {
        val r = repository()
        val wrongAnswer: (LibItem) -> LibItem = { i ->
            i.copy(tools = i.tools.map { t -> if (t.id != "pump-power") t else t.copy(outputs = t.outputs.map { o -> if (o.headline) o.copy(expr = "(${o.expr})*1.01") else o }) })
        }
        fun case(name: String, setUp: () -> Unit) = name to setUp
        val cases = listOf(
            case("tampered") { publish(next(), tamper = true) },
            case("wrong formula") { publish(next(change = wrongAnswer)) },
            case("unknown name") { publish(next { i -> i.copy(registers = i.registers.map { g -> g.copy(totals = g.totals.map { it.copy(expr = "nothing+1") }) }) }) },
            case("missing source") { publish(next { it.copy(sources = listOf(LibRef("SRC-NONE"))) }) },
            case("needs a newer app") { publish(next().copy(minAppVersionCode = 99)) },
            case("newer format") { publish(next().copy(formatVersion = 2)) },
            case("pack file missing") { publish(next()); files.remove("$base/library-v${built + 1}.json") },
            case("not a manifest") { files["$base/manifest.json"] = "<html>".toByteArray() },
        )
        cases.forEach { (name, setUp) ->
            files.clear(); setUp()
            val c = r.check()
            assertFalse(name, c.ok)
            assertTrue("$name: ${c.message}", c.message.startsWith("Library not updated: "))
            assertEquals(name, built, r.library.value!!.pack.packVersion)
            assertFalse(name, dir.exists())
        }
        files.clear()
        assertTrue(r.check().ok) // nothing published yet is not a fault
    }

    @Test fun aDamagedOrOlderSavedCopyFallsBackToTheBuiltInLibrary() = runBlocking {
        publish(next())
        assertTrue(repository().check().ok)
        File(dir, "library-v${built + 1}.json").appendText(" ")
        assertFalse(repository().load().downloaded)
        File(dir, "manifest.json").writeText("not json")
        assertEquals(built, repository().load().pack.packVersion)
        assertTrue(repository().check().ok)
        assertTrue(repository().load().downloaded)
        assertFalse("a library this app version cannot use is ignored", repository(appVersion = 2).load().downloaded)
    }

    @Test fun projectsChecklistsAndInputsAreKept() = runBlocking {
        val db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), LibraryDatabase::class.java).build()
        var clock = 1000L
        val records = LibraryRecords(db.dao()) { clock++ }

        val a = records.addBook("boq", "Clinic")
        val b = records.addBook("boq", "House")
        records.addBook("rfi", "Clinic")
        records.saveEntry(a, 0, mapOf("item" to "Fan coil, \"4-pipe\"", "qty" to "2", "unit" to ""))
        val e = records.entries(a).first().single()
        assertEquals(mapOf("item" to "Fan coil, \"4-pipe\"", "qty" to "2"), e.fields)
        records.saveEntry(a, e.id, e.fields + ("qty" to "3"))
        assertEquals("3", records.entries(a).first().single().fields["qty"])
        assertEquals(listOf("Clinic", "House"), records.books("boq").first().map { it.name }) // last changed first
        records.renameBook(a, "Clinic, Level 2")
        records.saveSettings(a, mapOf("vat" to "0"))
        assertEquals("Clinic, Level 2" to mapOf("vat" to "0"), records.book(a).first()!!.let { it.name to it.settings })
        records.deleteBook(a)
        assertNull(records.book(a).first())
        assertNull(records.entry(e.id))
        assertEquals("House", records.book(b).first()!!.name)

        records.saveToolInputs("duct-size", mapOf("q" to "750"))
        records.saveToolInputs("duct-size", mapOf("q" to "800"))
        assertEquals(mapOf("q" to "800"), records.toolInputs("duct-size"))
        assertEquals(emptyMap<String, String>(), records.toolInputs("other"))

        val list = TestLibrary.pack.items.flatMap { it.checklists }.first { it.id == "ahu" }
        val run = records.startRun(list, "AHU-1")
        records.saveMarks(run, mapOf("c1" to CheckMark("ok"), "c2" to CheckMark("fix", "Belt worn")))
        val saved = records.run(run).first()!!
        assertEquals(list, saved.checklist) // the record keeps its own copy of the questions
        assertEquals(CheckMark("fix", "Belt worn"), saved.marks["c2"])
        records.deleteRun(run)
        assertTrue(records.runs("ahu").first().isEmpty())
        db.close()
    }
}
