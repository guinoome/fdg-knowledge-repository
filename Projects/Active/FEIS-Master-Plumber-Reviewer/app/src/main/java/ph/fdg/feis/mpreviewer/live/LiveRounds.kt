package ph.fdg.feis.mpreviewer.live

import android.content.Context
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.Update
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import ph.fdg.feis.mpreviewer.data.pack.PackJson

/** One live exam. [round] is the whole exam as JSON text: its tasks, answers and explanations. */
@Entity(tableName = "live_rounds")
data class LiveRoundEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val title: String,
    val startedAt: Long,
    val finishedAt: Long? = null,
    val total: Int,
    val answered: Int = 0,
    val correct: Int = 0,
    val points: Int = 0,
    val bestStreak: Int = 0,
    val round: String,
) {
    val percent: Double get() = if (total == 0) 0.0 else correct * 100.0 / total
}

@Dao
interface LiveDao {
    @Query("SELECT * FROM live_rounds WHERE finishedAt IS NULL ORDER BY startedAt DESC, id DESC") fun open(): Flow<List<LiveRoundEntity>>
    @Query("SELECT * FROM live_rounds WHERE finishedAt IS NOT NULL ORDER BY finishedAt DESC, id DESC") fun finished(): Flow<List<LiveRoundEntity>>
    @Query("SELECT * FROM live_rounds WHERE id = :id") suspend fun round(id: Long): LiveRoundEntity?
    @Insert suspend fun insert(row: LiveRoundEntity): Long
    @Update suspend fun update(row: LiveRoundEntity)
    @Query("DELETE FROM live_rounds WHERE id = :id AND finishedAt IS NULL") suspend fun discard(id: Long)
}

/**
 * Live exams have a database of their own, so adding them changes nothing in the exam history
 * (mpr.db) or the library records (library.db). As there, no destructive migration: a schema
 * change must ship a tested Migration.
 */
@Database(entities = [LiveRoundEntity::class], version = 1, exportSchema = true)
abstract class LiveDatabase : RoomDatabase() {
    abstract fun dao(): LiveDao

    companion object {
        const val NAME = "live.db"
        fun build(context: Context): LiveDatabase = Room.databaseBuilder(context.applicationContext, LiveDatabase::class.java, NAME).build()
    }
}

class LiveRounds(private val dao: LiveDao, private val now: () -> Long) {
    private val writing = Mutex()

    val open: Flow<List<LiveRoundEntity>> = dao.open()
    val finished: Flow<List<LiveRoundEntity>> = dao.finished()

    suspend fun row(id: Long): LiveRoundEntity? = dao.round(id)
    suspend fun round(id: Long): LiveRound? = dao.round(id)?.let(::read)

    suspend fun start(title: String, round: LiveRound): Long =
        dao.insert(LiveRoundEntity(title = title, startedAt = now(), total = round.tasks.size, round = write(round)))

    /** Saves the answer to task [index]. Each task takes one answer: a second one for the same task is left out. */
    suspend fun answer(id: Long, index: Int, answer: LiveAnswer): LiveRound? = writing.withLock {
        val row = dao.round(id) ?: return null
        val round = read(row) ?: return null
        if (round.finished || round.answers.size != index) return round
        val next = round.copy(answers = round.answers + answer)
        dao.update(
            row.copy(
                round = write(next), answered = next.answers.size, correct = next.correct, points = next.points, bestStreak = next.bestStreak,
                finishedAt = if (next.finished) now() else null,
            ),
        )
        next
    }

    /** Removes an exam that was not finished. A finished one always stays in the history. */
    suspend fun discard(id: Long) = dao.discard(id)

    private fun read(row: LiveRoundEntity): LiveRound? = runCatching { PackJson.decodeFromString(LiveRound.serializer(), row.round) }.getOrNull()
    private fun write(round: LiveRound): String = PackJson.encodeToString(LiveRound.serializer(), round)
}
