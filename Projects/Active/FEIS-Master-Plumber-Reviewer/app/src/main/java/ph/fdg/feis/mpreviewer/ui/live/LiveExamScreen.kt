package ph.fdg.feis.mpreviewer.ui.live

import android.os.SystemClock
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableDoubleStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.repeatOnLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.live.House
import ph.fdg.feis.mpreviewer.live.LiveAnswer
import ph.fdg.feis.mpreviewer.live.LiveExam
import ph.fdg.feis.mpreviewer.live.LiveRound
import ph.fdg.feis.mpreviewer.live.LiveRoundEntity
import ph.fdg.feis.mpreviewer.live.LiveRounds
import ph.fdg.feis.mpreviewer.live.LiveTask
import ph.fdg.feis.mpreviewer.live.num
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.EmptyState
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.formatPercent
import ph.fdg.feis.mpreviewer.ui.components.pretty
import ph.fdg.feis.mpreviewer.ui.components.rememberStarter
import ph.fdg.feis.mpreviewer.ui.theme.LocalStatusColors
import ph.fdg.feis.mpreviewer.ui.theme.TimerTextStyle

/** One live exam: the task on screen, what is set on its drawing, and its clock. */
class LiveExamViewModel(private val rounds: LiveRounds, private val id: Long) : ViewModel() {
    var round by mutableStateOf<LiveRound?>(null)
        private set
    var missing by mutableStateOf(false)
        private set
    var index by mutableIntStateOf(0)
        private set
    var value by mutableDoubleStateOf(0.0)
        private set
    var taps by mutableStateOf<List<String>>(emptyList())
        private set
    var touched by mutableStateOf(false)
        private set
    private var spent by mutableLongStateOf(0L)
    private var saving = false

    init {
        viewModelScope.launch {
            val r = rounds.round(id)
            round = r
            missing = r == null
            if (r != null) show(r.answers.size.coerceAtMost(r.tasks.size - 1))
        }
    }

    val task: LiveTask? get() = round?.tasks?.getOrNull(index)
    val answer: LiveAnswer? get() = round?.answers?.getOrNull(index)
    val secondsLeft: Int get() = round?.let { r -> r.secondsEach - (spent / 1000).toInt() }?.coerceAtLeast(0) ?: 0
    val ready: Boolean get() = task?.let { t -> if (t.knob != null) touched else taps.size == t.answer.size } ?: false

    private fun show(at: Int) {
        index = at
        value = task?.knob?.start ?: 0.0
        taps = emptyList()
        touched = false
        spent = 0
    }

    fun set(v: Double) {
        val knob = task?.knob ?: return
        if (answer != null || saving || !v.isFinite()) return
        value = knob.snap(v)
        touched = true
    }

    /** Taps are taken in order. Tapping a letter again takes it back; a task with one answer swaps it. */
    fun tap(point: String) {
        val t = task ?: return
        if (answer != null || saving) return
        taps = when {
            point in taps -> taps - point
            t.answer.size == 1 -> listOf(point)
            taps.size < t.answer.size -> taps + point
            else -> taps
        }
    }

    /** Counts time only while the screen is in front and the task is open. */
    fun spend(millis: Long) {
        val r = round ?: return
        if (r.secondsEach == 0 || answer != null || saving) return
        spent += millis
        if (spent >= r.secondsEach * 1000L) check(timedOut = true)
    }

    fun check(timedOut: Boolean = false) = submit(timedOut, if (touched) value else null)

    /** Counts as a wrong answer and shows the solution. */
    fun giveUp() { taps = emptyList(); submit(false, null) }

    private fun submit(timedOut: Boolean, set: Double?) {
        val r = round ?: return
        val t = task ?: return
        if (saving || answer != null) return
        saving = true
        val right = if (t.knob != null) set != null && t.isRight(set) else t.isRight(taps)
        val used = (spent / 1000).toInt()
        val at = index
        viewModelScope.launch {
            round = rounds.answer(id, at, LiveAnswer(set, taps, right, timedOut, used, LiveExam.points(right, r.secondsEach, used))) ?: r
            saving = false
        }
    }

    /** False when that was the last task. */
    fun next(): Boolean {
        val r = round ?: return false
        if (answer == null) return true
        if (index + 1 >= r.tasks.size) return false
        show(index + 1)
        return true
    }
}

@Composable
fun LiveExamScreen(id: Long, onBack: () -> Unit, onFinished: () -> Unit) {
    val vm = appViewModel(key = "live-$id") { LiveExamViewModel(it.liveRounds, id) }
    val round = vm.round
    val task = vm.task
    val answer = vm.answer
    val motion = rememberMotion()
    val haptic = LocalHapticFeedback.current
    val owner = LocalLifecycleOwner.current
    LaunchedEffect(vm.index, answer == null, round?.secondsEach) {
        if (answer == null && (round?.secondsEach ?: 0) > 0) owner.lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            var last = SystemClock.elapsedRealtime()
            while (true) {
                delay(250)
                val now = SystemClock.elapsedRealtime()
                vm.spend(now - last)
                last = now
            }
        }
    }
    // A short tick of the phone when an answer has just been marked here.
    var felt by rememberSaveable { mutableIntStateOf(-1) }
    LaunchedEffect(vm.index, answer) {
        if (answer != null && felt != vm.index) {
            felt = vm.index
            haptic.performHapticFeedback(if (answer.correct) HapticFeedbackType.TextHandleMove else HapticFeedbackType.LongPress)
        }
    }
    AppScaffold(
        title = if (round == null) "Live exam" else "Task ${vm.index + 1} of ${round.tasks.size}",
        onBack = onBack,
        actions = {
            if (round != null && round.secondsEach > 0 && answer == null) {
                val left = vm.secondsLeft
                val low = left <= 10
                Text(
                    "%d:%02d".format(left / 60, left % 60), style = TimerTextStyle, color = if (low) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurface,
                    modifier = Modifier.padding(end = 16.dp).semantics { contentDescription = "Time left: $left seconds" },
                )
            }
        },
        bottomBar = {
            if (round != null && task != null) Surface(color = MaterialTheme.colorScheme.background) {
                ReadableColumn(Modifier.navigationBarsPadding().padding(horizontal = 16.dp, vertical = 8.dp)) {
                    if (answer == null) Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        TextButton(onClick = vm::giveUp, modifier = Modifier.heightIn(min = 52.dp)) { Text("I don't know") }
                        Button(onClick = { vm.check() }, enabled = vm.ready, modifier = Modifier.weight(1f).heightIn(min = 52.dp)) { Text("Check answer") }
                    } else Button(onClick = { if (!vm.next()) onFinished() }, modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp)) {
                        Text(if (vm.index + 1 < round.tasks.size) "Next task" else "See your score")
                    }
                }
            }
        },
    ) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            when {
                vm.missing -> EmptyState("Not found", "This exam could not be opened.")
                round == null || task == null -> CircularProgressIndicator(Modifier.padding(32.dp).align(Alignment.CenterHorizontally))
                else -> key(vm.index) {
                    val scroll = rememberScrollState()
                    LaunchedEffect(answer != null) { if (answer != null) scroll.animateScrollTo(0) }
                    Column(Modifier.verticalScroll(scroll).padding(horizontal = 16.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        LinearProgressIndicator(progress = { round.answers.size / round.tasks.size.toFloat() }, modifier = Modifier.fillMaxWidth())
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Tally("points", "${round.points}", Modifier.weight(1f))
                            Tally("right", "${round.correct} of ${round.answers.size}", Modifier.weight(1f))
                            Tally(
                                "in a row", "${round.streak}", Modifier.weight(1f),
                                if (round.streak >= 3) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant,
                                if (round.streak >= 3) MaterialTheme.colorScheme.onPrimaryContainer else MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                        Text(pretty(task.prompt), style = MaterialTheme.typography.titleLarge)
                        if (task.given.isNotEmpty()) InfoCard { task.given.forEach { Text("\u2022 ${pretty(it)}", style = MaterialTheme.typography.bodyLarge) } }
                        if (answer != null) Verdict(task, answer)
                        TaskDrawing(task, vm.value, vm.taps, answer, motion, vm::set, vm::tap)
                        if (task.knob != null && answer == null) InfoCard {
                            KnobControl(task.knob, vm.value) { vm.set(it) }
                            if (task.tolerance > 0) Text("Counts as right within ${pretty(tolerance(task))}.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        if (answer != null) Solution(task)
                        Spacer(Modifier.size(12.dp))
                    }
                }
            }
        }
    }
}

private fun tolerance(t: LiveTask): String = "${num(t.tolerance.let { if (it >= 10) Math.round(it).toDouble() else Math.round(it * 100) / 100.0 })} ${t.knob?.unit.orEmpty()} either way".replace("  ", " ")

/** What the person answered, in words. */
fun answerText(t: LiveTask, a: LiveAnswer): String = when {
    t.knob != null -> a.value?.let(t.knob::show) ?: "no answer"
    a.taps.isEmpty() -> "no answer"
    else -> a.taps.joinToString(", then ") { House.letter(t.points, it) }
}

@Composable
private fun Verdict(task: LiveTask, a: LiveAnswer) {
    val status = LocalStatusColors.current
    Surface(
        color = if (a.correct) status.correctContainer else status.incorrectContainer, contentColor = if (a.correct) status.onCorrectContainer else status.onIncorrectContainer,
        shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth().semantics { liveRegion = LiveRegionMode.Polite },
    ) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            Icon(if (a.correct) Icons.Filled.Check else Icons.Filled.Close, contentDescription = null)
            Spacer(Modifier.size(8.dp))
            Column {
                Text((if (a.timedOut) "Time is up. " else "") + if (a.correct) "Right! +${a.points} points" else "Wrong.", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                Text(pretty("Answer: ${task.right}"), style = MaterialTheme.typography.bodyLarge)
                if (!a.correct || task.knob != null) Text(pretty("You: ${answerText(task, a)}"), style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}

/** The task's drawing: open for an answer, or marked with the right one. */
@Composable
private fun TaskDrawing(task: LiveTask, value: Double, taps: List<String>, answer: LiveAnswer?, motion: Motion, onSet: (Double) -> Unit, onTap: (String) -> Unit) {
    val ink = rememberInk(reveal = answer != null)
    val knob = task.knob
    val drawing = waterDrawings[task.drawing]
    when {
        knob != null && drawing != null -> DrawingCard(motion, note = if (answer == null) "Drag the round handle." else "The check mark shows the right answer.") {
            LiveCanvas(
                drawing, task.values + (knob.id to (answer?.value ?: value)), ink, motion.clock,
                "Drawing for this task. ${knob.label}: ${knob.show(answer?.value ?: value)}",
                target = if (answer == null) null else task.values + (knob.id to task.target),
                onDrag = if (answer == null) ({ _, v -> onSet(v) }) else null,
            )
        }
        task.points.isNotEmpty() -> DrawingCard(motion, note = if (answer != null) "The right answer is marked." else if (task.answer.size == 1) "Tap one letter." else "Tapped: " + (taps.joinToString(", ") { House.letter(task.points, it) }.ifEmpty { "none yet" })) {
            val chosen = answer?.taps ?: taps
            HouseMap(
                task.points, task.fault, ink, motion.clock, "Cut-away drawing of a house",
                mark = { p ->
                    when {
                        answer == null -> if (p in chosen) PointMark.CHOSEN else PointMark.NONE
                        p in task.answer -> PointMark.RIGHT
                        p in chosen -> PointMark.WRONG
                        else -> PointMark.NONE
                    }
                },
                // In an ordering task the numbers show the order: the person's own, then the right one.
                badge = { p ->
                    val order = if (answer == null) chosen else task.answer
                    if (task.answer.size > 1 && p in order) "${order.indexOf(p) + 1}" else House.letter(task.points, p)
                },
                say = { p ->
                    val part = House.part(p)
                    "Letter ${House.letter(task.points, p)}, ${part.place}" + (if (p in chosen) ", chosen" else "") + if (answer != null && p in task.answer) ", right answer" else ""
                },
                enabled = answer == null, onTap = onTap,
            )
        }
    }
}

@Composable
private fun Solution(task: LiveTask) {
    InfoCard {
        SectionTitle("Why")
        Text(pretty(task.explanation), style = MaterialTheme.typography.bodyLarge)
    }
    if (task.formula.isNotBlank()) InfoCard {
        SectionTitle("Solution")
        Text(pretty(task.formula), style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Medium)
        task.steps.forEachIndexed { i, s -> Text("${i + 1}. ${pretty(s)}", style = MaterialTheme.typography.bodyMedium) }
    }
    Text("Source: ${task.source}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

class LiveResultsViewModel(private val c: AppContainer, private val id: Long) : ViewModel() {
    var row by mutableStateOf<LiveRoundEntity?>(null)
        private set
    var round by mutableStateOf<LiveRound?>(null)
        private set
    var loaded by mutableStateOf(false)
        private set
    val finished = c.liveRounds.finished.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    init {
        viewModelScope.launch {
            row = c.liveRounds.row(id)
            round = c.liveRounds.round(id)
            loaded = true
        }
    }

    /** A new exam with the kinds of task that went wrong, with new numbers. */
    suspend fun again(): Long? {
        val r = round ?: return null
        val next = LiveExam.of(System.nanoTime(), r.missed, r.missed.size, r.secondsEach)
        return if (next.tasks.isEmpty()) null else c.liveRounds.start("Missed tasks again", next)
    }
}

@Composable
fun LiveResultsScreen(id: Long, onBack: () -> Unit, onNew: () -> Unit, onStarted: (Long) -> Unit) {
    val vm = appViewModel(key = "live-results-$id") { LiveResultsViewModel(it, id) }
    val finished by vm.finished.collectAsStateWithLifecycle()
    val row = vm.row
    val round = vm.round
    val starter = rememberStarter()
    AppScaffold(title = "Live exam result", onBack = onBack) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            if (row == null || round == null) {
                if (vm.loaded) EmptyState("Not found", "This exam could not be opened.") else CircularProgressIndicator(Modifier.padding(32.dp).align(Alignment.CenterHorizontally))
                return@ReadableColumn
            }
            Column(Modifier.verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text(row.title, style = MaterialTheme.typography.titleMedium)
                ScoreTank(row.percent)
                Text("${row.correct} of ${row.total} right", style = MaterialTheme.typography.headlineSmall)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Tally("points", "${row.points}", Modifier.weight(1f))
                    Tally("best run", "${row.bestStreak} in a row", Modifier.weight(1f))
                }
                val before = finished.filter { it.id != row.id && it.title == row.title && it.total == row.total && (it.finishedAt ?: 0) <= (row.finishedAt ?: 0) }
                before.maxOfOrNull { it.points }?.let { best ->
                    Text(if (row.points > best) "A new personal best. Your best before was $best points." else "Your best so far: $best points.", style = MaterialTheme.typography.bodyLarge)
                }
                if (round.missed.isNotEmpty()) Button(
                    onClick = { starter { vm.again()?.let { onStarted(it); true } ?: false } }, modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp),
                ) { Text("Try the missed kinds again, new numbers") }
                OutlinedButton(onClick = onNew, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) { Text("New live exam") }
                SectionTitle("Your answers")
                round.tasks.zip(round.answers).forEachIndexed { i, (task, answer) -> AnswerCard(i, task, answer) }
                Text("Practice tasks made for this app, not reviewed by a licensed Master Plumber yet.", Modifier.padding(vertical = 12.dp), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

@Composable
private fun AnswerCard(index: Int, task: LiveTask, answer: LiveAnswer) = InfoCard {
    var open by rememberSaveable { mutableStateOf(false) }
    val status = LocalStatusColors.current
    Row(verticalAlignment = Alignment.CenterVertically) {
        Icon(if (answer.correct) Icons.Filled.Check else Icons.Filled.Close, contentDescription = null, tint = if (answer.correct) status.correct else status.incorrect)
        Spacer(Modifier.size(8.dp))
        Text("${index + 1}. " + if (answer.correct) "Right" else "Wrong", style = MaterialTheme.typography.titleMedium)
    }
    Text(pretty(task.prompt), style = MaterialTheme.typography.bodyLarge)
    Text(pretty("Answer: ${task.right}"), style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
    Text(pretty("You: ${answerText(task, answer)}" + if (answer.timedOut) " (time was up)" else ""), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
    TextButton(onClick = { open = !open }, modifier = Modifier.heightIn(min = 48.dp).semantics { contentDescription = (if (open) "Hide" else "Show") + " the solution of task ${index + 1}" }) { Text(if (open) "Hide the solution" else "Show the solution") }
    if (open) {
        if (task.given.isNotEmpty()) task.given.forEach { Text("\u2022 ${pretty(it)}", style = MaterialTheme.typography.bodyMedium) }
        TaskDrawing(task, task.knob?.start ?: 0.0, emptyList(), answer, rememberMotion(), {}, {})
        Solution(task)
    }
}

/** The score as a tank that fills up. */
@Composable
private fun ScoreTank(percent: Double) {
    val context = LocalContext.current
    val ink = rememberInk()
    val motion = rememberMotion()
    val level = remember { Animatable(if (animationsOff(context)) percent.toFloat() / 100 else 0f) }
    LaunchedEffect(percent) { level.animateTo(percent.toFloat() / 100, tween(1200, easing = FastOutSlowInEasing)) }
    Box(Modifier.fillMaxWidth().heightIn(min = 150.dp), contentAlignment = Alignment.Center) {
        Canvas(Modifier.matchParentSize()) {
            val (l, r) = size.width * 0.12f to size.width * 0.88f
            val (top, floor) = 10.dp.toPx() to size.height - 6.dp.toPx()
            drawRoundRect(ink.surface, Offset(l, top), Size(r - l, floor - top), CornerRadius(12.dp.toPx()))
            water(l + 3, r - 3, floor - (floor - top - 8.dp.toPx()) * level.value - 2.dp.toPx(), floor - 2.dp.toPx(), ink, motion.clock.floatValue)
            drawRoundRect(ink.pipe, Offset(l, top), Size(r - l, floor - top), CornerRadius(12.dp.toPx()), style = Stroke(4.dp.toPx()))
        }
        Surface(color = MaterialTheme.colorScheme.surface.copy(alpha = 0.85f), shape = RoundedCornerShape(12.dp)) {
            Text(formatPercent(percent), Modifier.padding(horizontal = 16.dp, vertical = 4.dp), fontSize = 40.sp, fontWeight = FontWeight.Bold)
        }
    }
}
