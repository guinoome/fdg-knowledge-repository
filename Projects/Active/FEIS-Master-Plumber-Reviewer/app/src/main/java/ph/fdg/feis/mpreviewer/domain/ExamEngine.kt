package ph.fdg.feis.mpreviewer.domain

import kotlin.math.floor
import kotlin.math.max
import kotlin.random.Random

/** A clock reading: wall time, monotonic time since boot, and which boot it belongs to. */
data class ClockReading(val wallMillis: Long, val elapsedRealtimeMillis: Long, val bootCount: Int)

interface TimeSource {
    fun now(): ClockReading
}

/** One planned question slot, before it is stored. */
data class PlannedItem(
    val position: Int,
    val questionId: String,
    val topicId: String,
    val optionOrder: String,
    val correctKey: String,
    val contentVersion: Int,
)

data class ItemOutcome(val topicId: String, val selectedKey: String?, val correctKey: String) {
    val correct: Boolean get() = selectedKey != null && selectedKey == correctKey
}

/** Pure logic for building, timing and scoring attempts. No Android, no I/O. */
object ExamEngine {

    /**
     * Fixed question and option order for an attempt. The same seed always yields the same
     * order, and the order is stored with the attempt, so resuming never reshuffles.
     */
    fun plan(questions: List<Question>, shuffleQuestions: Boolean, shuffleOptions: Boolean, seed: Long): List<PlannedItem> {
        val rng = Random(seed)
        val ordered = if (shuffleQuestions) questions.shuffled(rng) else questions
        return ordered.mapIndexed { index, q ->
            val keys = q.options.map { it.key }
            val order = if (shuffleOptions) keys.shuffled(rng) else keys
            PlannedItem(index, q.id, q.topicId, order.joinToString(""), q.correctKey, q.contentVersion)
        }
    }

    /**
     * Splits [total] questions across topics in proportion to [weights] (largest remainder),
     * never asking a topic for more than it has, and handing any shortfall to topics that
     * still have questions left.
     */
    fun allocate(available: Map<String, Int>, weights: Map<String, Double>, total: Int): Map<String, Int> {
        val pool = available.filterValues { it > 0 }
        val target = minOf(total, pool.values.sum())
        if (target <= 0) return emptyMap()
        val totalWeight = pool.keys.sumOf { maxOf(0.0, weights[it] ?: 0.0) }
        val exact = pool.keys.associateWith { k ->
            val share = if (totalWeight > 0) maxOf(0.0, weights[k] ?: 0.0) / totalWeight else 1.0 / pool.size
            target * share
        }
        val result = exact.mapValues { (k, v) -> minOf(floor(v).toInt(), pool.getValue(k)) }.toMutableMap()
        var remaining = target - result.values.sum()
        val byRemainder = exact.keys.sortedWith(compareByDescending<String> { exact.getValue(it) - floor(exact.getValue(it)) }.thenBy { it })
        while (remaining > 0) {
            var progressed = false
            for (k in byRemainder) {
                if (remaining == 0) break
                if (result.getValue(k) < pool.getValue(k)) {
                    result[k] = result.getValue(k) + 1
                    remaining--
                    progressed = true
                }
            }
            if (!progressed) break
        }
        return result.filterValues { it > 0 }
    }

    /** Draws a random exam weighted by topic. Deterministic for a given seed. */
    fun pickRandom(pool: List<Question>, weights: Map<String, Double>, total: Int, seed: Long): List<Question> {
        val rng = Random(seed)
        val byTopic = pool.groupBy { it.topicId }
        val counts = allocate(byTopic.mapValues { it.value.size }, weights, total)
        return counts.keys.sorted().flatMap { topic -> byTopic.getValue(topic).shuffled(rng).take(counts.getValue(topic)) }
    }

    fun score(items: List<ItemOutcome>): Score {
        val byTopic = items.groupBy { it.topicId }.map { (topic, list) ->
            TopicScore(topic, list.count { it.correct }, list.size)
        }.sortedBy { it.topicId }
        return Score(items.count { it.correct }, items.size, byTopic)
    }

    /**
     * Time used since the attempt started. Within the same boot, the monotonic clock is used,
     * so changing the phone's date or time neither adds nor removes exam time. After a reboot
     * the monotonic anchor is gone and the wall clock is the only reference left; [floorMillis]
     * (the most time ever recorded as used) stops a clock set backwards from handing time back.
     */
    fun elapsedMillis(startWall: Long, startElapsed: Long, startBoot: Int, now: ClockReading, floorMillis: Long = 0L): Long {
        val elapsed = if (startBoot >= 0 && now.bootCount == startBoot && now.elapsedRealtimeMillis >= startElapsed) {
            now.elapsedRealtimeMillis - startElapsed
        } else {
            now.wallMillis - startWall
        }
        return max(max(0L, elapsed), floorMillis)
    }

    fun remainingMillis(limitSeconds: Int?, startWall: Long, startElapsed: Long, startBoot: Int, now: ClockReading, floorMillis: Long = 0L): Long? {
        if (limitSeconds == null) return null
        return max(0L, limitSeconds * 1000L - elapsedMillis(startWall, startElapsed, startBoot, now, floorMillis))
    }

    /** Shown labels follow display position, so a shuffled option list still reads A, B, C, D. */
    fun displayLabel(position: Int): String = ('A' + position).toString()
}
