package ph.fdg.feis.mpreviewer.data

import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import kotlinx.coroutines.runBlocking
import kotlinx.serialization.encodeToString
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import ph.fdg.feis.mpreviewer.data.db.AppDatabase
import ph.fdg.feis.mpreviewer.data.pack.PackJson
import ph.fdg.feis.mpreviewer.data.pack.PackManifest
import java.io.IOException

private class FakeFetcher(val files: MutableMap<String, ByteArray> = mutableMapOf(), var fail: Boolean = false) : HttpFetcher {
    val requested = mutableListOf<String>()
    override suspend fun get(url: String, maxBytes: Long): ByteArray? {
        requested += url
        if (fail) throw IOException("offline")
        val b = files[url] ?: return null
        if (b.size > maxBytes) throw IOException("too large")
        return b
    }
}

@RunWith(AndroidJUnit4::class)
class UpdateServiceTest {
    private val base = "https://example.test/content/dist"
    private lateinit var db: AppDatabase
    private lateinit var content: ContentRepository
    private val fetcher = FakeFetcher()
    private lateinit var updates: UpdateService

    @Before fun setUp() {
        db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), AppDatabase::class.java).build()
        content = ContentRepository(db, 1) { 0L }
        updates = UpdateService(content, fetcher, base, appVersionCode = 1)
        runBlocking { content.ensureBundled(TestPacks.source) }
    }

    @After fun tearDown() = db.close()

    private fun publish(bytes: ByteArray, manifest: PackManifest, channel: String = "preview") {
        fetcher.files["$base/$channel/manifest.json"] = PackJson.encodeToString(manifest).toByteArray()
        fetcher.files["$base/$channel/${manifest.packFile}"] = bytes
    }

    @Test fun newerPackIsDownloadedVerifiedAndImported() = runBlocking {
        val v2 = TestPacks.version2("MP-ARI-0001", "A", "MP-ARI-0002")
        publish(v2, TestPacks.manifestFor(v2, TestPacks.nextVersion))
        val r = updates.check("preview")
        assertEquals(UpdateResult.Updated(TestPacks.nextVersion, TestPacks.bundledManifest.questionCount - 1), r)
        assertEquals(TestPacks.nextVersion, content.currentRelease()!!.packVersion)
        assertEquals("update", content.currentRelease()!!.origin)
    }

    @Test fun samePackIsUpToDateWithoutDownloadingIt() = runBlocking {
        publish(TestPacks.bundledBytes, TestPacks.bundledManifest)
        assertEquals(UpdateResult.UpToDate(TestPacks.bundledManifest.packVersion), updates.check("preview"))
        assertEquals(listOf("$base/preview/manifest.json"), fetcher.requested)
    }

    @Test fun tamperedPackIsRefusedAndNothingChanges() = runBlocking {
        val v2 = TestPacks.version2("MP-ARI-0001", "A", "MP-ARI-0002")
        val manifest = TestPacks.manifestFor(v2, TestPacks.nextVersion)
        val tampered = v2.copyOf().also { it[it.size / 2] = (it[it.size / 2] + 1).toByte() }
        publish(tampered, manifest)
        assertTrue(updates.check("preview") is UpdateResult.Failed)
        assertEquals(TestPacks.bundledManifest.packVersion, content.currentRelease()!!.packVersion)
        assertEquals(TestPacks.bundledManifest.questionCount, content.activeQuestions().size)
    }

    @Test fun unpublishedChannelOfflineAndBadManifestsAreReported() = runBlocking {
        assertEquals(UpdateResult.NotPublished, updates.check("release"))
        fetcher.fail = true
        assertTrue(updates.check("preview") is UpdateResult.Failed)
        fetcher.fail = false
        fetcher.files["$base/preview/manifest.json"] = "not json".toByteArray()
        assertTrue(updates.check("preview") is UpdateResult.Failed)
        val v2 = TestPacks.version2("MP-ARI-0001", "A", "MP-ARI-0002")
        publish(v2, TestPacks.manifestFor(v2, TestPacks.nextVersion).copy(packFile = "../secret.json"))
        assertTrue(updates.check("preview") is UpdateResult.Failed)
        assertTrue(updates.check("beta") is UpdateResult.Failed)
        assertEquals(TestPacks.bundledManifest.packVersion, content.currentRelease()!!.packVersion)
    }

    @Test fun manifestClaimingAnotherChannelIsRefused() = runBlocking {
        val v2 = TestPacks.version2("MP-ARI-0001", "A", "MP-ARI-0002")
        publish(v2, TestPacks.manifestFor(v2, TestPacks.nextVersion, channel = "release"), channel = "preview")
        assertTrue(updates.check("preview") is UpdateResult.Failed)
    }
}
