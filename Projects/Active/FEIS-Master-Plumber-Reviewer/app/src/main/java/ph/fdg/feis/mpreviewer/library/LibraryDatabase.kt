package ph.fdg.feis.mpreviewer.library

import android.content.Context
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.ForeignKey
import androidx.room.Index
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.Update
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import kotlinx.serialization.Serializable
import kotlinx.serialization.builtins.MapSerializer
import kotlinx.serialization.builtins.serializer
import ph.fdg.feis.mpreviewer.data.pack.PackJson

/** A project, price book or other set of lines the user keeps in one tracker. Values are JSON text. */
@Entity(tableName = "books", indices = [Index("registerId")])
data class BookEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val registerId: String,
    val name: String,
    val settings: String = "{}",
    val createdAt: Long,
    val updatedAt: Long,
)

@Entity(
    tableName = "entries",
    foreignKeys = [ForeignKey(entity = BookEntity::class, parentColumns = ["id"], childColumns = ["bookId"], onDelete = ForeignKey.CASCADE)],
    indices = [Index("bookId")],
)
data class EntryEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val bookId: Long,
    val fields: String,
    val createdAt: Long,
    val updatedAt: Long,
)

/** The last values typed into a calculator. */
@Entity(tableName = "tool_inputs")
data class ToolInputsEntity(@PrimaryKey val toolId: String, val inputs: String)

/** One use of a checklist. It keeps its own copy of the questions, so later edits never change an old record. */
@Entity(tableName = "check_runs", indices = [Index("checklistId")])
data class CheckRunEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val checklistId: String,
    val name: String,
    val checklist: String,
    val marks: String = "{}",
    val createdAt: Long,
    val updatedAt: Long,
)

@Dao
interface LibraryDao {
    @Query("SELECT * FROM books WHERE registerId = :registerId ORDER BY updatedAt DESC, id DESC") fun books(registerId: String): Flow<List<BookEntity>>
    @Query("SELECT * FROM books WHERE id = :id") fun book(id: Long): Flow<BookEntity?>
    @Query("SELECT * FROM books WHERE id = :id") suspend fun bookNow(id: Long): BookEntity?
    @Insert suspend fun insertBook(book: BookEntity): Long
    @Update suspend fun updateBook(book: BookEntity)
    @Query("UPDATE books SET updatedAt = :at WHERE id = :id") suspend fun touchBook(id: Long, at: Long)
    @Query("DELETE FROM books WHERE id = :id") suspend fun deleteBook(id: Long)

    @Query("SELECT * FROM entries WHERE bookId = :bookId ORDER BY id") fun entries(bookId: Long): Flow<List<EntryEntity>>
    @Query("SELECT * FROM entries WHERE id = :id") suspend fun entry(id: Long): EntryEntity?
    @Insert suspend fun insertEntry(entry: EntryEntity): Long
    @Update suspend fun updateEntry(entry: EntryEntity)
    @Query("DELETE FROM entries WHERE id = :id") suspend fun deleteEntry(id: Long)

    @Query("SELECT inputs FROM tool_inputs WHERE toolId = :toolId") suspend fun toolInputs(toolId: String): String?
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun saveToolInputs(row: ToolInputsEntity)

    @Query("SELECT * FROM check_runs WHERE checklistId = :checklistId ORDER BY updatedAt DESC, id DESC") fun runs(checklistId: String): Flow<List<CheckRunEntity>>
    @Query("SELECT * FROM check_runs WHERE id = :id") fun run(id: Long): Flow<CheckRunEntity?>
    @Insert suspend fun insertRun(run: CheckRunEntity): Long
    @Query("UPDATE check_runs SET marks = :marks, updatedAt = :at WHERE id = :id") suspend fun saveMarks(id: Long, marks: String, at: Long)
    @Query("UPDATE check_runs SET name = :name WHERE id = :id") suspend fun renameRun(id: Long, name: String)
    @Query("DELETE FROM check_runs WHERE id = :id") suspend fun deleteRun(id: Long)
}

/**
 * The user's own library records, kept apart from the exam history in mpr.db. As there, no
 * destructive migration: a schema change must ship a tested Migration.
 */
@Database(entities = [BookEntity::class, EntryEntity::class, ToolInputsEntity::class, CheckRunEntity::class], version = 1, exportSchema = true)
abstract class LibraryDatabase : RoomDatabase() {
    abstract fun dao(): LibraryDao

    companion object {
        const val NAME = "library.db"
        fun build(context: Context): LibraryDatabase = Room.databaseBuilder(context.applicationContext, LibraryDatabase::class.java, NAME).build()
    }
}

/** [status] is ok, fix, na, or blank when only a note was written. */
@Serializable data class CheckMark(val status: String = "", val note: String = "")

/** Reads and writes the user's records, turning the stored JSON text into maps. */
class LibraryRecords(private val dao: LibraryDao, private val now: () -> Long) {
    data class Book(val id: Long, val registerId: String, val name: String, val settings: Map<String, String>, val updatedAt: Long)
    data class Entry(val id: Long, val fields: Map<String, String>)
    data class Run(val id: Long, val name: String, val checklist: LibChecklist, val marks: Map<String, CheckMark>, val updatedAt: Long)

    fun books(registerId: String): Flow<List<Book>> = dao.books(registerId).map { l -> l.map(::toBook) }
    fun book(id: Long): Flow<Book?> = dao.book(id).map { it?.let(::toBook) }
    suspend fun addBook(registerId: String, name: String): Long = dao.insertBook(BookEntity(registerId = registerId, name = name, createdAt = now(), updatedAt = now()))
    suspend fun renameBook(id: Long, name: String) { dao.bookNow(id)?.let { dao.updateBook(it.copy(name = name, updatedAt = now())) } }
    suspend fun saveSettings(id: Long, settings: Map<String, String>) { dao.bookNow(id)?.let { dao.updateBook(it.copy(settings = pack(settings), updatedAt = now())) } }
    suspend fun deleteBook(id: Long) = dao.deleteBook(id)

    fun entries(bookId: Long): Flow<List<Entry>> = dao.entries(bookId).map { l -> l.map { Entry(it.id, unpack(it.fields)) } }
    suspend fun entry(id: Long): Entry? = dao.entry(id)?.let { Entry(it.id, unpack(it.fields)) }
    suspend fun saveEntry(bookId: Long, id: Long, fields: Map<String, String>) {
        val old = if (id == 0L) null else dao.entry(id)
        val clean = pack(fields.filterValues { it.isNotBlank() })
        if (old == null) dao.insertEntry(EntryEntity(bookId = bookId, fields = clean, createdAt = now(), updatedAt = now()))
        else dao.updateEntry(old.copy(fields = clean, updatedAt = now()))
        dao.touchBook(bookId, now())
    }
    suspend fun deleteEntry(id: Long) = dao.deleteEntry(id)

    suspend fun toolInputs(toolId: String): Map<String, String> = dao.toolInputs(toolId)?.let(::unpack) ?: emptyMap()
    suspend fun saveToolInputs(toolId: String, inputs: Map<String, String>) = dao.saveToolInputs(ToolInputsEntity(toolId, pack(inputs)))

    fun runs(checklistId: String): Flow<List<Run>> = dao.runs(checklistId).map { l -> l.mapNotNull(::toRun) }
    fun run(id: Long): Flow<Run?> = dao.run(id).map { it?.let(::toRun) }
    suspend fun startRun(checklist: LibChecklist, name: String): Long = dao.insertRun(
        CheckRunEntity(checklistId = checklist.id, name = name, checklist = PackJson.encodeToString(LibChecklist.serializer(), checklist), createdAt = now(), updatedAt = now()),
    )
    suspend fun saveMarks(id: Long, marks: Map<String, CheckMark>) = dao.saveMarks(id, PackJson.encodeToString(MARKS, marks), now())
    suspend fun renameRun(id: Long, name: String) = dao.renameRun(id, name)
    suspend fun deleteRun(id: Long) = dao.deleteRun(id)

    private fun toBook(b: BookEntity) = Book(b.id, b.registerId, b.name, unpack(b.settings), b.updatedAt)
    private fun toRun(r: CheckRunEntity): Run? = runCatching {
        Run(r.id, r.name, PackJson.decodeFromString(LibChecklist.serializer(), r.checklist), PackJson.decodeFromString(MARKS, r.marks), r.updatedAt)
    }.getOrNull()

    private fun pack(m: Map<String, String>) = PackJson.encodeToString(TEXTS, m)
    private fun unpack(s: String): Map<String, String> = runCatching { PackJson.decodeFromString(TEXTS, s) }.getOrDefault(emptyMap())

    private companion object {
        val TEXTS = MapSerializer(String.serializer(), String.serializer())
        val MARKS = MapSerializer(String.serializer(), CheckMark.serializer())
    }
}
