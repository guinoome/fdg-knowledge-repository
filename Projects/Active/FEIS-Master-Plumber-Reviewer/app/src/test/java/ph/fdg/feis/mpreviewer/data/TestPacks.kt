package ph.fdg.feis.mpreviewer.data

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import ph.fdg.feis.mpreviewer.data.pack.PackJson
import ph.fdg.feis.mpreviewer.data.pack.PackManifest
import ph.fdg.feis.mpreviewer.data.pack.PackValidator
import java.io.File

/** The real pack bundled in the APK, and helpers to derive test variants from it. */
object TestPacks {
    private fun file(name: String): File {
        val candidates = listOf(File("src/main/assets/content/$name"), File("app/src/main/assets/content/$name"))
        return candidates.firstOrNull { it.isFile } ?: error("bundled $name not found; run scripts/build_pack.py --channel preview --bundle")
    }

    val bundledBytes: ByteArray by lazy { file("pack.json").readBytes() }
    val bundledManifest: PackManifest by lazy { PackJson.decodeFromString(PackManifest.serializer(), file("manifest.json").readText()) }

    val source = object : BundledPackSource {
        override fun manifestBytes() = file("manifest.json").readBytes()
        override fun packBytes() = bundledBytes
    }

    fun parse(bytes: ByteArray = bundledBytes): JsonObject = Json.parseToJsonElement(bytes.toString(Charsets.UTF_8)).jsonObject

    fun encode(obj: JsonObject): ByteArray = Json.encodeToString(JsonElement.serializer(), obj).toByteArray(Charsets.UTF_8)

    fun JsonObject.with(key: String, value: JsonElement) = JsonObject(this + (key to value))

    fun JsonObject.questions(): List<JsonObject> = getValue("questions").jsonArray.map { it.jsonObject }

    /** How many questions the bundled pack has for one topic. */
    fun count(topicId: String): Int = parse().questions().count { it["topic_id"]!!.jsonPrimitive.content == topicId }

    val nextVersion: Int get() = bundledManifest.packVersion + 1

    /** The pack after the bundled one: one question re-keyed (new content_version), one removed. */
    fun version2(rekeyId: String, newKey: String, removeId: String): ByteArray {
        val p = parse()
        val qs = p.questions().filter { it["id"]!!.jsonPrimitive.content != removeId }.map { q ->
            if (q["id"]!!.jsonPrimitive.content == rekeyId) {
                q.with("correct_option", JsonPrimitive(newKey)).with("content_version", JsonPrimitive(2)).with("distractor_notes", JsonObject(emptyMap()))
            } else q
        }
        val sets = p.getValue("sets").jsonArray.map { s ->
            val sel = s.jsonObject.getValue("selection").jsonObject
            val ids = sel["question_ids"]?.jsonArray?.filter { it.jsonPrimitive.content != removeId }
            if (ids == null) s else s.jsonObject.with("selection", sel.with("question_ids", JsonArray(ids)))
        }
        return encode(p.with("pack_version", JsonPrimitive(nextVersion)).with("questions", JsonArray(qs)).with("sets", JsonArray(sets)))
    }

    /** The bundled questions relabelled for another channel and version (test fixture only). */
    fun relabel(channel: String, version: Int, status: String): ByteArray {
        val p = parse()
        val qs = p.questions().map { it.with("review_status", JsonPrimitive(status)) }
        return encode(p.with("channel", JsonPrimitive(channel)).with("pack_version", JsonPrimitive(version)).with("questions", JsonArray(qs)))
    }

    fun manifestFor(bytes: ByteArray, version: Int, channel: String = "preview") = PackManifest(
        format = PackValidator.FORMAT, formatVersion = 1, channel = channel, packVersion = version,
        packFile = "pack-v$version.json", sha256 = PackValidator.sha256Hex(bytes), sizeBytes = bytes.size.toLong(),
        releasedAt = "2026-12-23", minAppVersionCode = 1, questionCount = parse(bytes).questions().size,
    )
}
