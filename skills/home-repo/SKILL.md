---
name: home-repo
description: "Set up a private home repo that points agents at every work repo. Use when the user wants a home repo, one place to start agents across repos, or to keep up with their team's ADO work — even if they don't say home repo."
---

# Home repo

Set up the user's private home repo: the one git repo they start agent sessions in. It holds an `AGENTS.md`
that points at each of their work repos, the skills and docs that hold across repos, and the verified commands
that show what they and their team have in flight. It belongs to one engineering manager who also does IC work:
nothing in it is shared with the team or published. The pattern comes from Matt Pocock's "The Home Repo
Pattern" (aihero.dev, 2026-11-12). This skill adapts it for a manager and replaces the article's setup prompt.

## What goes in, what stays out

In the home repo:

- `AGENTS.md`, built from `assets/AGENTS.template.md`: working rules, my work, team activity, Other Repos.
- `areas/<area>.md`: pointer files, once there are more than about 20 repos.
- Skills the user owns alone and uses across repos, as whole folders.
- `docs/`: standards, glossary and decisions that hold across repos. Coding standards come first.
- Roster facts a query needs: name, ADO sign-in, the repos each person works in. If the team already keeps a
  roster (a team skills repo's config, for example), point at it instead, so there is one copy.
- Small tooling and config, without secrets.

Outside it:

- **Notes about people.** No 1:1 notes, feedback, performance or impressions, now or later. The roster is
  facts only.
- **Work item copies and status.** ADO is the record. The repo holds the queries, never their results, because
  a status file is stale by the next standup.
- **Repo-specific material.** Each repo's own `AGENTS.md`, build commands and docs stay in that repo.
- **Team-owned material.** Skills and config the team maintains stay where the team keeps them. Point at them.
- **Secrets.** Credentials stay in the stores already in use (`az login`, keyring, password manager).
  Gitignore `.env`.
- **Code and submodules.** Plain pointers do the job.

## Rules for the whole setup

- Read only until the user approves the plan in Step 4. ADO access is read-only queries throughout setup.
- Leave `.env` and other secret files unopened, in every repo.
- Write only inside the home repo and the user's own skill folders. Other repos get no branches, commits or
  edits, not even to remove a duplicate the user owns there: list those as follow-ups. Team repos are shared,
  and teammates still rely on what is in them.
- The home repo gets a private remote, or none. Pushing is the user's call. Before a push, confirm that the
  remote is private.

## Grilling

The decisions come from the user, put to them in rounds. Treat them as a design tree: each decision opens the
ones that hang off it. The **frontier** is every decision whose prerequisites are settled. Ask the whole
frontier in one round, then wait. A question that depends on another question in the same round waits for a
later round.

```
❓ **Q1** - **<title>**: <the question, with the options and the evidence behind them>

➡️ <recommended answer>
```

Number every question, give a recommendation, and word it so "yes" accepts that recommendation. Finding facts is
your job: look up anything the filesystem, git, `gh`, `az` or the tracker can tell you, in a subagent when the
search is wide, and ask the user only for decisions. When the user can't answer ("I'd have to ask X"), mark the
branch **parked**, note who can answer, and keep going. Setup is ready for Step 4 when the frontier is empty and
every branch is settled or parked.

## Step 1: Inventory (read-only)

Run `uv run <this-skill-dir>/scripts/inventory.py [roots...] --format json`, or plain `python3` if uv is
missing. With no root it searches `~`. In WSL, repos may also live on the Windows side. Pass that folder
(for example `/mnt/c/Users/<user>/source/repos`), never all of `/mnt/c`, which takes minutes to search. The script
reports each repo's remote, host, last commit, the user's own last commit, recent commit counts, steering files
and skills. It also lists user-level skills.

Then look up, also read-only:

- **Harnesses and their startup file.** Check which agents are installed and configured (`~/.claude`,
  `~/.cursor`, `~/.copilot`, `~/.pi/agent`, `~/.config/opencode`). Claude Code loads `CLAUDE.md`. Copilot
  CLI, Cursor, pi and OpenCode load `AGENTS.md`.
- **Workspace limits.** For each harness, find out whether a session may edit files outside the folder it
  started in: its docs, its settings, or a sandbox or workspace flag. That fact decides the layout in round 1.
- **Tracker access.** Find which of agent-cli (`ado`), `az boards`, or an ADO MCP server is installed and
  signed in. Run one read-only query for the user's own active items to prove it.
- **Identity.** Get the user's ADO sign-in, team and area path from the tracker or an existing team config.
- **Purpose.** Draft a one-line purpose for each repo from the first paragraph of its README.

Done when you have the inventory, the harness facts, and the user's active items from one live query.

## Step 2: Decisions

Round 1 (its usual frontier):

1. **Which repos go in.** Recommend those with commits by the user or the team in the last 90 days. Leave the
   rest out; the inventory script finds them again later.
2. **Direct pointers or area files.** With 20 or fewer repos, point at each one directly. With more, point
   directly at the ~15 the user commits to most, and group the rest into `areas/<area>.md`, one per ADO area
   path or product.
3. **Location and remote.** Recommend `~/dev/home`, or a `home` folder beside the user's other clones, with a
   private ADO repo in the user's own project. No remote at all is also fine.
4. **Layout.** If every harness can edit outside its starting folder, recommend leaving the clones where they
   are. If any harness cannot, recommend cloning the in-scope repos into `clones/` inside the home repo and
   gitignoring that folder.
5. **Startup file.** `AGENTS.md` is the source. When Claude Code is in use, add a `CLAUDE.md` whose only line
   is `@AGENTS.md`.

Later rounds, once those are settled:

- **Pointer lines.** Show the drafted line for each repo: purpose, path, remote, owner, area, plus a hint where
  one helps ("read its AGENTS.md first", "pull before reading, often stale"). The user corrects only the wrong
  ones.
- **Areas.** Propose the grouping for repos that go in area files.
- **Roster.** Point at the team's existing roster if one exists. Otherwise create `team.toml` with name, ADO
  sign-in and repos per person.
- **Team views.** Recommend these: in flight per person with linked pull requests; stale items (active with no
  pull request, or no update in 3 working days); pull requests waiting on the user's review; blocked items; and
  the user's own items. Ask for N, and for any view they want added or dropped. Each one becomes a command in
  `AGENTS.md`. Recommend a home-repo skill instead only when the views need logic beyond single commands.
- **IC conventions.** Read the worktree and branch naming the user already follows from the inventory (folders
  such as `<repo>-worktrees`, branch names) and recommend that convention.

## Step 3: Shared material

Sort each skill and steering or docs file the inventory found into exactly one bucket:

| Bucket | Means | Goes |
|---|---|---|
| mine, shared | the user's own, true across repos | into the home repo, one copy |
| duplicate | the same item in several places | diff the copies; the newest moves if it is the user's |
| repo-specific | about one repo's code, commands or domain | stays |
| team-owned | maintained by or for the team | stays; the home repo points at it |
| installed | linked from a skills repo, plugin or marketplace | stays installed |

Ask about any item whose bucket the evidence doesn't settle. Done when every item has one bucket.

## Step 4: Plan and approval

Show, in one message:

1. A table with a row per item: name, where it is now, bucket, destination and action.
2. The home repo's file tree.
3. The full `AGENTS.md` draft, with every command already run once read-only and shown to work. A command that
   failed stays out, and you say why.
4. The follow-ups outside the home repo: duplicates the user may remove from other repos themselves.

Settle open items in further rounds. Done when the user approves the table, the tree and `AGENTS.md`.

## Step 5: Apply

1. Create the folder and `git init`. Write `.gitignore` (`.env`, `clones/` if used, local worktree folders).
2. Write `AGENTS.md`, `CLAUDE.md` if needed, area files, docs and roster.
3. Copy each skill folder that moves in, whole, into `.agents/skills/<name>/`. If Claude Code is in use, also
   link `.claude/skills` to `.agents/skills`. Harnesses differ in which project skill folders they read, so
   Step 6 checks discovery.
4. Clone in-scope repos into `clones/` if that layout was chosen.
5. Commit in the home repo. Do not push.

Done when every row of the approved table is applied. Report each row's outcome, and give the reason for
anything you skipped.

## Step 6: Verify

For each harness the user runs, start a fresh session in the home repo and check:

- It names the Other Repos without opening a file, so the startup file loaded.
- Asked to plan a change in a pointed repo, it reads that repo's `AGENTS.md` first.
- It lists the home repo's skills. If it doesn't, link those skills into the harness's user-level skill folder
  and check again.
- A team view command returns current items.

Report each check as pass or fail with what you saw, fix the failures, and re-run them. Done when every check
passes or the user accepts a failure.

## Keeping it current

- A new repo gets one pointer line. A repo that moved or was retired loses its line at once, because a wrong
  pointer misleads more than a missing one.
- Re-run `inventory.py --since "30 days ago"` when the user asks what is active, and compare the result with
  Other Repos.
- When a command gets typed by hand for the third time, add it to `AGENTS.md` or a home-repo skill.

## Why it works this way

- Starting in the home repo gives one session the view across every repo. Plan and grill cross-repo features
  there.
- A session started in the home repo does not load a child repo's `AGENTS.md`, hence the standing rule to read
  it first.
- One clone per repo with a worktree per feature lets several agents work in one repo at once.
- One pointer line per repo works up to about 20. Beyond that the agent faces too many choices at startup, so
  area files reveal detail only when needed (progressive disclosure).
- Submodules work at 5 to 10 repos, but plain pointers do the same job with nothing to keep in sync.

## Example

The user has 48 repos, commits to 14, and the team commits to 9 more. Round 1 proposes 23 in scope: the 14 as
direct pointers and the other 9 in two area files. The approved `AGENTS.md` then holds lines like these:

```
## Other Repos

Orders API (.NET order service): ~/dev/orders-api. Clone from https://dev.azure.com/contoso/Trade/_git/orders-api if missing. Owner: Dana. Area: Trade\Orders. Read its AGENTS.md before changing it.
Pricing jobs: see areas/pricing.md
```

## Bundled resources

- `scripts/inventory.py`: **run** in Step 1, and later to spot new or quiet repos. Read-only, stdlib only.
- `assets/AGENTS.template.md`: **read** in Step 4 as the shape of the home repo's `AGENTS.md`.
