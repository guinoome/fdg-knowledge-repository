# ADR-002: Two content channels, delivered as static packs from this repository

- **Status:** Accepted for the first slice (2026-12-22). Founder review pending.
- **Context:** The brief asks for the question bank to grow and be corrected "automatically by updating the examination database", without silently losing learner history and without shipping unreviewed content as if it were reviewed. No qualified reviewer has approved any question yet.

## Decision

1. **Two channels.** *Release* carries only questions a named, qualified human approved. *Preview* also carries `ai_checked` and human-reviewed questions, and the app labels them with a preview notice. New installs start on preview because release is empty. The learner can switch in Settings.
2. **Static delivery.** `build_pack.py` writes `content/dist/<channel>/manifest.json` and `pack-vN.json`. The app reads them from `raw.githubusercontent.com/guinoome/fdg-knowledge-repository/main/…`. That needs no server, costs nothing, and every published byte is reviewable in git history.
3. **Trust comes from verification on the phone.** HTTPS only. The manifest names the pack's size and SHA-256, the app checks both, then runs the full `PackValidator`, and imports in one transaction. Any failure changes nothing.
4. **Monotonic versions.** A phone installs only a higher `pack_version` on the same channel. After a channel switch it installs the other channel's pack only if that version is at least the highest it ever installed on that channel, so a round trip between channels can never bring older questions back. A file import moves the update channel to the file's channel and says so.
5. **Daily check, user-controllable.** On start-up, at most once per 24 hours when auto-update is on, plus a manual *Check now*. Learners can also import a pack file.
6. **Publishing is a merge to `main`.** Branch work never reaches phones. Merging is the founder's decision.

## Alternatives considered

- *Firebase Remote Config or a CMS*: adds accounts, SDKs and data sharing for no gain at this size.
- *Signing packs with a private key*: stronger against a compromised repository, but key custody needs a decision. HTTPS plus hashes in the same commit protect against transport tampering only. **Revisit before any paid release.**
- *Shipping content only with app updates*: slow, and every fix would need a store release.

## Consequences

- Anyone with write access to `main` can publish content to every phone, so branch protection and review on `main` matter.
- GitHub sees the IP address of each update check. The About screen says so.
- The release channel stays empty until a human approves questions. That is deliberate.
