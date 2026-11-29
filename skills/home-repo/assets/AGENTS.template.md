# Home

<One or two lines: whose repo this is, and that sessions start here to work across repos and to see what the
team has in flight.>

## Working here

- Before changing a repo, read its `AGENTS.md`, and `docs/app-context.md` if it has one. Inside that repo its
  rules win over this file.
- One clone per repo. Each feature gets a worktree: <the user's convention, e.g. `<repo>-worktrees/<branch>`>.
- Branch names carry the work item id: <the user's convention, e.g. `12345-short-slug`>.
- A change across repos uses the same branch name in each repo and one pull request per repo, each linked to
  the same work item.
- ADO is the record of work. Query it; write no status, ticket copies or summaries into this repo.
- This repo holds roster facts only, never notes about people.

## My work

- ADO sign-in: <address>. Team: <ADO team>. Area: <area path>.
- My active items and their pull requests: `<verified command>`

## Team activity

Roster: <`team.toml`, or the path of the team's existing config>.

- In flight per person, with linked pull requests: `<verified command>`
- Stale: active with no pull request, or no update in <N> working days: `<verified command>`
- Pull requests waiting on my review: `<verified command>`
- Blocked: `<verified command>`

## Other Repos

<name> (<what it is>): <local path>. Clone from <remote> if missing. Owner: <person>. Area: <area path>.
<name> (<what it is>): <local path>. Clone from <remote> if missing. Read its AGENTS.md before changing it.

<Over about 20 repos, the rest go in one file per area:>
<Area> (<what lives there>): see `areas/<area>.md`

## Docs

- `docs/<file>.md`: <what it covers, and when to read it>
