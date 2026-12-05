const FACTS = {
  "page": {"system": "the design-page fact check", "version": "1", "commit": "2848fb2", "root": "../.."},

  "check": {
    "lanes": [
      {"id": "page", "title": "The page folder", "role": "page",
       "src": [["scripts/check_facts.py", "PAGE is the page's folder. Its facts.js holds"]]},
      {"id": "script", "title": "check_facts.py", "where": "in the script", "role": "check", "note": "Runs every step. Writes nothing.",
       "src": [["scripts/check_facts.py", "def main() -> int:"]]},
      {"id": "repo", "title": "The described repo", "role": "repo", "note": "Read, never written.",
       "src": [["scripts/check_facts.py", "root = args.root or args.page / meta.get(\"root\", \".\")"]]}
    ],
    "things": [
      {"id": "facts", "label": ["`facts.js`", "the page's facts"], "lane": "page", "col": 1,
       "src": [["scripts/check_facts.py", "path = page / \"facts.js\""]]},
      {"id": "files", "label": ["Cited files", "each quote's source"], "lane": "repo", "col": 4,
       "src": [["scripts/check_facts.py", "file = (root / rel).resolve()"]]},
      {"id": "git", "label": ["git", "the stamped commit"], "lane": "repo", "col": 5,
       "src": [["scripts/check_facts.py", "[\"git\", \"-C\", str(root), \"diff\", \"--name-only\", commit, \"--\"]"]]}
    ],
    "edges": [["facts", "read", {"role": "page"}], ["files", "quote", {"role": "repo"}], ["git", "changed", {"role": "repo"}]],
    "steps": [
      {"id": "read", "short": ["Read", "the facts"], "title": "Read the facts", "lane": "script", "where": "in the script, from the page folder",
       "what": "The script reads `facts.js` and parses everything after `const FACTS = ` as JSON.",
       "reads": "`facts.js` in the page folder.",
       "fail": "It stops with the line number when the file is not strict JSON, and says that code belongs in `app.js`.",
       "src": [["scripts/check_facts.py", "def load_facts(page: Path) -> dict:"], ["scripts/check_facts.py", "not strict JSON"]]},
      {"id": "rows", "short": ["Find", "the rows"], "title": "Find the rows", "lane": "script",
       "what": "Every object that has an `id` is a row, however deep it sits. Each row gets a label such as `check.steps[read]`.",
       "reads": "The parsed facts, apart from `page`.",
       "fail": "A page with no rows fails with `NO ROWS`. Two rows of one table with the same id fail with `DUPLICATE`.",
       "src": [["scripts/check_facts.py", "def find_rows("], ["scripts/check_facts.py", "facts.js has no object with an"]]},
      {"id": "basis", "short": ["Require", "a basis"], "title": "Require a basis", "lane": "script",
       "what": "A row must say where it comes from. It needs at least one of `src`, `ran`, `given` or `made_up`.",
       "reads": "Each row's own keys.",
       "fail": "A row with none of the four is printed as `NO BASIS`.",
       "src": [["scripts/check_facts.py", "BASES = (\"src\", \"ran\", \"given\", \"made_up\")"], ["scripts/check_facts.py", "NO BASIS"]]},
      {"id": "quote", "short": ["Look up", "each quote"], "title": "Look up each quote", "lane": "script", "where": "in the script, from the described repo",
       "what": "For each `src` pair the script opens the file and looks for the quote. Runs of spaces and line breaks count as one space on both sides.",
       "reads": "The files that rows cite, under the repo root.",
       "fail": "`GONE` when the file is missing, `STALE` when the quote is no longer in it, `WEAK` when the quote is under 8 characters.",
       "src": [["scripts/check_facts.py", "def check_src("], ["scripts/check_facts.py", "MIN_QUOTE = 8"]]},
      {"id": "changed", "short": ["List", "changed files"], "title": "List changed files", "lane": "script", "where": "in the script, from the described repo",
       "what": "The script asks git which files differ from the commit the page was checked against. For each cited file among them it prints `CHANGED` and the rows to read again.",
       "reads": "`git diff --name-only COMMIT`, with the commit from `FACTS.page.commit`.",
       "fail": "A changed file does not fail the check unless `--strict` is given, because its quotes may still hold.",
       "src": [["scripts/check_facts.py", "\"diff\", \"--name-only\", commit"], ["scripts/check_facts.py", "args.strict and (drift > 0 or not commit)"]]},
      {"id": "report", "short": ["Report", "and exit"], "title": "Report and exit", "lane": "script",
       "what": "The script prints one line per problem, then `ok` or `FAILED`.",
       "reads": "Nothing more.",
       "fail": "Exit code 1 when any row has a problem. Exit code 0 otherwise.",
       "src": [["scripts/check_facts.py", "return 1 if failed else 0"]]}
    ]
  },

  "bases": {
    "rows": [
      {"id": "src", "means": "The code says so.", "example": "[[\"src/app/run.py\", \"def run(\"]]", "checked": "The quote must be in the file.",
       "src": [["scripts/check_facts.py", "\"src\": [[\"path/in/repo.py\", \"text that appears in that file\"], ...]"]],
       "made_up": "the example values in the table of bases"},
      {"id": "ran", "means": "A tool printed it.", "example": "app describe orders", "checked": "Counted. Run the command again to check it.",
       "src": [["scripts/check_facts.py", "\"ran\": \"the command whose output the row shows\""]],
       "made_up": "the example values in the table of bases"},
      {"id": "given", "means": "The owner stated it, and the code cannot show it.", "example": "the owner, 2026-12-04", "checked": "Counted.",
       "src": [["scripts/check_facts.py", "\"given\": \"who stated it, for a fact that is not in the code\""]],
       "made_up": "the example values in the table of bases"},
      {"id": "made_up", "means": "Invented, to make an example.", "example": "the row counts in the second figure", "checked": "Listed in the footer.",
       "src": [["scripts/check_facts.py", "\"made_up\": \"what was invented, as the footer should name it\""]],
       "made_up": "the example values in the table of bases"}
    ]
  }
};
