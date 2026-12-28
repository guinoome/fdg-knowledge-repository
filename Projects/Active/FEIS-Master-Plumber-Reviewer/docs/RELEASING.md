# Releasing the app

The app is installed straight from this repository's GitHub Releases page, with no app store in between (see [ADR-003](../decisions/ADR-003-sideloaded-releases-from-github.md)). New questions reach phones separately, through the content channel (see [ADR-002](../decisions/ADR-002-content-channels-and-updates.md) and [CONTENT_GOVERNANCE](CONTENT_GOVERNANCE.md)), and need no new app release.

## The signing key, once

Android installs an update over an existing app only if both are signed with **the same key**. If the key is lost, the next version can only be installed by uninstalling the app first, and that deletes the learner's history on the phone. Treat the key like a house key.

- **Where it lives:** the key was generated on the owner's PC in `C:\fdg-build\keys\`, outside every git folder. That folder holds:
  - `feis-mpr-release.p12`, the key itself (PKCS#12, alias `feis-mpr`, RSA 3072, valid until 2056)
  - `feis-mpr-release-password.txt`, its password
  - `feis-mpr-release.p12.base64.txt`, the same key as text, ready to paste into GitHub
- **Back it up:** copy those three files somewhere safe and off this PC, such as a password manager or an encrypted USB drive. Never commit them, email them or paste them into a chat.
- **The public half is committed:** `release/signing-cert.sha256` holds the certificate's SHA-256 fingerprint. Every release is checked against it, and the release page shows it.

To let GitHub Actions sign releases, the owner adds two repository secrets once. Go to **github.com/guinoome/fdg-knowledge-repository → Settings → Secrets and variables → Actions → New repository secret** and add:

| Name | Value |
|---|---|
| `MPR_SIGNING_KEYSTORE_B64` | the whole content of `feis-mpr-release.p12.base64.txt` |
| `MPR_SIGNING_PASSWORD` | the content of `feis-mpr-release-password.txt` |

GitHub keeps secrets encrypted, hides them in logs, and does not give them to pull requests from forks.

## Cutting a release

1. Raise `versionCode` by one and set `versionName` in `app/build.gradle.kts`. Add a section to `CHANGELOG.md`.
2. Commit, push, and wait for the normal CI run to pass. It builds the release variant unsigned, so release-only problems show up here.
3. Tag the commit and push the tag:
   ```
   git tag mpr-v<versionName>
   git push origin mpr-v<versionName>
   ```
4. The **FEIS Master Plumber Reviewer release** workflow then refuses to publish if any of these fail:
   - the tag must match `versionName`
   - the build number must be higher than every earlier release
   - the signing secrets must be present
   - all question-bank checks and Android tests must pass
   - the APK must be signed by the committed certificate

   If everything passes, it publishes `feis-mpr-<versionName>-vc<versionCode>.apk` with its SHA-256 and install notes. The release is not marked as the repository's "latest", because this repository holds other work too.
5. Within a day, or at once with **Check for updates now**, installed apps show "App version … is available". The learner opens the release page from Settings and installs the new APK over the old one.

## How 0.1.0 and 0.1.1 were released

The secrets were not set yet, so 0.1.0 did not come from the workflow above. A temporary branch built the APK unsigned from the tag, it was signed on the owner's PC with `apksigner` (v2 and v3 schemes, no v1), and CI checked the signer and contents, ran `scripts/emulator_smoke.py` on Android 8, 14 and 15, and published it. The branch was then deleted.

0.1.1 was released the same way, for the same reason, with one more check: the emulators first install the published 0.1.0, finish an exam in it, install 0.1.1 over it, and then do everything else with the network switched off. The tag was created together with the release.

0.2.0 is released the same way. Its emulator check has three parts that run side by side on each Android version: updating from the published 0.1.1 with history kept; the library on a clean, offline install; and a real download of newer content, using a test build that points at a throwaway branch (`-PcontentBranch=…`). The published APK always points at `main`.

0.3.0 was released the same way on 2026-12-28. The update part starts from the published 0.2.0, and a fourth part tries the live diagrams and the live exam. The publishing step waits for all twelve emulator jobs and does not run if one fails. The temporary `claude/feis-mpr-apk*` branches were still on GitHub when this was written.

0.4.0 was released the same way on the same day. Its emulator parts are the update from the published 0.3.0, the board exam simulation, the live diagrams and live exam, and the download of new questions.

## If something goes wrong

- **A bad release:** publish a fixed version with a higher build number. Android does not install an older build over a newer one, so "rolling back" means releasing a newer build of the old code.
- **The key leaked:** generate a new key, replace both secrets and `release/signing-cert.sha256`, and release. Learners have to uninstall and reinstall, which loses on-phone history. Say so in the release notes.
- **The key is lost:** the same as a leak, but there is nothing to revoke.
