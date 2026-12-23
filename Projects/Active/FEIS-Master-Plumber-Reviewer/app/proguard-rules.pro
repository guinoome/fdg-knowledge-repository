# kotlinx.serialization and Room ship their own consumer rules.
# Keep the serializable content-pack model so field names survive shrinking.
-keep class ph.fdg.feis.mpreviewer.data.pack.** { *; }
-keep class ph.fdg.feis.mpreviewer.library.** { *; }
