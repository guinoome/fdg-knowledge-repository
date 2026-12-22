package ph.fdg.feis.mpreviewer.data

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonPrimitive
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import ph.fdg.feis.mpreviewer.data.TestPacks.questions
import ph.fdg.feis.mpreviewer.data.TestPacks.with
import ph.fdg.feis.mpreviewer.data.pack.PackValidator

class PackValidatorTest {

    private fun errorsOf(bytes: ByteArray, sha: String? = null, channel: String? = null, app: Int = 1): List<String> =
        when (val r = PackValidator.validate(bytes, app, sha, channel)) {
            is PackValidator.Result.Valid -> emptyList()
            is PackValidator.Result.Invalid -> r.errors
        }

    /** Replaces the first question with [edit] applied, keeping everything else. */
    private fun editFirstQuestion(edit: (kotlinx.serialization.json.JsonObject) -> kotlinx.serialization.json.JsonObject): ByteArray {
        val p = TestPacks.parse()
        val qs = p.questions().toMutableList()
        qs[0] = edit(qs[0])
        return TestPacks.encode(p.with("questions", JsonArray(qs)))
    }

    @Test fun bundledPackIsValidAndMatchesItsManifest() {
        val m = TestPacks.bundledManifest
        assertEquals(emptyList<String>(), PackValidator.validateManifest(m, 1))
        assertEquals(emptyList<String>(), errorsOf(TestPacks.bundledBytes, m.sha256, m.channel))
        assertEquals(m.sizeBytes, TestPacks.bundledBytes.size.toLong())
        val r = PackValidator.validate(TestPacks.bundledBytes, 1) as PackValidator.Result.Valid
        assertEquals(m.questionCount, r.pack.questions.size)
        assertTrue("preview packs carry only allowed statuses", r.pack.questions.all { it.reviewStatus in PackValidator.CHANNEL_STATUSES.getValue("preview") })
    }

    @Test fun checksumMismatchIsRejected() {
        val errors = errorsOf(TestPacks.bundledBytes, sha = "0".repeat(64))
        assertEquals(listOf("pack checksum does not match the manifest"), errors)
    }

    @Test fun wrongChannelIsRejected() {
        assertTrue(errorsOf(TestPacks.bundledBytes, channel = "release").any { "channel" in it })
    }

    @Test fun releaseChannelRefusesUnreviewedQuestions() {
        val bytes = TestPacks.encode(TestPacks.parse().with("channel", JsonPrimitive("release")))
        assertTrue(errorsOf(bytes).any { "not allowed in channel release" in it })
    }

    @Test fun packForNewerAppIsRejected() {
        val bytes = TestPacks.encode(TestPacks.parse().with("min_app_version_code", JsonPrimitive(999)))
        assertTrue(errorsOf(bytes).any { "app version" in it })
    }

    @Test fun garbageIsRejectedWithoutThrowing() {
        assertTrue(errorsOf("{not json".toByteArray()).isNotEmpty())
        assertTrue(errorsOf(ByteArray(0)).isNotEmpty())
    }

    @Test fun lawQuestionWithoutQuoteIsRejected() {
        val p = TestPacks.parse()
        val qs = p.questions().map { q -> if (q["source_type"]?.let { (it as JsonPrimitive).content } == "law") q.with("source_quote", JsonNull) else q }
        assertTrue(errorsOf(TestPacks.encode(p.with("questions", JsonArray(qs)))).any { "source quote" in it })
    }

    @Test fun boardExamClaimsAreRejected() {
        val bytes = editFirstQuestion { it.with("explanation", JsonPrimitive("This is an actual board exam question.")) }
        assertTrue(errorsOf(bytes).any { "forbidden phrase" in it })
    }

    @Test fun markupAndControlCharactersAreRejected() {
        val bytes = editFirstQuestion { it.with("question_text", JsonPrimitive("Hello <script>alert(1)</script>")) }
        assertTrue(errorsOf(bytes).any { "markup" in it })
    }

    @Test fun correctOptionMustExist() {
        val bytes = editFirstQuestion { it.with("correct_option", JsonPrimitive("F")) }
        assertTrue(errorsOf(bytes).any { "correct option" in it })
    }

    @Test fun nonHttpsSourceUrlIsRejected() {
        val bytes = editFirstQuestion { it.with("source_url", JsonPrimitive("http://example.com/x")) }
        assertTrue(errorsOf(bytes).any { "https" in it })
    }

    @Test fun manifestRejectsPathTraversalAndBadHashes() {
        val good = TestPacks.bundledManifest
        assertTrue(PackValidator.validateManifest(good.copy(packFile = "../../evil.json"), 1).isNotEmpty())
        assertTrue(PackValidator.validateManifest(good.copy(packFile = "https://evil.example/pack-v9.json"), 1).isNotEmpty())
        assertTrue(PackValidator.validateManifest(good.copy(sha256 = "XYZ"), 1).isNotEmpty())
        assertTrue(PackValidator.validateManifest(good.copy(sizeBytes = 0), 1).isNotEmpty())
        assertTrue(PackValidator.validateManifest(good.copy(channel = "beta"), 1).isNotEmpty())
    }
}
