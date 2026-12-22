# ADR-003: The app is installed from GitHub Releases, not an app store

- **Status:** accepted by the owner, 2026-12-22
- **Context:** The owner decided the reviewer is a personal project: no Google Play, and it stays in this repository. Phones still need a way to get the app and later versions of it.

## Decision

1. **Distribution.** Each release is a signed APK attached to a GitHub release tagged `mpr-v<versionName>` in this repository. A phone installs it by downloading it in a browser. This repository is public, so no sign-in is needed.
2. **One signing key for every release.** It is kept off the repository, and CI receives it only as two repository secrets. The certificate fingerprint is committed (`release/signing-cert.sha256`), and each release is checked against it before it is published.
3. **Update notice, not self-install.** Once a day, together with the content check, the app reads this repository's release list from the GitHub API. It counts only releases whose tag, file name and links follow the scheme and point at this repository. When one has a higher build number, the app shows a notice on Home and a button in Settings that opens the release page. The app never downloads or installs code itself, and it requests no install permission. Android refuses any APK that is not signed with the installed app's key.
4. **Release builds run the tested code.** R8 shrinking stays off until an on-device or instrumented test can catch a missing keep rule.

## Consequences

- No store review, listing or fee, and updates are as fast as a tag push. In exchange, the learner must allow their browser to install apps once, and Play Protect may warn about an unrecognised developer.
- The key is a single point of failure for in-place updates. [RELEASING.md](../docs/RELEASING.md) covers back-up, leaks and loss.
- GitHub sees each phone's IP address when it checks for updates, the same as it does for the content check. No other data is sent.
- Publishing more widely (Play, or a public announcement) would be a separate decision. It would need the content to be human-reviewed and the release gates in FLIS-0602 to be met first.
