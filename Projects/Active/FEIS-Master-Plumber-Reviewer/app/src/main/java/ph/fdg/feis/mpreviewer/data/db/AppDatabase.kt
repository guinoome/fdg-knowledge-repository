package ph.fdg.feis.mpreviewer.data.db

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

/**
 * Schema version 1. There is deliberately no fallbackToDestructiveMigration(): a schema
 * change must ship a tested Migration, so a learner's history is never silently wiped.
 */
@Database(
    entities = [
        TopicEntity::class, SourceEntity::class, QuestionEntity::class, QuestionSetEntity::class,
        ContentReleaseEntity::class, AttemptEntity::class, AttemptItemEntity::class, BookmarkEntity::class,
        QuestionReportEntity::class, StudyProgressEntity::class,
    ],
    version = 1,
    exportSchema = true,
)
abstract class AppDatabase : RoomDatabase() {
    abstract fun contentDao(): ContentDao
    abstract fun attemptDao(): AttemptDao
    abstract fun studyDao(): StudyDao

    companion object {
        const val NAME = "mpr.db"

        /** Add each future Migration here, with a test in MigrationTest. */
        val MIGRATIONS = emptyArray<androidx.room.migration.Migration>()

        fun build(context: Context): AppDatabase =
            Room.databaseBuilder(context.applicationContext, AppDatabase::class.java, NAME)
                .addMigrations(*MIGRATIONS)
                .build()
    }
}
