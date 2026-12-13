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
| [`agent-router`](skills/agent-router/SKILL.md) | Route delegated agent tasks to Fable, Opus, Astra or Neon (via `claude`, `codex`, `agy`) by task fit and live subscription quota, and launch them in Rex tabs. |
| [`design-page`](skills/design-page/SKILL.md) | Build a design page for a system: one self-contained web page of interactive figures, drawn from fact tables that cite the code, with a kit (styles, figure helpers, fonts), a fact check and a page probe. |
| [`grilling`](skills/grilling/SKILL.md) | Grill the user on a plan, design, or decision a round at a time until nothing is left assumed. Adapted from [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT). |
| [`home-repo`](skills/home-repo/SKILL.md) | Set up a private home repo for an engineering manager: AGENTS.md pointers to every work repo, cross-repo skills and docs, and verified ADO views of their own and the team's work, decided through grilling rounds. Adapted from Matt Pocock's "The Home Repo Pattern" (aihero.dev). |
| [`jacob-create-skill`](skills/jacob-create-skill/SKILL.md) | Create, improve, scaffold, and validate reusable agent skills. |
| [`jacob-email`](skills/jacob-email/SKILL.md) | Search, read, archive, label, and draft Jacob's Proton Mail through the home server's Bridge (`pmail`); never sends. |
| [`jacob-home-server`](skills/jacob-home-server/SKILL.md) | Operate the home server: Docker stacks, SOPS secrets, deployments, backups, media, networking, and recovery. |
| [`winbox`](skills/winbox/SKILL.md) | Smoke-test Windows, WSL, and GUI software on `winbox` (Jacob's Citrix VDI mock PC) via the `winbox` CLI. |

Skills are model-invocable by default through their descriptions.
`jacob-create-skill` sets `disable-model-invocation: true`: it stays out of the
model's context and runs only when invoked by name (`/jacob-create-skill`).

## Install the skills

Link each skill folder into the directories agents load skills from. A link
makes an edit here live at once:

```bash
for dir in ~/.claude/skills ~/.agents/skills; do
  mkdir -p "$dir"
  ln -sfn "$PWD/skills/grilling" "$dir/grilling"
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
