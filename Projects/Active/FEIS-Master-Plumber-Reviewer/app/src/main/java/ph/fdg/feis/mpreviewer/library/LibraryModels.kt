package ph.fdg.feis.mpreviewer.library

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/**
 * The library pack produced by scripts/build_library.py in the FEIS-HVAC-MEP-Library project.
 * Guides, calculators, trackers and checklists are all data, so new ones arrive with a content
 * update and need no new app version. Unknown fields are ignored.
 */
@Serializable
data class LibraryManifest(
    val format: String,
    @SerialName("format_version") val formatVersion: Int,
    @SerialName("pack_version") val packVersion: Int,
    @SerialName("released_at") val releasedAt: String,
    @SerialName("min_app_version_code") val minAppVersionCode: Int,
    @SerialName("pack_file") val packFile: String,
    val sha256: String,
    @SerialName("size_bytes") val sizeBytes: Long,
    @SerialName("item_count") val itemCount: Int,
)

@Serializable
data class LibraryPack(
    val format: String,
    @SerialName("format_version") val formatVersion: Int,
    @SerialName("pack_version") val packVersion: Int,
    @SerialName("released_at") val releasedAt: String,
    @SerialName("min_app_version_code") val minAppVersionCode: Int,
    val title: String,
    val notice: String,
    val disclaimer: String,
    val functions: Map<String, PackFunction> = emptyMap(),
    val sources: List<LibSource>,
    val items: List<LibItem>,
)

@Serializable data class PackFunction(val params: List<String>, val expr: String)

@Serializable data class LibSource(val id: String, val title: String, val issuer: String, val edition: String, val url: String? = null, val use: String = "")

@Serializable data class LibRef(@SerialName("source_id") val sourceId: String, val locator: String = "")

@Serializable
data class LibItem(
    val id: String,
    val number: Int,
    val kind: String,
    val version: Int = 1,
    val title: String,
    val summary: String,
    val sources: List<LibRef> = emptyList(),
    val related: List<String> = emptyList(),
    val sections: List<LibSection> = emptyList(),
    val tools: List<LibTool> = emptyList(),
    val registers: List<LibRegister> = emptyList(),
    val checklists: List<LibChecklist> = emptyList(),
)

@Serializable data class LibSection(val title: String = "", val blocks: List<LibBlock>)

/** One piece of a guide. [type] is p, list, steps, formula, note, warning, table or example. */
@Serializable
data class LibBlock(
    val type: String,
    val text: String = "",
    val title: String = "",
    val items: List<String> = emptyList(),
    val headers: List<String> = emptyList(),
    val rows: List<List<String>> = emptyList(),
)

@Serializable data class LibChoice(val label: String, val value: Double)

@Serializable
data class LibInput(
    val id: String,
    val label: String,
    val unit: String = "",
    val default: Double,
    val min: Double? = null,
    val max: Double? = null,
    val help: String = "",
    val choices: List<LibChoice> = emptyList(),
    /** Shown only while this holds; it may use inputs above it. */
    @SerialName("when") val shownWhen: String? = null,
)

@Serializable data class LibStep(val id: String, val expr: String)

/** A worked-out value. [unit] "date" and "flag" are shown as a date and as yes or no. */
@Serializable
data class LibOutput(val id: String, val label: String, val unit: String = "", val places: Int = 2, val expr: String, val headline: Boolean = false) {
    /** A column that only feeds the totals, and is not shown on its own. */
    val hidden get() = label == "-"
}

@Serializable data class LibAlert(val level: String, @SerialName("when") val shownWhen: String, val text: String)

@Serializable data class LibCase(val inputs: Map<String, Double>, val results: Map<String, Double?>)

@Serializable
data class LibTool(
    val id: String,
    val title: String,
    val intro: String = "",
    val inputs: List<LibInput>,
    val steps: List<LibStep> = emptyList(),
    val outputs: List<LibOutput>,
    val alerts: List<LibAlert> = emptyList(),
    val method: List<String> = emptyList(),
    val assumptions: List<String> = emptyList(),
    /** Solved by the builder; the phone must reproduce them before it accepts a downloaded pack. */
    val cases: List<LibCase> = emptyList(),
)

@Serializable
data class LibField(
    val id: String,
    val label: String,
    /** text, note, number, date or choice. */
    val type: String,
    val required: Boolean = false,
    val choices: List<LibChoice> = emptyList(),
    val default: Double? = null,
    val min: Double? = null,
    val max: Double? = null,
    val help: String = "",
    @SerialName("default_today") val defaultToday: Boolean = false,
) {
    val isText get() = type == "text" || type == "note"
}

@Serializable
data class LibRegister(
    val id: String,
    val title: String,
    val intro: String = "",
    /** What one book and one line are called, such as Project and RFI. */
    val book: String,
    val entry: String,
    val settings: List<LibInput> = emptyList(),
    val fields: List<LibField>,
    val columns: List<LibOutput> = emptyList(),
    val totals: List<LibOutput> = emptyList(),
    /** Second line of an entry in the list, and the text used when sharing one; {id} stands for a value. */
    val line: String = "",
    val share: String = "",
) {
    val shown get() = columns.filter { !it.hidden }
}

@Serializable data class LibCheck(val id: String, val text: String, val detail: String = "")

@Serializable data class LibGroup(val title: String, val checks: List<LibCheck>)

@Serializable data class LibChecklist(val id: String, val title: String, val intro: String = "", val groups: List<LibGroup>) {
    val size get() = groups.sumOf { it.checks.size }
}
