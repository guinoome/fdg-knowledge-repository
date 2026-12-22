package ph.fdg.feis.mpreviewer.data

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.builtins.ListSerializer
import ph.fdg.feis.mpreviewer.data.pack.PackJson

/** The parts of a GitHub release this app reads. Everything else in the response is ignored. */
@Serializable
data class GitHubAsset(
    val name: String,
    @SerialName("browser_download_url") val downloadUrl: String,
)

@Serializable
data class GitHubRelease(
    @SerialName("tag_name") val tag: String,
    @SerialName("html_url") val pageUrl: String,
    val draft: Boolean = false,
    val assets: List<GitHubAsset> = emptyList(),
)

/** A published version of this app: where to download it and which build it is. */
data class AppRelease(val versionName: String, val versionCode: Int, val pageUrl: String)

sealed interface AppUpdateResult {
    data class Available(val release: AppRelease) : AppUpdateResult
    data object Current : AppUpdateResult
    data class Failed(val reason: String) : AppUpdateResult
}

fun AppUpdateResult.message(installedName: String): String = when (this) {
    is AppUpdateResult.Available -> "Version ${release.versionName} is available (you have $installedName)."
    AppUpdateResult.Current -> "This is the newest app version ($installedName)."
    is AppUpdateResult.Failed -> "App version check failed: $reason"
}

/**
 * Looks for a newer build of the app on the repository's GitHub Releases page. A release
 * counts only if its tag is `mpr-v<name>` and it carries `feis-mpr-<name>-vc<code>.apk`, and
 * only if both of its links point at this repository's releases. The app never downloads or
 * installs anything itself: it offers the release page, and Android refuses an update that is
 * not signed with the same key as the installed app.
 */
class AppUpdateChecker(
    private val fetcher: HttpFetcher,
    private val releasesApi: String,
    private val releasesPage: String,
    private val installedVersionCode: Int,
) {
    suspend fun check(): AppUpdateResult {
        val bytes = try {
            fetcher.get(releasesApi, MAX_BYTES) ?: return AppUpdateResult.Failed("release list not found")
        } catch (e: Exception) {
            return AppUpdateResult.Failed(e.message ?: "network error")
        }
        val releases = try {
            PackJson.decodeFromString(ListSerializer(GitHubRelease.serializer()), bytes.toString(Charsets.UTF_8))
        } catch (e: Exception) {
            return AppUpdateResult.Failed("release list unreadable")
        }
        val newest = releases.mapNotNull { parse(it) }.maxByOrNull { it.versionCode }
        return if (newest != null && newest.versionCode > installedVersionCode) AppUpdateResult.Available(newest) else AppUpdateResult.Current
    }

    private fun parse(r: GitHubRelease): AppRelease? {
        if (r.draft || !r.tag.startsWith(TAG_PREFIX)) return null
        val name = r.tag.removePrefix(TAG_PREFIX)
        if (!VERSION_RE.matches(name)) return null
        if (!r.pageUrl.startsWith(releasesPage)) return null
        val apk = r.assets.firstNotNullOfOrNull { a -> APK_RE.matchEntire(a.name)?.let { m -> a to m } } ?: return null
        val (asset, match) = apk
        if (match.groupValues[1] != name) return null
        if (!asset.downloadUrl.startsWith(releasesPage + "download/")) return null
        val code = match.groupValues[2].toIntOrNull() ?: return null
        return AppRelease(name, code, r.pageUrl)
    }

    companion object {
        const val TAG_PREFIX = "mpr-v"
        const val MAX_BYTES = 512L * 1024
        private val VERSION_RE = Regex("""\d{1,3}\.\d{1,3}\.\d{1,3}""")
        private val APK_RE = Regex("""feis-mpr-(\d{1,3}\.\d{1,3}\.\d{1,3})-vc(\d{1,9})\.apk""")
    }
}
