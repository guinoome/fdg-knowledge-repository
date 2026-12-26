# FBPOIS pre-opening prototype: Android app

An APK that shows the screens in `../prototype_pre-opening`. It works offline and updates its screens without a reinstall. Sample data only.

## Install

1. Open `FBPOIS-PreOpening-1.0.apk` on the phone (Android 8 or newer).
2. Android asks once to allow installs from the app you opened it with. Allow it, then tap **Install**.
3. Play Protect may warn because the app does not come from Google Play.

## Comment

Tap **Comment** on any screen, type, and save. **Send all comments** opens the phone's share sheet with every comment, the screen it was made on and the app version. Comments stay on the phone until you send them.

## Send an update to phones

1. Change the files in `../prototype_pre-opening`.
2. Run `python make_bundle.py "<version>" "<what changed>"`. If Windows blocks the write, the script prints the file to save.
3. Commit and push.

Installed apps look for a new build when opened and every 5 minutes while open. They download and check it quietly, then show **Update available** with **Update now** and **Later**. GitHub can take about 5 minutes to serve every file of a new push; until then the app keeps the old screens and tries again every 30 seconds. The app reads `main` and `claude/project-thread-e3769a` and takes the higher build number, so merging the branch does not stop updates.

Each file is checked against the checksum in `app-bundle.json` before it replaces the old copy. Anyone who can push to those two branches can change what the app shows.

## When a new APK is needed

Only for changes to the files in this folder, such as the icon, permissions or the update pop-up itself. Raise `VERSION_CODE` in `build_apk.py`, build, and install over the old app.

```
python build_apk.py <output folder> C:\fdg-build\keys\fbpois-preopen-release.p12 C:\fdg-build\keys\fbpois-preopen-release-password.txt
```

The signing key is only on the owner's PC, never in this repository. Back up both files: without them, a new APK can only be installed by removing the app first, which deletes its data and comments.

Signing certificate SHA-256: `80d6cd28de5e9348028ccab8942f556553c67a1ce8049df2dc00856b590df031`

## Tests

`.github/workflows/fbpois-preopen-android.yml` runs `emulator_test.py` on Android 11 and 15 after every push to these folders.
