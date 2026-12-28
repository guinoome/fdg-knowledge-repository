package ph.fdg.feis.mpreviewer.domain

/**
 * The simulation of the whole licensure exam: four timed subjects. The content pack lists them as
 * question sets whose ids start with [PREFIX], in the order and with the hours of the PRC
 * programme, so a new programme needs a content update and no new app.
 */
object BoardExam {
    private const val PREFIX = "SET-BOARD-"

    /** The programme gives no number of questions; this limit is the app's own. */
    const val MAX_QUESTIONS = 100
    private const val QUICK_SECONDS = 120

    fun isSession(setId: String): Boolean = setId.startsWith(PREFIX)

    /** The clock for one subject: the hours of the real exam, or two minutes for each question. */
    fun seconds(boardMinutes: Int?, questions: Int, boardHours: Boolean): Int =
        if (boardHours && boardMinutes != null) boardMinutes * 60 else questions * QUICK_SECONDS

    /** The average of (weight, score) pairs, or null while a subject has no score yet. */
    fun average(subjects: List<Pair<Double, Double?>>): Double? {
        val total = subjects.sumOf { it.first }
        if (total <= 0 || subjects.any { it.second == null }) return null
        return subjects.sumOf { it.first * it.second!! } / total
    }
}
