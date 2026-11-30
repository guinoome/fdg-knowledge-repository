---
document_id: FDG-SKILL-INSTALL-2026-11-29
status: Founder install instructions — NOT executed on the Founder's machine; commands untested unless stated
owner: Founder (executes), FMCIS / Nex (reference)
created: 2026-11-29
related: FDG_FOUNDER_SKILL_INTAKE_2026-11-29
---

# Install the founder skills in Claude Code desktop

Source of truth for what each skill is, its pinned commit and why some are hand-off only: [[03_Agentic Framework/FDG_FOUNDER_SKILL_INTAKE_2026-11-29|Founder skill intake]]. Licences and attribution: `.claude/skills/THIRD_PARTY_NOTICES.md`.

**Nothing below has been run on your computer.** Do the steps in order. Stop at any step that behaves unexpectedly and ask Claude Code to explain before continuing.

## Part 1 — Get the 23 committed skills (no install needed)

These are already in this repo under `.claude/skills/` on branch `claude/quirky-hypatia-9v8mhc` (PR #32). Claude Code loads project skills from there automatically.

1. Open a terminal in your local clone of `guinoome/fdg-knowledge-repository`.

```bash
git fetch origin claude/quirky-hypatia-9v8mhc
```

```bash
git checkout claude/quirky-hypatia-9v8mhc
```

2. Open that folder in Claude Code desktop, start a **new session**, and type `/skills`.
3. You should see these 23 names (plus the existing `fdg-*` skills):

| Group | Skills |
|---|---|
| Ponytail (simplicity) | `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-help`, `ponytail-debt`, `ponytail-gain` |
| UI taste | `unslop`, `hallmark` |
| Claude Code guidance | `anatomia-cc`, `claude-automation-recommender` |
| Elephant-Goldfish Model (Google) | `egm-bootstrap`, `egm-brainstorm`, `egm-draft`, `egm-drift-report`, `egm-lite`, `egm-resolve`, `egm-review`, `egm-review-loop` |
| Matt Pocock | `tdd`, `diagnosing-bugs`, `grill-me`, `handoff`, `to-spec` |

4. Try one harmless command: `/ponytail-help`. If a skill is missing, say so to Claude Code and paste this file's name; do not copy files by hand.

Notes: `unslop` and `hallmark` have local scripts that need Node, and Chrome/Puppeteer or Playwright (`npm i -D playwright`) in the project you apply them to. `egm-*` and the review-loop skills overlap FDG's cross-provider review rule — use them as method, not as a replacement. Pin: these were copied from the upstream commits listed in the intake file.

## Part 2 — Optional extras (run one at a time)

Order is from lowest to highest risk. Each can be skipped.

### 2.1 Security scan of the skills first (recommended)

`NVIDIA/SkillSpector` (Apache-2.0) scans agent skills for malicious patterns. It was found by search only; it has **not** been read or run by Claude. Ask Claude Code desktop:

> Read https://github.com/NVIDIA/SkillSpector, summarize what it runs and what network access it needs, then tell me the safest way to run it against `.claude/skills/` in this repo. Do not run it until I approve.

### 2.2 Anthropic agent skills (`anthropics/skills`)

Inside Claude Code desktop, type:

```text
/plugin marketplace add anthropics/skills
```

Then open `/plugin` and choose only the skills you want. The repo has no licence file at its root, so check each skill's own licence before commercial use. Exact plugin names were not verified — pick from the list.

### 2.3 CLI-Anything (hub meta-skill only)

Needs Node.js. Run in your project folder (project-scoped; the upstream README also shows a `-g` global variant — do not use it):

```bash
npx skills add HKUDS/CLI-Anything --skill cli-hub-meta-skill -y
```

Upstream commit reviewed: `34f519533bc175d2fe287ab8316b0dd99bb9cc43` (Apache-2.0). The repo has 151 per-application skills — install individual ones later only if you need them.

### 2.4 Agent Reach — reads Twitter, Reddit, YouTube and more

This gives the agent network access to external sites and possibly accounts or cookies. Install the program, then read what `setup` would enable **before** running it.

Needs `uv` (`uv --version`). If missing, follow https://docs.astral.sh/uv/ (do not paste a `curl | sh` line you have not read). Then:

```bash
uv tool install "git+https://github.com/Panniantong/Agent-Reach@8d9ecc1f5521fe7d223cde782aaa4005695e2671"
```

```bash
agent-reach version
```

Ask Claude Code desktop to read `docs/install.md` in that repo and list every channel and credential `agent-reach setup` would turn on, then decide. Do **not** install the PyPI package named `agent-reach` — it is a different project. MIT licence.

### 2.5 Everything Claude Code (ECC) — highest risk, try in a scratch project

1,089 skills plus learning/observer hooks and memory layers. Your repo's `CLAUDE.md` forbids bulk install and auto-learning hooks, so do this only in a throwaway folder, never in the FDG repo. Needs Node.js 18+.

```bash
mkdir ~/ecc-trial && cd ~/ecc-trial && git init
```

```bash
npx ecc-universal@2.2.3 setup
```

Choose project scope, decline hooks and memory features where offered, then start Claude Code in that folder and run `/plugin list` (upstream says `ecc@ecc` should appear). Upstream commit reviewed: `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` (MIT). Copy only the individual skills you actually want into your real projects.

## Part 3 — Not installed, still waiting on you

- **Impeccable** (`pbakaus/impeccable`): installs hooks and a binary. Not requested again, so skipped. Command if you decide to: `npx impeccable install` — read its hooks first.
- **"Unlazy skills":** unclear. If you meant `ponytail` or `unslop`, they are already in Part 1; otherwise send the repo link.
- **"Security audit":** no single top-starred skill exists; use the built-in `/security-review` and step 2.1.
- **UI UX Pro Max:** already your mandatory gate. Use `python tools/ui-ux-pro-max/bootstrap.py --agents claude --apply` from the repo, do not bump the pinned version.

## Part 4 — Verify and roll back

- **Verify:** new session → `/skills` (Part 1) and `/plugin list` (Parts 2.2, 2.5). Run each tool's version command if it has one. Tell Claude Code "write the actual results into the intake file's Verification section" so the status becomes evidence, not assumption.
- **Roll back Part 1:** `git checkout main`. **Part 2.3–2.5:** ask Claude Code to list exactly what each step created (files, `~/.claude` entries, `uv tool list`) and remove only those; `uv tool uninstall agent-reach` removes Agent Reach.
- **Precedence:** if any skill's instructions conflict with FDG's `CLAUDE.md` or approval gates, FDG wins. Skills such as Ponytail or Hallmark must not override security, professional-review or premium-design requirements.
