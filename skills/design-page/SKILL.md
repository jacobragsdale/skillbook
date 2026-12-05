---
name: design-page
description: "Build a design page: one web page of interactive figures that explains a system. Use when the user wants a visual explainer, architecture page or 'in pictures' doc for a codebase, or changes one — even if they only say diagram it."
---

# Design page

A design page is one self-contained web page of interactive figures that
explains how a system works, with every fact on it traced to the system's
code. It is plain HTML, CSS and JavaScript with no build and no libraries, and
it opens from disk.

Work in this order: facts, then figures, then prose. A page written
prose-first reads well and is wrong in places nobody notices; when one such
page was checked sentence by sentence, three of its sections held 16 wrong
claims.

You judge the facts. The owner judges the look. Take no screenshots: the probe
script measures what can be measured, and the owner looks at the page at the
two stops below.

## Rules that hold in every step

- **Draw each thing where it happens.** A step sits in the lane of the
  process, machine or person that does it, as the code shows. When one
  process does everything, lanes may instead say whose code runs. When a
  drawing disagrees with the system, redraw it. A caption or note that
  explains the difference is not a fix. If two modes differ in where work
  runs, the two drawings differ in the same way.
- **Every fact is a row with a basis.** Whatever the page shows about the
  system (a step, a message, a number, an excerpt) is a row in `facts.js`, and
  each row says where it comes from.
- **Use the real thing.** Real commands, real error messages copied from the
  source, and one worked example small enough to follow by hand. Mark anything
  invented as `made_up`; the footer lists it.
- **A colour means a role.** Three hues and red, each naming one kind of
  thing in every figure. Controls and selection stay neutral.

## Step 1: Scope

Find out, from the repo first and the owner second:

- the system, its version, and the commit you will check against
- who reads the page, and what they already know
- which parts the owner thinks matter most, in their words
- where the page lives (default `docs/visual/` in the described repo) and the
  repo's rules for wording, placeholder names and commits

Done when you can state each of the four in a sentence.

## Step 2: Inventory, then a section plan the owner approves

Read the source to answer these questions. Skip a question the system has no
answer to.

1. What does one unit of work (a run, a request, a job, a build) do, step by
   step, and which process, machine or person does each step?
2. What does a user of the system write, and what does the system do around it?
3. Which mechanism does the system own that a reader would not guess, such as
   ordering, batching, caching, retries or layering?
4. What is on disk or in a database after each step, and in which state?
5. How does it fail: where, what stops, which exit code or message, and what
   is left behind?
6. How does a change get from a request to production, who does each step,
   and what evidence does each step leave?
7. What is the surface (commands, endpoints), and what does each one read,
   write and send?
8. What does each kind of check run on, what does it prove, and what does it
   leave unproven?
9. Which file does a person edit for which task, and which module boundaries
   are enforced?

Each answer is a candidate section. Decide its form:

- It gets a **figure** when the answer has places (work happens in different
  processes, machines or hands), an order, or a state that changes with a
  choice.
- It is a **table** when the answer is a list of items with the same
  attributes.
- It is **cut**, or folded into a neighbour, when it holds fewer than three
  facts.

What the owner named in Step 1 outranks these rules. The answer to question 1
is the top figure unless the owner says otherwise. Aim for six to twelve
sections.

Show the owner the plan as a table and stop until they answer:

| Section | Says, in one sentence | Form | Source files |
|---|---|---|---|

## Step 3: Fact tables

Copy the kit's contents into the page's folder and replace its demo content.
Paths to `assets/` and `scripts/` are relative to this skill's folder.

```bash
mkdir -p <page> && cp -r <skill>/assets/kit/. <page>/
```

The kit's files:

- `facts.js` holds `const FACTS = ` followed by strict JSON, and nothing else.
- `app.js` draws the figures from `FACTS`. `kit.js` and `page.css` stay as
  they came, apart from the THEME block at the top of `page.css` and page
  styles at its end.

Fill `facts.js` before drawing anything. Set `FACTS.page` (system, version,
the commit you are reading, and `root`, the path from the page folder to the
repo). Give each section a key, and under it the tables its figure needs.
Facts that only prose states go in a `claims` table under the section's key,
or under `intro` for the lede. Every object with an `id` is a row, and a row
needs at least one basis:

| Key | Use it when | Value |
|---|---|---|
| `src` | the code says so | `[["path/from/root", "text copied from that file"], ...]` |
| `ran` | a tool printed it | the command you ran |
| `given` | the owner stated it and no code can show it | who, and when |
| `made_up` | you invented it for an example | what was invented, worded for the footer |

Write a row only from a file you have open, and copy its quote from that file.
Pick a quote that carries the fact (a signature, a message string, a constant
with its value), at least eight characters long. For an excerpt of output, run
the real tool in a scratch copy of the repo and paste what it printed. Put the
words the page will show (a step's text, a message, a caption's answers) in
the row, so that they are checked with it.

Done when `uv run scripts/check_facts.py <page>` prints `ok` and reports no
row without a basis.

## Step 4: The top figure, which the owner approves

Read `references/figures.md` and `references/voice.md`, then build the top
figure from its rows and write the paragraph above it.

Give the figure a caption panel that answers the same three or four questions
for every step, chosen for this system from: what happens, who does it or
whose code it is, what it proves or how it fails, and what it leaves on disk.

Before showing it, go through every lane, box, arrow and label against the
rows. For each step ask which process the code runs it in, and check that the
box is in that lane. An arrow is a fact too: a row at one of its ends must
cite the code that does that read, write or call.

Run `uv run scripts/probe.py <page>` and fix what it finds. Then tell the
owner how to open the page and stop until they answer. This figure sets the
level of detail for the rest, so take their corrections as rules for every
other section.

## Step 5: The other figures, then the prose

Build each remaining section from its rows, then write the lede and each
section's opening paragraph. A paragraph may say only what rows say; when you
want a sentence that no row supports, add the row to that section's `claims`
first, with its basis, or drop the sentence.

`Kit.footer` writes the footer from `FACTS`. Do not write a list of what is
real by hand.

## Step 6: Check, stamp, hand over

1. Go through `facts.js` row by row with each cited file open at its quote.
   The script proves the quote is there. You check that the row's words say
   what that code does. Fix the row, then whatever was drawn or written from
   it.
2. Read the static prose in `index.html` against the rows, sentence by
   sentence.
3. Run `check_facts.py`, then `probe.py`, then the repo's own checks for the
   files you changed.
4. If the repo has moved since Step 3, set `FACTS.page.commit` to the commit
   you checked against.
5. Tell the owner what the page covers, what is made up, and that nobody has
   judged its look but them.

Done when both scripts print `ok` and the repo's checks pass.

## Changing a page that exists

Run `check_facts.py` first. `STALE` and `GONE` rows are wrong now. `CHANGED`
rows cite a file that has changed since the stamped commit, so read each
against the code. Correct the rows, then the figures and prose drawn from
them, then run Step 6 from item 3. For a change the owner asks for, the same
order holds: rows first.

## Example

A row for one step of a run, taken from the code:

```json
{"id": "load", "short": ["Load", "the data"], "title": "Load the data", "lane": "parent",
 "what": "trellis reads every dataset the model's `Data` class declares.",
 "fail": "The run stops. Exit code 4 if a source cannot be reached.",
 "src": [["src/trellis/runs.py", "def load_model(loader: Loader, model: LoadedModel"],
         ["src/trellis/errors.py", "class Unavailable(LoadError):"]]}
```

The figure, in `app.js`:

```js
Kit.lanes($("#runfig"), FACTS.run);   // lanes, steps, things and edges
Kit.stepper($("#run figure"), { steps: FACTS.run.steps,
  questions: [["What happens", "what"], ["If it fails", "fail"]] });
```

The box for `load` lands in the parent lane because the row says so. The row
may say so only because the code it cites does the loading in the parent
process.

## Bundled resources

- `assets/kit/`: **copy** to start a page. It is a working page about
  `check_facts.py`, so it shows a lanes figure, a stepper and a table drawn
  from rows. Its rows cite this skill's files, so the check fails in another
  repo until every demo row is replaced.
- `scripts/check_facts.py`: **run** to check every row's basis and to list
  rows whose cited files changed since the stamp. `--help` explains the rest.
- `scripts/probe.py`: **run** to use every control at three widths and report
  script errors, sideways scroll, spilled or clipped text and overlapping
  nodes. If it finds no browser, its message says how to get one. On Jacob's
  home server, set `PLAYWRIGHT_BROWSERS_PATH=~/.cache/arcade/pw-browsers`.
- `references/figures.md`: **read** before building the first figure: the
  kit's helpers, the kinds of figure and when each fits, roles, and phones.
- `references/voice.md`: **read** before writing any prose, the first time at
  Step 4.
