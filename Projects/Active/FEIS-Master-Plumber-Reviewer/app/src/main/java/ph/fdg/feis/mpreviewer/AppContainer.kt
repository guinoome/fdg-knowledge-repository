package ph.fdg.feis.mpreviewer

import android.content.Context
import android.os.SystemClock
import android.provider.Settings
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import ph.fdg.feis.mpreviewer.data.AppUpdateChecker
import ph.fdg.feis.mpreviewer.data.AppUpdateResult
import ph.fdg.feis.mpreviewer.data.AttemptRepository
import ph.fdg.feis.mpreviewer.data.BundledPackSource
import ph.fdg.feis.mpreviewer.data.ContentRepository
import ph.fdg.feis.mpreviewer.data.HttpFetcher
import ph.fdg.feis.mpreviewer.data.HttpsFetcher
import ph.fdg.feis.mpreviewer.data.SettingsRepository
import ph.fdg.feis.mpreviewer.data.StudyRepository
import ph.fdg.feis.mpreviewer.data.UpdateResult
import ph.fdg.feis.mpreviewer.data.UpdateService
import ph.fdg.feis.mpreviewer.data.db.AppDatabase
import ph.fdg.feis.mpreviewer.domain.ClockReading
import ph.fdg.feis.mpreviewer.data.message
import ph.fdg.feis.mpreviewer.domain.TimeSource
import ph.fdg.feis.mpreviewer.library.LibraryDatabase
import ph.fdg.feis.mpreviewer.library.LibraryRecords
import ph.fdg.feis.mpreviewer.library.LibraryRepository
import ph.fdg.feis.mpreviewer.live.LiveDatabase
import ph.fdg.feis.mpreviewer.live.LiveRounds
import java.io.File

private val Context.settingsStore by preferencesDataStore(name = "settings")

class AndroidTimeSource(private val context: Context) : TimeSource {
    override fun now(): ClockReading = ClockReading(
        wallMillis = System.currentTimeMillis(),
        elapsedRealtimeMillis = SystemClock.elapsedRealtime(),
        bootCount = runCatching { Settings.Global.getInt(context.contentResolver, Settings.Global.BOOT_COUNT) }.getOrDefault(-1),
    )
}

class AssetPackSource(private val context: Context) : BundledPackSource {
    override fun manifestBytes(): ByteArray = context.assets.open("content/manifest.json").use { it.readBytes() }
    override fun packBytes(): ByteArray = context.assets.open("content/pack.json").use { it.readBytes() }
}

/** Manual dependency wiring: one instance per process, created by [MprApplication]. */
class AppContainer(context: Context, db: AppDatabase? = null, fetcher: HttpFetcher = HttpsFetcher(), libraryDb: LibraryDatabase? = null, liveDb: LiveDatabase? = null) {
    private val app = context.applicationContext
    val database: AppDatabase = db ?: AppDatabase.build(app)
    val timeSource: TimeSource = AndroidTimeSource(app)
    val content = ContentRepository(database, BuildConfig.VERSION_CODE) { System.currentTimeMillis() }
    val attempts = AttemptRepository(database, timeSource)
    val study = StudyRepository(database) { System.currentTimeMillis() }
    val settings = SettingsRepository(app.settingsStore)
    val bundled: BundledPackSource = AssetPackSource(app)
    val updates = UpdateService(content, fetcher, BuildConfig.CONTENT_BASE_URL, BuildConfig.VERSION_CODE)
    val appUpdates = AppUpdateChecker(fetcher, BuildConfig.APP_RELEASES_API, BuildConfig.APP_RELEASES_PAGE, BuildConfig.VERSION_CODE)

    /** For saving the last change when its screen has just closed. */
    val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)

    /** The HVAC and MEP library, and what the person has saved with it. */
    val library = LibraryRepository(
        dir = File(app.filesDir, "library"),
        bundled = { name -> app.assets.open("library/$name").use { it.readBytes() } },
        fetcher = fetcher,
        baseUrl = BuildConfig.LIBRARY_BASE_URL,
        appVersionCode = BuildConfig.VERSION_CODE,
    )
    val records = LibraryRecords((libraryDb ?: LibraryDatabase.build(app)).dao()) { System.currentTimeMillis() }

    /** Live exams: those still open and those finished. */
    val liveRounds = LiveRounds((liveDb ?: LiveDatabase.build(app)).dao()) { System.currentTimeMillis() }

    /** Looks for new questions, a new library and a new app version. One failing never stops the others. */
    suspend fun checkForUpdates(): String {
        val questions = runCatching { updates.check(settings.current().channel) }.getOrElse { UpdateResult.Failed(it.message ?: "unexpected error") }
        val content = questions.message() + " " + library.check().message
        settings.recordUpdateCheck(System.currentTimeMillis(), content)
        val newest = runCatching { appUpdates.check() }.getOrElse { AppUpdateResult.Failed(it.message ?: "unexpected error") }
        settings.recordAppCheck(newest, BuildConfig.VERSION_NAME)
        return content + " " + newest.message(BuildConfig.VERSION_NAME)
    }
}
