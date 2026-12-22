package ph.fdg.feis.mpreviewer

import ph.fdg.feis.mpreviewer.data.AppUpdateChecker
import android.content.Context
import android.os.SystemClock
import android.provider.Settings
import androidx.datastore.preferences.preferencesDataStore
import ph.fdg.feis.mpreviewer.data.AttemptRepository
import ph.fdg.feis.mpreviewer.data.BundledPackSource
import ph.fdg.feis.mpreviewer.data.ContentRepository
import ph.fdg.feis.mpreviewer.data.HttpFetcher
import ph.fdg.feis.mpreviewer.data.HttpsFetcher
import ph.fdg.feis.mpreviewer.data.SettingsRepository
import ph.fdg.feis.mpreviewer.data.StudyRepository
import ph.fdg.feis.mpreviewer.data.UpdateService
import ph.fdg.feis.mpreviewer.data.db.AppDatabase
import ph.fdg.feis.mpreviewer.domain.ClockReading
import ph.fdg.feis.mpreviewer.domain.TimeSource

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
class AppContainer(context: Context, db: AppDatabase? = null, fetcher: HttpFetcher = HttpsFetcher()) {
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
}
