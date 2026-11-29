#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Inventory the git repos and agent steering files on this machine, read-only.

Walks the given roots for git repos, skipping dependency and build folders, and
reports for each repo: path, origin remote, remote host, current branch, last
commit, the user's own last commit and recent commit counts, and the agent
steering files and skills it holds. Also lists the user-level skill folders.

It runs only local git commands and never reads file contents, so it is safe
next to secret files and works offline or behind a proxy.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

PRUNE = {
    "node_modules", ".venv", "venv", "target", "dist", "build", ".cache",
    "vendor", "__pycache__", ".tox", ".mypy_cache", ".ruff_cache", ".npm",
    ".cargo", ".rustup", ".local", ".nuget", "site-packages", "bin", "obj",
}
STEERING = [
    "AGENTS.md", "CLAUDE.md", ".github/copilot-instructions.md",
    ".cursor/rules", ".cursorrules", "docs/app-context.md",
]
SKILL_DIRS = [".claude/skills", ".agents/skills", ".github/skills", ".cursor/skills", ".pi/skills", "skills"]
USER_SKILL_DIRS = [
    "~/.claude/skills", "~/.agents/skills", "~/.cursor/skills", "~/.copilot/skills", "~/.pi/agent/skills",
]


@dataclass
class Repo:
    path: str
    remote: str
    host: str
    branch: str
    dirty: bool
    last_commit: str
    my_last_commit: str
    commits_recent: int
    my_commits_recent: int
    steering: list[str] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), "--no-optional-locks", *args],
        capture_output=True, text=True, check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def host_of(remote: str) -> str:
    if not remote:
        return "none"
    if "dev.azure.com" in remote or "visualstudio.com" in remote:
        return "ado"
    if "github.com" in remote:
        return "github"
    return "other"


def is_dir(p: Path) -> bool:
    try:
        return p.is_dir()
    except OSError:
        return False


def is_file(p: Path) -> bool:
    try:
        return p.is_file()
    except OSError:
        return False


def find_repos(roots: list[Path], max_depth: int) -> list[Path]:
    repos: list[Path] = []
    for root in roots:
        base_depth = len(root.parts)
        for dirpath, dirnames, _ in os.walk(root):
            here = Path(dirpath)
            if is_dir(here / ".git"):
                repos.append(here)
            # A .git *file* marks a worktree or submodule: report the main clone only.
            dirnames[:] = [
                d for d in dirnames
                if d not in PRUNE and d != ".git" and not is_file(here / d / ".git")
            ]
            if len(here.parts) - base_depth >= max_depth:
                dirnames.clear()
    return sorted(set(repos))


def skills_in(base: Path, rel_dirs: list[str]) -> list[str]:
    found: list[str] = []
    for rel in rel_dirs:
        d = (base / rel).expanduser()
        if not is_dir(d):
            continue
        try:
            children = sorted(d.iterdir())
        except OSError:
            continue
        for child in children:
            if is_file(child / "SKILL.md"):
                target = f" -> {child.resolve()}" if child.is_symlink() else ""
                found.append(f"{rel}/{child.name}{target}")
    return found


def inspect(repo: Path, since: str) -> Repo:
    email = git(repo, "config", "user.email")
    remote = git(repo, "remote", "get-url", "origin")
    mine = ["--author", email] if email else []
    return Repo(
        path=str(repo),
        remote=remote,
        host=host_of(remote),
        branch=git(repo, "branch", "--show-current") or "(detached)",
        dirty=bool(git(repo, "status", "--porcelain", "--untracked-files=no")),
        last_commit=git(repo, "log", "--all", "-1", "--format=%cs"),
        my_last_commit=git(repo, "log", "--all", "-1", "--format=%cs", *mine) if email else "",
        commits_recent=len(git(repo, "rev-list", "--all", f"--since={since}").splitlines()),
        my_commits_recent=len(git(repo, "rev-list", "--all", f"--since={since}", *mine).splitlines()) if email else 0,
        steering=[s for s in STEERING if (repo / s).exists()],
        skills=skills_in(repo, SKILL_DIRS),
    )


def print_markdown(repos: list[Repo], user_skills: list[str], since: str) -> None:
    print(f"## Repos ({len(repos)}), activity since {since}\n")
    print("| Path | Host | Remote | Branch | Last commit | My last | Commits | Mine | Steering | Skills |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted(repos, key=lambda r: (r.my_last_commit, r.last_commit), reverse=True):
        dirty = " (dirty)" if r.dirty else ""
        print(
            f"| {r.path} | {r.host} | {r.remote or '-'} | {r.branch}{dirty} | {r.last_commit or '-'} "
            f"| {r.my_last_commit or '-'} | {r.commits_recent} | {r.my_commits_recent} "
            f"| {', '.join(r.steering) or '-'} | {len(r.skills)} |"
        )
    print("\n## Skills inside repos\n")
    for r in repos:
        for s in r.skills:
            print(f"- {r.path}: {s}")
    print("\n## User-level skills\n")
    for s in user_skills or ["(none found)"]:
        print(f"- {s}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("roots", nargs="*", default=["~"], help="folders to search (default: ~)")
    parser.add_argument("--since", default="90 days ago", help="window for recent commit counts (git date, default: '90 days ago')")
    parser.add_argument("--max-depth", type=int, default=6, help="folder depth to search below each root (default: 6)")
    parser.add_argument("--format", choices=["md", "json"], default="md", help="md for a person, json for an agent (default: md)")
    args = parser.parse_args()

    roots = [Path(r).expanduser().resolve() for r in args.roots]
    missing = [str(r) for r in roots if not r.is_dir()]
    if missing:
        print(f"error: not a folder: {', '.join(missing)}", file=sys.stderr)
        return 2
    if subprocess.run(["git", "--version"], capture_output=True, check=False).returncode != 0:
        print("error: git is not on PATH", file=sys.stderr)
        return 2

    repos = [inspect(p, args.since) for p in find_repos(roots, args.max_depth)]
    user_skills = skills_in(Path.home(), [d.removeprefix("~/") for d in USER_SKILL_DIRS])
    if args.format == "json":
        json.dump({"since": args.since, "repos": [asdict(r) for r in repos], "user_skills": user_skills}, sys.stdout, indent=2)
        print()
    else:
        print_markdown(repos, user_skills, args.since)
    return 0


if __name__ == "__main__":
    sys.exit(main())
