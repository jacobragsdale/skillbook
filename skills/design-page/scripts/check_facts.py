#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Check a design page's fact tables against the repo the page describes.

PAGE is the page's folder. Its facts.js holds `const FACTS = ` followed by
strict JSON. Every object with an "id" is a row, and a row needs one basis:

  "src": [["path/in/repo.py", "text that appears in that file"], ...]
  "ran": "the command whose output the row shows"
  "given": "who stated it, for a fact that is not in the code"
  "made_up": "what was invented, as the footer should name it"

The check fails (exit 1) when a row has no basis, when a cited file is gone,
or when a quote is no longer in its file. It also lists the rows that cite a
file changed since the commit in FACTS.page.commit: read those rows against
the code again, then set the commit to the one you checked against.
"""

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

BASES = ("src", "ran", "given", "made_up")
MIN_QUOTE = 8


def load_facts(page: Path) -> dict:
    path = page / "facts.js"
    if not path.is_file():
        sys.exit(f"{path} does not exist: PAGE is the folder that holds facts.js")
    text = path.read_text(encoding="utf-8")
    head = re.search(r"\bFACTS\s*=\s*", text)
    if head is None:
        sys.exit(f"{path}: expected `const FACTS = ` followed by JSON")
    body = text[head.end() :].rstrip().rstrip(";")
    try:
        facts = json.loads(body)
    except json.JSONDecodeError as exc:
        line = text[: head.end()].count("\n") + exc.lineno
        sys.exit(
            f"{path}:{line}: not strict JSON ({exc.msg}). Keep facts.js to data: "
            "double-quoted keys, no comments, no trailing commas. Code goes in app.js."
        )
    if not isinstance(facts, dict) or not isinstance(facts.get("page"), dict):
        sys.exit(f'{path}: FACTS needs a "page" object with system, version, commit and root')
    return facts


def find_rows(node: object, where: str = "") -> Iterator[tuple[str, dict]]:
    """Every object that has an "id", with a label such as run.steps[load]."""
    if isinstance(node, dict):
        if "id" in node:
            yield f"{where}[{node['id']}]", node
        for key, value in node.items():
            if key not in BASES:
                yield from find_rows(value, f"{where}.{key}" if where else key)
    elif isinstance(node, list):
        for value in node:
            yield from find_rows(value, where)


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def check_src(label: str, src: object, root: Path, cache: dict[str, str | None]) -> list[str]:
    if not isinstance(src, list) or not src or not all(
        isinstance(pair, list) and len(pair) == 2 and all(isinstance(s, str) for s in pair)
        for pair in src
    ):
        return [f'BAD SRC   {label}: "src" is a list of ["path", "quote"] pairs']
    problems = []
    for rel, quote in src:
        if rel not in cache:
            file = (root / rel).resolve()
            inside = file.is_relative_to(root.resolve())
            cache[rel] = squash(file.read_text(encoding="utf-8", errors="replace")) if inside and file.is_file() else None
        text = cache[rel]
        if text is None:
            problems.append(f"GONE      {label}: {rel} is not a file under {root}")
        elif len(squash(quote)) < MIN_QUOTE:
            problems.append(f'WEAK      {label}: quote "{quote}" is under {MIN_QUOTE} characters, so it proves nothing')
        elif squash(quote) not in text:
            problems.append(f'STALE     {label}: "{quote}" is no longer in {rel}')
    return problems


def changed_since(root: Path, commit: str) -> set[str] | str:
    """Files that differ between the stamped commit and the working tree, or why that is unknown."""
    try:
        top = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        out = subprocess.run(
            ["git", "-C", str(root), "diff", "--name-only", commit, "--"],
            capture_output=True, text=True, check=True,
        ).stdout
    except FileNotFoundError:
        return "git is not installed"
    except subprocess.CalledProcessError as exc:
        return squash(exc.stderr) or "git failed"
    here = root.resolve()
    changed = set()
    for name in out.splitlines():
        file = Path(top) / name
        if file.is_relative_to(here):
            changed.add(file.relative_to(here).as_posix())
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("page", type=Path, help="the page's folder, which holds facts.js")
    parser.add_argument("--root", type=Path, help="the described repo (default: FACTS.page.root, relative to PAGE)")
    parser.add_argument("--strict", action="store_true", help="also fail when a cited file changed since the stamped commit")
    args = parser.parse_args()

    facts = load_facts(args.page)
    meta = facts["page"]
    root = args.root or args.page / meta.get("root", ".")
    if not root.is_dir():
        sys.exit(f"{root} is not a folder: set FACTS.page.root or pass --root")

    rows = list(find_rows({k: v for k, v in facts.items() if k != "page"}))
    counts: dict[str, int] = dict.fromkeys(BASES, 0)
    problems: list[str] = []
    cited: dict[str, list[str]] = {}
    cache: dict[str, str | None] = {}
    seen: set[str] = set()
    for label, row in rows:
        if label in seen:
            problems.append(f"DUPLICATE {label}: two rows in one table share this id")
        seen.add(label)
        bases = [b for b in BASES if b in row]
        if not bases:
            problems.append(f"NO BASIS  {label}: add src, ran, given or made_up")
            continue
        for base in bases:
            counts[base] += 1
            if base == "src":
                problems += check_src(label, row["src"], root, cache)
                if isinstance(row["src"], list):
                    for pair in row["src"]:
                        if isinstance(pair, list) and pair and isinstance(pair[0], str):
                            cited.setdefault(pair[0], []).append(label)
            elif not isinstance(row[base], str) or not row[base].strip():
                problems.append(f'EMPTY     {label}: "{base}" needs a sentence, not {row[base]!r}')

    summary = ", ".join(f"{n} {b.replace('_', ' ')}" for b, n in counts.items())
    print(f"{args.page / 'facts.js'}: {len(rows)} rows ({summary}), checked against {root.resolve()}")
    if not rows:
        problems.append('NO ROWS   facts.js has no object with an "id"')
    for line in problems:
        print(line)

    commit = meta.get("commit")
    drift = 0
    if not commit:
        print('NO STAMP  FACTS.page.commit is empty: set it to the commit you checked against')
    else:
        changed = changed_since(root, commit)
        if isinstance(changed, str):
            print(f"NO STAMP  cannot compare with commit {commit}: {changed}")
        else:
            for rel in sorted(set(cited) & changed):
                drift += 1
                print(f"CHANGED   {rel} since {commit}: read again {', '.join(sorted(set(cited[rel])))}")
            if not drift:
                print(f"no cited file has changed since {commit}")

    failed = bool(problems) or (args.strict and (drift > 0 or not commit))
    print("FAILED" if failed else "ok")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
