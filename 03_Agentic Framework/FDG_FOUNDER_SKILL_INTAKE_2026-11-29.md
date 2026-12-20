---
document_id: FDG-SKILL-INTAKE-2026-11-29
status: Founder-directed intake — committed project skills UNTESTED in a fresh session; hand-off installs NOT executed
owner: FMCIS / Nex orchestration
created: 2026-11-29
---

# Founder skill intake — 2026-11-29

Founder asked for 14 GitHub skill sets "on my machine, or committed into this repo as project skills, and handed off". This record preserves the actual disposition of each, with pinned commits. It extends [[03_Agentic Framework/FDG_EXTERNAL_SKILLS_CLAUDE_CODEX_CANDIDATES_2026-10-22|the external skills candidate review]] and the [[03_Agentic Framework/FDG_PROJECT_START_SKILLS_SECURITY_GATE_2026-10-25|project-start skills gate]]; it does not replace them.

**Status wording:** `COMMITTED` = files are in `.claude/skills/` on the branch, audited for scripts/hooks/network; NOT yet verified to activate in a fresh local session. `HANDOFF` = not committed; founder runs the command on their own machine after review. Nothing was installed globally and no account, key or hook was touched.

## Disposition

| Request | Resolved to (commit) | Disposition | Why |
|---|---|---|---|
| Ponytail | DietrichGebert/ponytail `ebd8654c2c62` (MIT) | **COMMITTED** — 6 skills | Markdown only. Its `hooks/` statusline and plugin manifests were not copied. |
| unslop | heydamir/unslop `620163eedb35` (CC-BY-4.0) | **COMMITTED** | Local Playwright screenshot scripts only; needs `npm i -D playwright` in the target project. Attribution in THIRD_PARTY_NOTICES. |
| elephant goldfish model | google/elephant-goldfish-model `46933754e63c` (Apache-2.0) | **COMMITTED** — 8 `egm-*` skills | Markdown + test YAML; no scripts. Review-loop skills overlap the FMCIS cross-provider loop: use as a method, not a replacement. |
| claude code setup | anthropics/claude-plugins-official `0fbfda5a91f4` (Apache-2.0), `claude-automation-recommender` | **COMMITTED** — read-only advisor | Matches the existing CLAUDE.md read-only setup-advisor item. |
| Hallmark | Nutlope/hallmark `04977e15f3df` (MIT) | **COMMITTED (filtered)** | Excluded `install-hook.mjs`, `install.mjs`, `lint-hook.mjs` (write Claude settings/hooks), `imagegen.mjs` (Together.ai API key + external calls), tests, fixtures. Remaining scripts are local lint/render/capture and need Chrome/Puppeteer. Visual-craft rules in CLAUDE.md still apply. |
| anatomy | Hainrixz/claude-anatomy `8fe4709c2673` (MIT) | **COMMITTED** (`anatomia-cc`, Spanish/English) | Assumption: "anatomy" = the Claude Code "what do I build" skill. `wheresryan22/anatomy-figures` (React figures) was not chosen. Correct me if wrong. |
| matt pocock | mattpocock/skills `255351f0a1d3` (MIT) | **COMMITTED (5 of 39)**: `tdd`, `diagnosing-bugs`, `grill-me`, `handoff`, `to-spec` | Curated, not bulk. `code-review` was dropped: it collides with the built-in `/code-review`. `diagnosing-bugs` includes a human-in-the-loop shell *template* (not auto-run). Others available on request. |
| agent skills | anthropics/skills `e4bb5d960d87` | **NOT COMMITTED** | Ambiguous (20 skills, no licence file at repo root; many already available via the Claude platform). Name the skills you want. |
| security audit | — | **NOT COMMITTED** | No single repo identified. Existing coverage: built-in `/security-review`, FSIS-0803/0804 gates, `fdg-client-data-security-gate`. Name a repo if you want another. |
| impeccable | pbakaus/impeccable `89dd7ea1627f` (Apache-2.0) | **HANDOFF only** | Ships hooks (`.cursor/hooks.json`, `.github/hooks/`) and a Rust binary; CLAUDE.md says Impeccable hooks/binary are not auto-installed. |
| everything claude code | affaan-m/everything-claude-code `4adeee6732a1` (MIT) | **HANDOFF only — not recommended as bulk** | 1,089 skills, observer hooks (`continuous-learning-v2`), memory/learning layers. CLAUDE.md forbids mass install and auto-learning hooks. Pick individual skills instead. |
| Agent Reach | Panniantong/Agent-Reach `8d9ecc1f5521` (MIT) | **HANDOFF only** | A CLI that reads Twitter/Reddit/YouTube etc.; needs `uv`, network and possibly cookies/accounts. Its install guide runs `curl ... \| sh` for uv. Never install the PyPI `agent-reach` package (not this project). |
| Cli anything | HKUDS/CLI-Anything `34f519533bc1` (Apache-2.0) | **HANDOFF only** | 151 per-application skills; install the hub meta-skill only. |
| ui-ux-pro-max (link given) | nextlevelbuilder/ui-ux-pro-max-skill `968fb3156775` (MIT) | **No new install** | Already a P0 mandatory gate (pinned `623a9a90…`; see FPIS-UX-0007). HEAD has moved since that pin. Use `python tools/ui-ux-pro-max/bootstrap.py --agents claude --apply`; do not bump the pin without review. |

## Install on your machine (hand-off)

Committed skills: `git pull` this branch (or merge the PR) in your local clone and start a new Claude Code session in the repo. Project skills in `.claude/skills/` load automatically; run `/skills` to confirm and invoke e.g. `/ponytail`, `/unslop`, `/hallmark`, `/egm-lite`.

Hand-off items — run only after reading the pinned source; each is a separate decision:

```bash
# Agent Reach (network CLI; installs uv if missing; run `agent-reach setup` only after reading what channels it enables)
uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip
```

```bash
# CLI-Anything hub meta-skill only (drop -g to keep it project-scoped)
npx skills add HKUDS/CLI-Anything --skill cli-hub-meta-skill -y
```

```bash
# Impeccable (installs hooks and binary - review hooks first; CLAUDE.md says do not auto-install)
npx impeccable install
```

`everything-claude-code` is intentionally not given a one-line command; see disposition.

## Verification status and gaps

- Executed: repo clone at pinned commits, file inventory, grep for hooks/network/exec/secrets patterns, copy with exclusions, skill discovery in this session (the new skills appeared in the available-skills list).
- NOT executed: any skill's behaviour, `unslop`/`hallmark` scripts (need Playwright/Chrome), Windows behaviour, independent review. Upstream repos were not audited line by line — only the committed subset was scanned with patterns.
- Skills are third-party prompts that steer agent behaviour. Treat as candidate tooling; FDG standards win on conflict. Ponytail ("laziest senior dev") and Hallmark/unslop (taste) must not override FPIS premium identity, security gates or professional-review requirements.

## Update 2026-11-30 — Founder decision: GitHub canonical, local and cloud installed from it

Founder directed that everything be installed for both local and cloud Claude Code, with this repository on GitHub as the source of truth (rule recorded in `CLAUDE.md`). Cloud sessions see only what is committed, so the committed items below are the cloud install.

**COMMITTED to `main` (local and cloud receive these from GitHub):**
- PR #32 merged: the 23 skills above, with the `THIRD_PARTY_NOTICES.md` provenance.
- `unlazy` — Leonxlnx/unlazy `16671491f667` (MIT). Stop-hook installer and hook omitted, tests/research omitted (hooks need Founder consent).
- 45 OmniRoute operation skills — cheaper-inference/OmniRoute `a805b064c2c0` (MIT). Markdown documentation for operating a gateway that is **not deployed**; `ponytail` duplicate excluded. Founder explicitly approved this bulk addition on 2026-11-30, overriding the earlier bulk-install caution for this one set; OmniRoute itself stays `INSTALL_PENDING` under the 2026-10-22 workflow.
- `.claude/settings.json` — enables the `superpowers` plugin and registers the `superpowers-marketplace` and `anthropic-agent-skills` marketplaces. No plugin from `anthropic-agent-skills` is enabled yet; marketplace records alone are not evidence of a working skill.

**LOCAL ONLY (cannot be committed; programs, not skills):** Agent Reach 1.6.1 installed with `uv` from commit `8d9ecc1f5521` — `agent-reach setup` was **not** run; the user-level copies of `unlazy` and the OmniRoute skills in `~/.claude/skills`.

**Still `HANDOFF` / not done:** CLI-Anything (needs a chosen target project), Impeccable, `everything-claude-code` (not recommended as bulk), SkillSpector scan (read-only vetting done; not run).

**Verification:** the committed files are byte-exact from the pinned upstream commits and were scanned for hooks, network, exec and secret patterns. `unlazy` and the OmniRoute skills were observed in a local session's available-skills list from the user-level install. **Not yet verified:** discovery of the committed project skills in a fresh clone, activation in a cloud session, and any skill's behaviour. Status: `INSTALLED_UNVERIFIED` until a fresh session runs `/skills` and a cloud session confirms.

**Known tension:** `ponytail` ("laziest solution on any coding task") and `unlazy` (completion discipline for substantial work) pull in opposite directions and both now load. FDG `CLAUDE.md` governs on conflict; the Founder should choose which to keep or scope.

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- **Agent Reach.** Before `agent-reach setup` adds a channel, check that platform's terms of use (R8). Read public content only, and connect no browser cookies or logged-in accounts — the founder's, a client's or anyone else's — unless FLIS has cleared that platform's terms (R1 for anyone else's account; R8 for the founder's own). Collect no personal data beyond the stated purpose (R3).
