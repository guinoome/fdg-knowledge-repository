package ph.fdg.feis.mpreviewer.data

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.floatPreferencesKey
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.longPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map

enum class ThemeMode { SYSTEM, LIGHT, DARK }

/**
 * Learner preferences. The pass mark, exam length and time are practice settings only;
 * the official MPLE passing rule has not been verified from a primary source.
 */
data class AppSettings(
    val theme: ThemeMode = ThemeMode.SYSTEM,
    val textScale: Float = 1.0f,
    val passMarkPercent: Int = 70,
    val randomExamCount: Int = 20,
    val randomExamMinutes: Int = 30,
    val autoUpdate: Boolean = true,
    val channel: String = "preview",
    val lastUpdateCheck: Long = 0L,
    val lastUpdateMessage: String = "",
)

class SettingsRepository(private val store: DataStore<Preferences>) {
    private object Keys {
        val theme = stringPreferencesKey("theme")
        val textScale = floatPreferencesKey("text_scale")
        val passMark = intPreferencesKey("pass_mark")
        val randomCount = intPreferencesKey("random_count")
        val randomMinutes = intPreferencesKey("random_minutes")
        val autoUpdate = booleanPreferencesKey("auto_update")
        val channel = stringPreferencesKey("channel")
        val lastCheck = longPreferencesKey("last_check")
        val lastMessage = stringPreferencesKey("last_message")
    }

    val settings: Flow<AppSettings> = store.data.map { p ->
        AppSettings(
            theme = p[Keys.theme]?.let { runCatching { ThemeMode.valueOf(it) }.getOrNull() } ?: ThemeMode.SYSTEM,
            textScale = (p[Keys.textScale] ?: 1.0f).coerceIn(0.85f, 1.6f),
            passMarkPercent = (p[Keys.passMark] ?: 70).coerceIn(1, 100),
            randomExamCount = (p[Keys.randomCount] ?: 20).coerceIn(5, 500),
            randomExamMinutes = (p[Keys.randomMinutes] ?: 30).coerceIn(5, 600),
            autoUpdate = p[Keys.autoUpdate] ?: true,
            channel = p[Keys.channel]?.takeIf { it == "preview" || it == "release" } ?: "preview",
            lastUpdateCheck = p[Keys.lastCheck] ?: 0L,
            lastUpdateMessage = p[Keys.lastMessage] ?: "",
        )
    }

    suspend fun current(): AppSettings = settings.first()

    suspend fun setTheme(v: ThemeMode) = store.edit { it[Keys.theme] = v.name }
    suspend fun setTextScale(v: Float) = store.edit { it[Keys.textScale] = v }
    suspend fun setPassMark(v: Int) = store.edit { it[Keys.passMark] = v.coerceIn(1, 100) }
    suspend fun setRandomExam(count: Int, minutes: Int) = store.edit {
        it[Keys.randomCount] = count.coerceIn(5, 500)
        it[Keys.randomMinutes] = minutes.coerceIn(5, 600)
    }
    suspend fun setAutoUpdate(v: Boolean) = store.edit { it[Keys.autoUpdate] = v }
    suspend fun setChannel(v: String) = store.edit { it[Keys.channel] = v }
    suspend fun recordUpdateCheck(at: Long, message: String) = store.edit {
        it[Keys.lastCheck] = at
        it[Keys.lastMessage] = message.take(300)
    }
}
