# Third-party project skills — provenance and licences

Added 2026-11-29 at Founder request. Each skill below was copied from the exact upstream commit shown. Full audit and exclusions: `03_Agentic Framework/FDG_FOUNDER_SKILL_INTAKE_2026-11-29.md`. These skills are external, unmodified except for the exclusions listed there; they do not override FDG governance.

| Skills (directory names) | Upstream | Commit | Licence |
|---|---|---|---|
| `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-help`, `ponytail-debt`, `ponytail-gain` | https://github.com/DietrichGebert/ponytail (Dietrich Gebert) | `ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10` | MIT |
| `unslop` | https://github.com/heydamir/unslop | `620163eedb3529d9cd23a3994ed8d287d06f760d` | CC-BY-4.0 — attribution required: "unslop" by heydamir, https://github.com/heydamir/unslop, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: excluded `agents/openai.yaml`. |
| `hallmark` | https://github.com/Nutlope/hallmark | `04977e15f3dfd6ee4b74c887dac3eb52665d6c92` | MIT (licence file kept at `hallmark/LICENSE`) |
| `anatomia-cc` | https://github.com/Hainrixz/claude-anatomy | `8fe4709c2673a9bccae8f85efc4a9bf1d2f81d34` | MIT, Copyright (c) 2026 Enrique (upstream LICENSE) |
| `egm-bootstrap`, `egm-brainstorm`, `egm-draft`, `egm-drift-report`, `egm-lite`, `egm-resolve`, `egm-review`, `egm-review-loop` | https://github.com/google/elephant-goldfish-model | `46933754e63c0424daa9c270d7e0734245d79560` | Apache-2.0 |
| `claude-automation-recommender` | https://github.com/anthropics/claude-plugins-official (`plugins/claude-code-setup`) | `0fbfda5a91f4adc311daca25acc99132f40f0b6e` | Apache-2.0 |
| `tdd`, `diagnosing-bugs`, `grill-me`, `handoff`, `to-spec` | https://github.com/mattpocock/skills (Matt Pocock) | `255351f0a1d3a3a1b6fcf87200c1110f5e8c5777` | MIT |
| `unlazy` (added 2026-11-30 at Founder request) | https://github.com/Leonxlnx/unlazy (Leon Lin) | `16671491f6679ad9378f52604d3bc2415b4120c7` | MIT (licence file kept at `unlazy/LICENSE`). Excluded: `.github`, `tests`, `research`, `CONTRIBUTING.md`, `.gitignore`, and the Stop-hook installer and hook (`scripts/install-hooks.mjs`, `scripts/stop-hook.mjs`) because FDG requires explicit consent for hooks. `SKILL.md` still describes that optional hook; do not install it without the Founder's consent. `scripts/gate-check.mjs` runs approved `CHECK:` commands only when invoked. |
| 45 OmniRoute operation skills (added 2026-11-30 at Founder request): 21 `cli-*` (`cli-a2a` … `cli-tunnel`), 23 `omni-*` (`omni-agents-a2a` … `omni-webhooks`) and `config-codex-cli` | https://github.com/cheaper-inference/OmniRoute (`skills/`) | `a805b064c2c0d7293506f9d4dea3e81ca2457b9c` | MIT — licence text kept at `.claude/skills/THIRD_PARTY_LICENSE_OmniRoute.txt`. Markdown only. Excluded: `skills/ponytail` (a duplicate of the ponytail row above) and `skills/README.md`. These document how to operate an OmniRoute gateway; they do not install, configure or route through one. |

MIT and Apache-2.0 licence texts are in the upstream repositories at the commits above (unlazy and OmniRoute carry theirs in this repository). No upstream hook installers, API-key image generators or test fixtures were copied.
