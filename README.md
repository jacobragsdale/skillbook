# skillbook

`skillbook` is Jacob's canonical library of portable
[Agent Skills](https://agentskills.io/). Each skill is a `SKILL.md` instruction
file with optional scripts, references, assets, and client metadata.

[`skills/`](skills/) is the source of truth. Edit a canonical skill here, never
an installed copy. The repository contains no skill-serving service or other
runtime: each installed skill is a symlink to its folder here.

## Current skills

Each skill is a folder under [`skills/`](skills/) whose name matches the
`name:` field in its `SKILL.md`.

| Skill | Purpose |
| --- | --- |
| [`api-cli`](skills/api-cli/SKILL.md) | Generate agent-first Python CLIs from OpenAPI, Swagger, and AsyncAPI specs: search-first discovery, compact help, trimmed JSON output, and bounded websocket streams. |
| [`capture-app-context`](skills/capture-app-context/SKILL.md) | Write a repo's operational context (`/capture-app-context` only): environments, logs, databases, AKS workloads, jobs, and outside systems, confirmed read-only through agent-cli, into `docs/app-context.md`. |
| [`design-page`](skills/design-page/SKILL.md) | Build a design page for a system: one self-contained web page of interactive figures, drawn from fact tables that cite the code, with a kit (styles, figure helpers, fonts), a fact check and a page probe. |
| [`diagnosing-bugs`](skills/diagnosing-bugs/SKILL.md) | Diagnose hard bugs and regressions: a red repro loop before any theory, ranked falsifiable hypotheses, and a fix at a correct seam with a regression test. Adapted from [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT). |
| [`grilling`](skills/grilling/SKILL.md) | Grill the user on a plan, design, or decision a round at a time until nothing is left assumed; parked questions go to `to-questionnaire`. Adapted from [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT). |
| [`handoff`](skills/handoff/SKILL.md) | Write a handoff document from live repo state so a fresh agent session can continue the work. Adapted from [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT). |
| [`home-repo`](skills/home-repo/SKILL.md) | Set up a private home repo for an engineering manager: AGENTS.md pointers to every work repo, cross-repo skills and docs, and verified ADO views of their own and the team's work, decided through grilling rounds. Adapted from Matt Pocock's "The Home Repo Pattern" (aihero.dev). |
| [`jacob-create-skill`](skills/jacob-create-skill/SKILL.md) | Create, improve, scaffold, and validate reusable agent skills. |
| [`jacob-email`](skills/jacob-email/SKILL.md) | Search, read, archive, label, and draft Jacob's Proton Mail through the home server's Bridge (`pmail`); never sends. |
| [`jacob-home-server`](skills/jacob-home-server/SKILL.md) | Operate the home server: Docker stacks, SOPS secrets, deployments, backups, media, networking, and recovery. |
| [`perf-tune`](skills/perf-tune/SKILL.md) | Profile-driven performance tuning (`/perf-tune` only): a ranked speedup plan, then approved changes proven by interleaved A/B benchmarks with identical output. |
| [`polish`](skills/polish/SKILL.md) | Run a multi-agent polish pass (`/polish` only): seven review lenses, a verified plan of small improvements, then implement the approved items. |
| [`python-standards`](skills/python-standards/SKILL.md) | Apply high-integrity Python, Pydantic, typing, pandas, async, performance, uv, Ruff, and ty standards. |
| [`python-testing`](skills/python-testing/SKILL.md) | Design and review pytest tests, fixtures, and pandas test data. |
| [`qa-analyst`](skills/qa-analyst/SKILL.md) | Act as analyst and QA tester for a financial-software change (`/qa-analyst` only): clarified spec, frozen test plan, parity testing in QA, and a sealed evidence pack for the ticket. |
| [`retro`](skills/retro/SKILL.md) | Session retro (`/retro` only): digest a Claude Code or pi transcript, classify agent mistakes, and fix each at the highest level that works, words last. Merged from [Matt Pocock's](https://github.com/mattpocock/skills) `retro` and [pstack's](https://github.com/cursor/plugins/tree/main/pstack) `correct` (both MIT). |
| [`rust-tui`](skills/rust-tui/SKILL.md) | Scaffold and extend mouse-first ratatui + crossterm terminal apps in the house style. |
| [`to-questionnaire`](skills/to-questionnaire/SKILL.md) | Turn questions the user can't answer into a Markdown questionnaire for the person who can. Adapted from [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT). |
| [`typescript-standards`](skills/typescript-standards/SKILL.md) | Apply strict TypeScript, Angular, ESLint, template, API, async, and runtime-validation standards. |
| [`winbox`](skills/winbox/SKILL.md) | Smoke-test Windows, WSL, and GUI software on `winbox` (Jacob's Citrix VDI mock PC) via the `winbox` CLI. |
| [`write-diataxis-docs`](skills/write-diataxis-docs/SKILL.md) | Write and audit technical documentation as tutorials, how-to guides, reference, or explanation. |

Skills are model-invocable by default through their descriptions.
`jacob-create-skill` and `capture-app-context` set
`disable-model-invocation: true`: they stay out of the model's context and run
only when invoked by name (`/jacob-create-skill`, `/capture-app-context`).

## Install the skills

Link each skill folder into the directories agents load skills from. A link
makes an edit here live at once:

```bash
for dir in ~/.claude/skills ~/.agents/skills; do
  mkdir -p "$dir"
  ln -sfn "$PWD/skills/python-standards" "$dir/python-standards"
done
```

Repeat the `ln` line for each skill you want installed. To uninstall a skill,
delete its links. Reload an agent after adding a skill or changing
frontmatter.

## Create or update a skill

Use [`jacob-create-skill`](skills/jacob-create-skill/SKILL.md) as the house
process: clarify the intent and boundary, scaffold, draft, and validate.

```bash
uv run skills/jacob-create-skill/scripts/init_skill.py my-skill --dir skills
uv run skills/jacob-create-skill/scripts/validate_skill.py skills/my-skill
```

Every skill must pass validation with no unresolved warnings before commit.
Descriptions are directive triggers: put the capability and main keywords in
the first sentence, then describe when the skill should be used and include an
`even if` clause. Skills are automatic by default; add
`disable-model-invocation: true` only when a skill must never run implicitly.

Bundled Python is self-contained: each script has a PEP 723 header and runs
with `uv run`, without repository environment setup. Put stable supporting
material in `references/` and reusable files in `assets/`.

## Verify changes

Run a changed skill's validator:

```bash
uv run skills/jacob-create-skill/scripts/validate_skill.py skills/<name>
```

For a new, renamed, or removed skill, update its links and the skill table
above. The full workflow is documented in [`AGENTS.md`](AGENTS.md).

## Repository layout

```text
skills/<name>/SKILL.md       # canonical skill instructions
skills/<name>/scripts/       # optional self-contained uv scripts
skills/<name>/references/    # optional on-demand documentation
skills/<name>/assets/        # optional reusable templates or files
AGENTS.md                    # repository workflow and maintenance rules
```

Keep the skill count low: extend an existing skill when its trigger, boundary,
and output remain coherent. Add a new skill only when it has a genuinely
independent capability, dependency, or invocation policy.
