package ph.fdg.feis.mpreviewer.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import ph.fdg.feis.mpreviewer.R
import ph.fdg.feis.mpreviewer.domain.ExamEngine
import ph.fdg.feis.mpreviewer.domain.Question
import ph.fdg.feis.mpreviewer.live.LiveTopics
import ph.fdg.feis.mpreviewer.ui.live.SeeItLive
import ph.fdg.feis.mpreviewer.ui.theme.LocalStatusColors

/** Readable line length on tablets: content never stretches edge to edge past 720dp. */
val ContentMaxWidth = 720.dp

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AppScaffold(
    title: String,
    onBack: (() -> Unit)?,
    snackbar: SnackbarHostState? = null,
    actions: @Composable () -> Unit = {},
    bottomBar: @Composable () -> Unit = {},
    content: @Composable (PaddingValues) -> Unit,
) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(title, maxLines = 1) },
                navigationIcon = {
                    if (onBack != null) {
                        IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back") }
                    }
                },
                actions = { actions() },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaterialTheme.colorScheme.background),
            )
        },
        bottomBar = bottomBar,
        snackbarHost = { if (snackbar != null) SnackbarHost(snackbar) },
        containerColor = MaterialTheme.colorScheme.background,
        content = content,
    )
}

/** Centers a column and caps its width for comfortable reading on large screens. */
@Composable
fun ReadableColumn(modifier: Modifier = Modifier, content: @Composable ColumnScope.() -> Unit) {
    Box(modifier.fillMaxWidth(), contentAlignment = Alignment.TopCenter) {
        Column(Modifier.widthIn(max = ContentMaxWidth).fillMaxWidth(), content = content)
    }
}

@Composable
fun SectionTitle(text: String, modifier: Modifier = Modifier) {
    Text(
        text,
        style = MaterialTheme.typography.titleSmall,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
        modifier = modifier.padding(top = 8.dp, bottom = 4.dp).semantics { heading() },
    )
}

/** Persistent notice that preview questions are AI-checked, not yet reviewed by a licensed Master Plumber. */
@Composable
fun PreviewBanner(notice: String?, modifier: Modifier = Modifier) {
    if (notice.isNullOrBlank()) return
    val status = LocalStatusColors.current
    Surface(
        color = status.cautionContainer,
        contentColor = status.onCautionContainer,
        shape = RoundedCornerShape(12.dp),
        modifier = modifier.fillMaxWidth(),
    ) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.Top) {
            Icon(Icons.Filled.Info, contentDescription = null, modifier = Modifier.size(20.dp))
            Spacer(Modifier.size(8.dp))
            Text(notice, style = MaterialTheme.typography.bodySmall)
        }
    }
}

enum class OptionMark { NONE, SELECTED, CORRECT, INCORRECT, CORRECT_NOT_CHOSEN }

/** Until the answer is [checked] only the choice is shown; afterwards right and wrong are. */
fun optionMark(optionKey: String, chosenKey: String?, correctKey: String, checked: Boolean): OptionMark = when {
    !checked -> if (optionKey == chosenKey) OptionMark.SELECTED else OptionMark.NONE
    optionKey == correctKey -> if (optionKey == chosenKey) OptionMark.CORRECT else OptionMark.CORRECT_NOT_CHOSEN
    optionKey == chosenKey -> OptionMark.INCORRECT
    else -> OptionMark.NONE
}

/** Shows powers the way they are written by hand: m^2 as m\u00b2, m^3 as m\u00b3. */
fun pretty(text: String): String = text.replace(Regex("\\^([23])(?![0-9])")) { if (it.groupValues[1] == "2") "\u00b2" else "\u00b3" }

/** Filled when bookmarked, an outline when not. */
@Composable
fun BookmarkIcon(bookmarked: Boolean, contentDescription: String?) {
    if (bookmarked) Icon(Icons.Filled.Star, contentDescription) else Icon(painterResource(R.drawable.ic_star_outline), contentDescription)
}

/**
 * One answer choice. The whole row is the touch target (at least 56dp high). Correctness is
 * shown with an icon and a word as well as color, so it never depends on color vision.
 */
@Composable
fun OptionRow(
    label: String,
    text: String,
    mark: OptionMark,
    enabled: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val scheme = MaterialTheme.colorScheme
    val status = LocalStatusColors.current
    val (container, border, content) = when (mark) {
        OptionMark.NONE -> Triple(scheme.surface, scheme.outline, scheme.onSurface)
        OptionMark.SELECTED -> Triple(scheme.primaryContainer, scheme.primary, scheme.onPrimaryContainer)
        OptionMark.CORRECT, OptionMark.CORRECT_NOT_CHOSEN -> Triple(status.correctContainer, status.correct, status.onCorrectContainer)
        OptionMark.INCORRECT -> Triple(status.incorrectContainer, status.incorrect, status.onIncorrectContainer)
    }
    val verdict = when (mark) {
        OptionMark.CORRECT -> "Your answer, correct"
        OptionMark.INCORRECT -> "Your answer, incorrect"
        OptionMark.CORRECT_NOT_CHOSEN -> "Correct answer"
        OptionMark.SELECTED -> "Selected"
        OptionMark.NONE -> null
    }
    Surface(
        color = container,
        contentColor = content,
        shape = RoundedCornerShape(12.dp),
        border = BorderStroke(if (mark == OptionMark.NONE) 1.dp else 2.dp, border),
        modifier = modifier
            .fillMaxWidth()
            .heightIn(min = 56.dp)
            .selectable(
                selected = mark == OptionMark.SELECTED || mark == OptionMark.CORRECT || mark == OptionMark.INCORRECT,
                enabled = enabled,
                role = Role.RadioButton,
                onClick = onClick,
            )
            .semantics { contentDescription = "Option $label. $text" + (verdict?.let { ". $it" } ?: "") },
    ) {
        Row(Modifier.padding(horizontal = 12.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(
                Modifier.size(32.dp).background(border.copy(alpha = if (mark == OptionMark.NONE) 0.12f else 1f), RoundedCornerShape(8.dp)),
                contentAlignment = Alignment.Center,
            ) {
                Text(label, fontWeight = FontWeight.Bold, color = if (mark == OptionMark.NONE) scheme.onSurface else contrastOn(border))
            }
            Spacer(Modifier.size(12.dp))
            Column(Modifier.weight(1f)) {
                Text(pretty(text), style = MaterialTheme.typography.bodyLarge)
                if (verdict != null && mark != OptionMark.SELECTED) {
                    Text(verdict, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.SemiBold)
                }
            }
            when (mark) {
                OptionMark.CORRECT, OptionMark.CORRECT_NOT_CHOSEN -> Icon(Icons.Filled.Check, contentDescription = null, tint = status.correct)
                OptionMark.INCORRECT -> Icon(Icons.Filled.Close, contentDescription = null, tint = status.incorrect)
                else -> Unit
            }
        }
    }
}

private fun contrastOn(c: Color): Color {
    val lum = 0.2126f * c.red + 0.7152f * c.green + 0.0722f * c.blue
    return if (lum > 0.5f) Color(0xFF0F172A) else Color.White
}

/** Options in the order frozen for this attempt, with display letters by position. */
fun orderedOptions(question: Question, optionOrder: String): List<Pair<String, ph.fdg.feis.mpreviewer.domain.AnswerOption>> {
    val keys = optionOrder.map { it.toString() }.ifEmpty { question.options.map { it.key } }
    return keys.mapIndexedNotNull { i, k -> question.option(k)?.let { ExamEngine.displayLabel(i) to it } }
}

/** A row that opens something. [detail] is a short status line under the body. */
@Composable
fun ActionCard(title: String, body: String, onClick: () -> Unit, modifier: Modifier = Modifier, icon: (@Composable () -> Unit)? = null, detail: String = "") {
    Card(
        onClick = onClick,
        modifier = modifier.fillMaxWidth().heightIn(min = 72.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
    ) {
        Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
            if (icon != null) {
                Box(Modifier.size(28.dp), contentAlignment = Alignment.Center) { icon() }
                Spacer(Modifier.size(16.dp))
            }
            Column(Modifier.weight(1f)) {
                Text(title, style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
                Text(body, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                if (detail.isNotBlank()) Text(detail, style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
            }
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
fun ActionCard(icon: ImageVector, title: String, body: String, onClick: () -> Unit) =
    ActionCard(title, body, onClick, icon = { Icon(icon, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(28.dp)) })

@Composable
fun InfoCard(modifier: Modifier = Modifier, content: @Composable ColumnScope.() -> Unit) {
    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
        shape = RoundedCornerShape(16.dp),
    ) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp), content = content)
    }
}

@Composable
private fun BulletList(items: List<String>) {
    items.forEach { Text("\u2022 ${pretty(it)}", style = MaterialTheme.typography.bodyMedium) }
}

/**
 * Everything the learner needs after answering: verdict, explanation, given data, formula,
 * worked steps, why each distractor is wrong, and the source with its exact locator.
 */
@Composable
fun ExplanationPanel(
    question: Question,
    selectedKey: String?,
    optionOrder: String,
    modifier: Modifier = Modifier,
    correctKey: String = question.correctKey,
    currentVersion: Int? = null,
) {
    val status = LocalStatusColors.current
    val labels = remember(question.id, optionOrder) { orderedOptions(question, optionOrder).associate { it.second.key to it.first } }
    val correct = selectedKey != null && selectedKey == correctKey
    Column(modifier, verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Surface(
            color = if (correct) status.correctContainer else status.incorrectContainer,
            contentColor = if (correct) status.onCorrectContainer else status.onIncorrectContainer,
            shape = RoundedCornerShape(12.dp),
            modifier = Modifier.fillMaxWidth(),
        ) {
            Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                Icon(if (correct) Icons.Filled.Check else Icons.Filled.Close, contentDescription = null)
                Spacer(Modifier.size(8.dp))
                val answer = question.option(correctKey)
                Text(
                    (if (selectedKey == null) "Not answered. " else if (correct) "Correct. " else "Incorrect. ") +
                        "Answer: ${labels[correctKey] ?: correctKey}. ${pretty(answer?.text ?: "")}",
                    style = MaterialTheme.typography.bodyLarge,
                    fontWeight = FontWeight.SemiBold,
                )
            }
        }
        if (currentVersion != null && currentVersion > question.contentVersion) {
            PreviewBanner(
                "This question has been revised since (you answered version ${question.contentVersion}; the bank now has version $currentVersion). " +
                    "This review shows the question, answer and explanation as they were when you answered.",
            )
        }
        InfoCard {
            SectionTitle("Explanation")
            Text(pretty(question.explanation), style = MaterialTheme.typography.bodyLarge)
        }
        if (question.givenData.isNotEmpty() || question.formula != null || question.solutionSteps.isNotEmpty()) {
            InfoCard {
                if (question.givenData.isNotEmpty()) {
                    SectionTitle("Given")
                    BulletList(question.givenData)
                }
                if (question.assumptions.isNotEmpty()) {
                    SectionTitle("Assumptions")
                    BulletList(question.assumptions)
                }
                if (question.formula != null) {
                    SectionTitle("Formula")
                    Text(pretty(question.formula), style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Medium)
                }
                if (question.solutionSteps.isNotEmpty()) {
                    SectionTitle("Solution")
                    question.solutionSteps.forEachIndexed { i, s -> Text("${i + 1}. ${pretty(s)}", style = MaterialTheme.typography.bodyMedium) }
                }
            }
        }
        LiveTopics.forQuestion(question)?.let { SeeItLive(it) }
        if (question.distractorNotes.isNotEmpty()) {
            InfoCard {
                SectionTitle("Why the other choices are wrong")
                question.options.filter { it.key != correctKey }.forEach { o ->
                    val note = question.distractorNotes[o.key] ?: return@forEach
                    Text("${labels[o.key] ?: o.key}. ${pretty(o.text)}", style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
                    Text(pretty(note), style = MaterialTheme.typography.bodyMedium)
                }
            }
        }
        SourceCard(question)
    }
}

@Composable
fun SourceCard(question: Question, modifier: Modifier = Modifier) {
    val uri = LocalUriHandler.current
    InfoCard(modifier) {
        SectionTitle("Source")
        Text(question.sourceTitle, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
        Text("${question.sourceLocator} \u00b7 ${question.sourceEdition}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        if (!question.sourceQuote.isNullOrBlank()) {
            Surface(color = MaterialTheme.colorScheme.surfaceVariant, shape = RoundedCornerShape(8.dp), modifier = Modifier.fillMaxWidth()) {
                Text("\u201c${question.sourceQuote}\u201d", style = MaterialTheme.typography.bodyMedium, fontStyle = FontStyle.Italic, modifier = Modifier.padding(10.dp))
            }
        }
        question.secondaryRefs.forEach { r ->
            Text("See also: ${r.sourceTitle.ifBlank { r.sourceId }}, ${r.locator}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        HorizontalDivider(Modifier.padding(vertical = 4.dp), color = MaterialTheme.colorScheme.outlineVariant)
        Text(
            "${question.provenanceLabel} \u00b7 ${reviewLabel(question)} \u00b7 checked ${question.lastVerifiedAt ?: "not yet"} \u00b7 ${question.id} v${question.contentVersion}",
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        val url = question.sourceUrl
        if (url != null && url.startsWith("https://")) {
            TextButton(onClick = { runCatching { uri.openUri(url) } }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Open the source") }
        }
    }
}

fun reviewLabel(q: Question): String = when (q.reviewStatus) {
    "approved" -> "Approved by ${q.reviewerName ?: "reviewer"}"
    "code_checked" -> "Code-checked by ${q.reviewerName ?: "reviewer"}"
    "technically_reviewed" -> "Technically reviewed by ${q.reviewerName ?: "reviewer"}"
    "ai_checked" -> "AI-checked against the source; awaiting licensed review"
    else -> q.reviewStatus
}

@Composable
fun EmptyState(title: String, body: String, modifier: Modifier = Modifier, action: @Composable () -> Unit = {}) {
    Column(modifier.fillMaxWidth().padding(24.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(title, style = MaterialTheme.typography.titleMedium)
        Text(body, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        action()
    }
}

fun formatDuration(millis: Long): String {
    val total = (millis / 1000L).coerceAtLeast(0)
    val h = total / 3600
    val m = (total % 3600) / 60
    val s = total % 60
    return if (h > 0) "%d:%02d:%02d".format(h, m, s) else "%02d:%02d".format(m, s)
}

fun formatPercent(p: Double): String = if (p % 1.0 == 0.0) "${p.toInt()}%" else "%.1f%%".format(p)
