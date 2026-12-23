package ph.fdg.feis.mpreviewer.ui.library

import android.content.Context
import android.content.Intent
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.PressInteraction
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Clear
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DatePicker
import androidx.compose.material3.DatePickerDialog
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExposedDropdownMenuBox
import androidx.compose.material3.ExposedDropdownMenuDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.MenuAnchorType
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberDatePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import ph.fdg.feis.mpreviewer.library.LibAlert
import ph.fdg.feis.mpreviewer.library.LibBlock
import ph.fdg.feis.mpreviewer.library.LibChoice
import ph.fdg.feis.mpreviewer.library.LibOutput
import ph.fdg.feis.mpreviewer.library.Values
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.pretty
import ph.fdg.feis.mpreviewer.ui.theme.LocalStatusColors

/** Turns **bold** and the powers ^2 and ^3 into styled text. */
fun rich(text: String): AnnotatedString = buildAnnotatedString {
    pretty(text).split("**").forEachIndexed { i, part ->
        if (i % 2 == 1) withStyle(SpanStyle(fontWeight = FontWeight.SemiBold)) { append(part) } else append(part)
    }
}

@Composable
fun RichText(text: String, modifier: Modifier = Modifier, style: TextStyle = MaterialTheme.typography.bodyLarge, color: Color = Color.Unspecified) =
    Text(rich(text), modifier = modifier, style = style, color = color)

@Composable
private fun Numbered(mark: String, text: String) = Row(Modifier.fillMaxWidth()) {
    Text(mark, style = MaterialTheme.typography.bodyLarge, modifier = Modifier.widthIn(min = 24.dp))
    RichText(text, Modifier.weight(1f))
}

@Composable
private fun Tinted(color: Color, content: Color, icon: @Composable () -> Unit, body: @Composable () -> Unit) =
    Surface(color = color, contentColor = content, shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth()) {
        Row(Modifier.padding(12.dp)) {
            icon()
            Spacer(Modifier.size(8.dp))
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) { body() }
        }
    }

/** One piece of a guide. */
@Composable
fun BlockView(block: LibBlock) {
    val scheme = MaterialTheme.colorScheme
    val status = LocalStatusColors.current
    when (block.type) {
        "list" -> Column(verticalArrangement = Arrangement.spacedBy(4.dp)) { block.items.forEach { Numbered("\u2022", it) } }
        "steps" -> Column(verticalArrangement = Arrangement.spacedBy(4.dp)) { block.items.forEachIndexed { i, s -> Numbered("${i + 1}.", s) } }
        "formula" -> Surface(color = scheme.primaryContainer, contentColor = scheme.onPrimaryContainer, shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth()) {
            Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) { block.items.forEach { RichText(it) } }
        }
        "note" -> Tinted(scheme.secondaryContainer, scheme.onSecondaryContainer, { Icon(Icons.Filled.Info, null, Modifier.size(20.dp)) }) {
            RichText(block.text, style = MaterialTheme.typography.bodyMedium)
        }
        "warning" -> Tinted(status.cautionContainer, status.onCautionContainer, { Icon(Icons.Filled.Warning, "Warning", Modifier.size(20.dp)) }) {
            RichText(block.text, style = MaterialTheme.typography.bodyMedium)
        }
        "example" -> Surface(color = scheme.surfaceVariant, shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth()) {
            Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("Example: ${block.title}", style = MaterialTheme.typography.titleSmall)
                block.items.forEach { RichText(it, style = MaterialTheme.typography.bodyMedium) }
            }
        }
        "table" -> TableView(block)
        else -> RichText(block.text) // plain paragraphs, and any block type a later pack may add
    }
}

@Composable
private fun TableView(block: LibBlock) = Column(Modifier.fillMaxWidth()) {
    @Composable
    fun line(cells: List<String>, header: Boolean) = Row(
        Modifier.fillMaxWidth().padding(vertical = 8.dp).then(
            // Read a row as "heading: value" so a table makes sense without seeing it.
            if (header) Modifier else Modifier.semantics(mergeDescendants = true) {
                contentDescription = cells.withIndex().joinToString(". ") { (i, c) -> "${block.headers.getOrElse(i) { "" }}: ${pretty(c).replace("**", "")}" }
            },
        ),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        cells.forEachIndexed { i, c ->
            Text(rich(c), Modifier.weight(if (i == 0) 1.2f else 1f), style = MaterialTheme.typography.bodyMedium, fontWeight = if (header) FontWeight.SemiBold else null)
        }
    }
    line(block.headers, true)
    block.rows.forEach { HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant); line(it, false) }
}

@Composable
fun AlertView(alert: LibAlert) {
    val status = LocalStatusColors.current
    val stop = alert.level == "stop"
    Tinted(
        if (stop) status.incorrectContainer else status.cautionContainer,
        if (stop) status.onIncorrectContainer else status.onCautionContainer,
        { Icon(Icons.Filled.Warning, null, Modifier.size(20.dp)) },
    ) {
        Text(if (stop) "Stop and check" else "Check this", style = MaterialTheme.typography.titleSmall)
        RichText(alert.text, style = MaterialTheme.typography.bodyMedium)
    }
}

/** Worked-out values: the most important first and large, then the rest in order. */
@Composable
fun ResultsCard(title: String, outputs: List<LibOutput>, values: Map<String, Double>, note: String? = null) = InfoCard {
    Text(title, style = MaterialTheme.typography.titleSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    outputs.filter { it.headline }.forEach { o ->
        Column(Modifier.fillMaxWidth().semantics(mergeDescendants = true) {}) {
            Text(o.label, style = MaterialTheme.typography.bodyMedium)
            Text(pretty(Values.show(values[o.id] ?: Double.NaN, o.places, o.unit)), style = MaterialTheme.typography.headlineSmall, color = MaterialTheme.colorScheme.primary)
        }
    }
    outputs.filter { !it.headline }.forEach { ResultRow(it, values[it.id]) }
    if (note != null) Text(note, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

@Composable
fun ResultRow(o: LibOutput, value: Double?) = Row(Modifier.fillMaxWidth().semantics(mergeDescendants = true) {}, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
    Text(pretty(o.label), Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
    Text(pretty(Values.show(value ?: Double.NaN, o.places, o.unit)), style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold, textAlign = TextAlign.End)
}

/**
 * A number with its unit. Number keyboards often have no minus key, so a value that may be
 * negative also gets a button that changes its sign.
 */
@Composable
fun NumberField(label: String, value: String, onChange: (String) -> Unit, unit: String = "", help: String = "", problem: String? = null, negative: Boolean = false) = OutlinedTextField(
    value = value,
    onValueChange = { onChange(it.take(24)) },
    label = { Text(pretty(label)) },
    suffix = if (unit.isBlank()) null else ({ Text(pretty(unit)) }),
    trailingIcon = if (!negative) null else ({
        TextButton(onClick = { onChange(if (value.trim().startsWith("-")) value.trim().drop(1) else "-" + value.trim()) }, modifier = Modifier.semantics { contentDescription = "Change sign of $label" }) { Text("+/\u2212") }
    }),
    supportingText = if (problem == null && help.isBlank()) null else ({ Text(problem ?: pretty(help)) }),
    isError = problem != null,
    singleLine = true,
    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal, imeAction = ImeAction.Next),
    modifier = Modifier.fillMaxWidth(),
)

@Composable
fun WordsField(label: String, value: String, onChange: (String) -> Unit, long: Boolean = false, help: String = "", problem: String? = null) = OutlinedTextField(
    value = value,
    onValueChange = { onChange(it.take(if (long) 4000 else 200)) },
    label = { Text(label) },
    supportingText = if (problem == null && help.isBlank()) null else ({ Text(problem ?: help) }),
    isError = problem != null,
    singleLine = !long,
    minLines = if (long) 3 else 1,
    keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Sentences, imeAction = if (long) ImeAction.Default else ImeAction.Next),
    modifier = Modifier.fillMaxWidth(),
)

/** Pick one. [clearable] adds a "Not set" choice. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ChoiceField(label: String, choices: List<LibChoice>, value: Double?, onChange: (Double?) -> Unit, help: String = "", clearable: Boolean = false) {
    var open by remember { mutableStateOf(false) }
    ExposedDropdownMenuBox(expanded = open, onExpandedChange = { open = it }) {
        OutlinedTextField(
            value = choices.firstOrNull { it.value == value }?.label ?: "",
            onValueChange = {},
            readOnly = true,
            singleLine = true,
            label = { Text(label) },
            supportingText = if (help.isBlank()) null else ({ Text(pretty(help)) }),
            trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded = open) },
            modifier = Modifier.menuAnchor(MenuAnchorType.PrimaryNotEditable).fillMaxWidth(),
        )
        ExposedDropdownMenu(expanded = open, onDismissRequest = { open = false }) {
            if (clearable) DropdownMenuItem(text = { Text("Not set") }, onClick = { onChange(null); open = false })
            choices.forEach { c ->
                DropdownMenuItem(text = { Text(c.label, style = MaterialTheme.typography.bodyLarge) }, onClick = { onChange(c.value); open = false }, modifier = Modifier.heightIn(min = 48.dp))
            }
        }
    }
}

/** A date, kept as a day number so that formulas can count days. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DateField(label: String, day: Double?, onChange: (Double?) -> Unit, help: String = "") {
    var open by rememberSaveable { mutableStateOf(false) }
    val taps = remember { MutableInteractionSource() }
    LaunchedEffect(taps) { taps.interactions.collect { if (it is PressInteraction.Release) open = true } }
    OutlinedTextField(
        value = day?.let(Values::date) ?: "",
        onValueChange = {},
        readOnly = true,
        singleLine = true,
        label = { Text(label) },
        supportingText = if (help.isBlank()) null else ({ Text(help) }),
        trailingIcon = {
            Row {
                if (day != null) IconButton(onClick = { onChange(null) }) { Icon(Icons.Filled.Clear, "Clear $label") }
                IconButton(onClick = { open = true }) { Icon(Icons.Filled.DateRange, "Choose $label") }
            }
        },
        interactionSource = taps,
        modifier = Modifier.fillMaxWidth(),
    )
    if (open) {
        val state = rememberDatePickerState(initialSelectedDateMillis = day?.let { it.toLong() * DAY_MILLIS })
        DatePickerDialog(
            onDismissRequest = { open = false },
            confirmButton = {
                TextButton(onClick = { state.selectedDateMillis?.let { onChange(Math.floorDiv(it, DAY_MILLIS).toDouble()) }; open = false }) { Text("OK") }
            },
            dismissButton = { TextButton(onClick = { open = false }) { Text("Cancel") } },
        ) { DatePicker(state) }
    }
}

private const val DAY_MILLIS = 86_400_000L

@Composable
fun NameDialog(title: String, label: String, initial: String, confirm: String, onConfirm: (String) -> Unit, onDismiss: () -> Unit) {
    var name by rememberSaveable { mutableStateOf(initial) }
    var done by remember { mutableStateOf(false) } // a double tap must not create two
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(title) },
        text = { WordsField(label, name, { name = it }) },
        confirmButton = { TextButton(onClick = { if (!done) { done = true; onConfirm(name.trim()) } }, enabled = name.isNotBlank()) { Text(confirm) } },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } },
    )
}

@Composable
fun ConfirmDialog(title: String, body: String, confirm: String, onConfirm: () -> Unit, onDismiss: () -> Unit) = AlertDialog(
    onDismissRequest = onDismiss,
    title = { Text(title) },
    text = { Text(body) },
    confirmButton = { TextButton(onClick = onConfirm) { Text(confirm, color = MaterialTheme.colorScheme.error) } },
    dismissButton = { TextButton(onClick = onDismiss) { Text("Keep") } },
)

/** Opens the phone's share menu; the person chooses where the text goes. False if nothing can take it. */
fun shareText(context: Context, subject: String, text: String): Boolean {
    val send = Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_SUBJECT, subject).putExtra(Intent.EXTRA_TEXT, text)
    return runCatching { context.startActivity(Intent.createChooser(send, subject)) }.isSuccess
}
