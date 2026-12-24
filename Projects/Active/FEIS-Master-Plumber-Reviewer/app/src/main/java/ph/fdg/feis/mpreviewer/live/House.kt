package ph.fdg.feis.mpreviewer.live

/**
 * The cut-away house used to learn the parts, to find faults and to follow the waste water.
 * Positions are on a square of 100 by 100: [ax], [ay] is the part itself and [mx], [my] the letter
 * beside it. [place] says where the letter is without giving the part away.
 */
class HousePart(
    val id: String,
    val name: String,
    val ax: Float,
    val ay: Float,
    val mx: Float,
    val my: Float,
    val place: String,
    val job: String,
    val source: String,
)

object House {
    val parts: List<HousePart> = listOf(
        HousePart(
            "ventTop", "Vent terminal", 52f, 14f, 63f, 8f, "top of the pipe near the roof",
            "The open end of the vent. It must reach the outer air, so that fresh air can come in and foul air stays out of the building.",
            "${Sources.LAW}, Section 5(l)",
        ),
        HousePart(
            "ventPipe", "Vent pipe", 43f, 27f, 38f, 16f, "dashed pipe upstairs, left of the tall pipe",
            "Carries only air. It keeps the pressure in the sink's drain near that of the room, so the trap keeps its water seal.",
            "${Sources.IRR}, Rule I, Section 3(s)",
        ),
        HousePart(
            "wc", "Water closet", 44f, 38f, 42f, 33f, "bathroom fixture upstairs, on the floor",
            "The toilet. Its trap is built into the bowl: the water you see is the seal.",
            "${Sources.LAW}, Section 5(j)",
        ),
        HousePart(
            "lavTrap", "Trap of the lavatory", 64f, 36f, 79f, 38f, "under the basin upstairs",
            "Each fixture joined to the drainage system needs its own water-seal trap, this basin included.",
            "${Sources.LAW}, Section 5(j)",
        ),
        HousePart(
            "beam", "Beam of the upper floor", 34f, 45.5f, 42f, 56f, "beam below the upper floor",
            "Part of the structure. Pipes must be fitted without weakening it: go around or ask the structural engineer first.",
            "${Sources.LAW}, Section 5(u)",
        ),
        HousePart(
            "stack", "Soil stack", 52f, 60f, 61f, 56f, "tall pipe between the two floors",
            "The upright pipe that takes the waste of the upper floor down to the building drain. Above the highest fixture it goes on as a vent.",
            Sources.TRADE,
        ),
        HousePart(
            "sinkTrap", "Trap of the kitchen sink", 28f, 61f, 26f, 69f, "under the kitchen sink",
            "The bend stays full of water. This water seal lets waste pass and keeps sewer air out of the room.",
            "${Sources.LAW}, Section 5(j)",
        ),
        HousePart(
            "entry", "Water service pipe", 16f, 72f, 11f, 61f, "where the water pipe enters the house",
            "Brings clean water from the street main through the meter. It must never be joined to an unsafe supply.",
            "${Sources.LAW}, Section 5(a)",
        ),
        HousePart(
            "drain", "Building drain", 45f, 72.4f, 45f, 82f, "level pipe below the ground floor",
            "The lowest horizontal pipe inside the building. It gathers the waste of every fixture and hands it to the building sewer.",
            "${Sources.IRR}, Rule I, Section 3(c), which starts the building sewer at its end",
        ),
        HousePart(
            "cleanout", "Cleanout", 66f, 65f, 78f, 60f, "capped pipe at the right wall, ground floor",
            "A capped opening. Take off the cap and the drain can be cleaned without breaking the floor.",
            "${Sources.LAW}, Section 5(h)",
        ),
        HousePart(
            "sewer", "Building sewer", 81f, 75.5f, 78f, 86f, "buried pipe outside the house",
            "Starts at the end of the building drain and carries its discharge to the public sewer or another point of disposal.",
            "${Sources.IRR}, Rule I, Section 3(c)",
        ),
        HousePart(
            "outlet", "Public sewer", 95f, 79f, 92f, 67f, "far right, where the buried pipe ends",
            "The point of disposal. Where a street has a public sewer, a building with plumbing fixtures connects to it.",
            "${Sources.LAW}, Section 5(e)",
        ),
    )

    fun part(id: String): HousePart = parts.first { it.id == id }

    /** The letters offered in each kind of task. They are always the same, so they give nothing away. */
    val namePoints = listOf("ventTop", "ventPipe", "stack", "sinkTrap", "drain", "cleanout", "sewer", "outlet")
    val faultPoints = listOf("ventTop", "lavTrap", "beam", "sinkTrap", "entry", "cleanout", "outlet")
    val pathPoints = listOf("ventPipe", "wc", "stack", "sinkTrap", "drain", "cleanout", "sewer", "outlet")

    fun letter(points: List<String>, id: String): String = ('A' + points.indexOf(id)).toString()
}
