package ph.fdg.feis.mpreviewer.data

import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.IOException

private const val API = "https://api.example.test/repos/o/r/releases?per_page=30"
private const val PAGE = "https://github.com/o/r/releases/"

private class OneUrlFetcher(var body: String?, var fail: Boolean = false) : HttpFetcher {
    override suspend fun get(url: String, maxBytes: Long): ByteArray? {
        assertEquals(API, url)
        if (fail) throw IOException("offline")
        return body?.toByteArray()
    }
}

/** One release as GitHub's API returns it, with only the fields the app reads plus some it ignores. */
private fun release(tag: String, apk: String?, draft: Boolean = false, page: String = PAGE + "tag/$tag", download: String = PAGE + "download/$tag/") =
    """{"id":1,"tag_name":"$tag","html_url":"$page","draft":$draft,"prerelease":false,"body":"notes",
       "assets":[${if (apk == null) "" else """{"name":"$apk","size":11000000,"browser_download_url":"$download$apk"}"""}]}"""

class AppUpdateCheckerTest {
    private fun checker(fetcher: HttpFetcher, installed: Int = 1) = AppUpdateChecker(fetcher, API, PAGE, installed)

    @Test fun newerReleaseIsOfferedWithItsPage() = runBlocking {
        val f = OneUrlFetcher("[${release("mpr-v0.2.0", "feis-mpr-0.2.0-vc2.apk")}]")
        val r = checker(f).check()
        assertEquals(AppUpdateResult.Available(AppRelease("0.2.0", 2, PAGE + "tag/mpr-v0.2.0")), r)
        assertEquals("Version 0.2.0 is available (you have 0.1.0).", r.message("0.1.0"))
    }

    @Test fun sameOrOlderBuildIsCurrent() = runBlocking {
        val f = OneUrlFetcher("[${release("mpr-v0.2.0", "feis-mpr-0.2.0-vc2.apk")}]")
        assertEquals(AppUpdateResult.Current, checker(f, installed = 2).check())
        assertEquals(AppUpdateResult.Current, checker(f, installed = 3).check())
        assertEquals(AppUpdateResult.Current, checker(OneUrlFetcher("[]")).check())
    }

    @Test fun picksTheHighestBuildAmongSeveral() = runBlocking {
        val f = OneUrlFetcher(
            "[${release("mpr-v0.2.0", "feis-mpr-0.2.0-vc2.apk")},${release("mpr-v0.4.1", "feis-mpr-0.4.1-vc5.apk")},${release("mpr-v0.3.0", "feis-mpr-0.3.0-vc4.apk")}]",
        )
        assertEquals(5, (checker(f).check() as AppUpdateResult.Available).release.versionCode)
    }

    @Test fun ignoresDraftsOtherProjectsAndAnythingThatDoesNotAddUp() = runBlocking {
        val ignored = listOf(
            release("mpr-v0.9.0", "feis-mpr-0.9.0-vc9.apk", draft = true),            // not published
            release("fbpois-v1.0.0", "feis-mpr-1.0.0-vc10.apk"),                      // another project's tag
            release("mpr-v0.8.0", "feis-mpr-0.7.0-vc8.apk"),                          // file and tag disagree
            release("mpr-v0.8.1", "app-release.apk"),                                 // no build number
            release("mpr-v0.8.2", null),                                              // no file at all
            release("mpr-v0.8.3", "feis-mpr-0.8.3-vc11.apk", page = "https://evil.example/r"),          // page elsewhere
            release("mpr-v0.8.4", "feis-mpr-0.8.4-vc12.apk", download = "https://evil.example/d/"),     // file elsewhere
            release("mpr-vlatest", "feis-mpr-latest-vc13.apk"),                       // not a version
        )
        assertEquals(AppUpdateResult.Current, checker(OneUrlFetcher(ignored.joinToString(",", "[", "]"))).check())
    }

    @Test fun offlineGarbageAndMissingListAreReportedNotThrown() = runBlocking {
        assertTrue(checker(OneUrlFetcher("[]", fail = true)).check() is AppUpdateResult.Failed)
        assertTrue(checker(OneUrlFetcher("<html>rate limited</html>")).check() is AppUpdateResult.Failed)
        assertTrue(checker(OneUrlFetcher(null)).check() is AppUpdateResult.Failed)
    }
}
