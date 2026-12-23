package ph.fdg.feis.mpreviewer.library

import kotlinx.serialization.encodeToString
import ph.fdg.feis.mpreviewer.data.pack.PackJson
import java.io.File
import java.security.MessageDigest

/** The real library bundled in the APK, and helpers to make newer versions of it. */
object TestLibrary {
    private fun file(name: String) = listOf(File("src/main/assets/library/$name"), File("app/src/main/assets/library/$name")).firstOrNull { it.isFile }
        ?: error("bundled $name not found; run scripts/build_library.py --write in the library project")

    fun bundled(name: String): ByteArray = file(name).readBytes()
    val manifest: LibraryManifest by lazy { PackJson.decodeFromString(LibraryManifest.serializer(), file("manifest.json").readText()) }
    val pack: LibraryPack by lazy { PackJson.decodeFromString(LibraryPack.serializer(), file("library.json").readText()) }

    fun encode(p: LibraryPack): ByteArray = PackJson.encodeToString(p).toByteArray()
    fun manifestFor(p: LibraryPack, bytes: ByteArray): ByteArray = PackJson.encodeToString(
        LibraryManifest(
            p.format, p.formatVersion, p.packVersion, p.releasedAt, p.minAppVersionCode, "library-v${p.packVersion}.json",
            MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }, bytes.size.toLong(), p.items.size,
        ),
    ).toByteArray()
}
