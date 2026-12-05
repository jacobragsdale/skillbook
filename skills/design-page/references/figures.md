# Figures and the kit

How to build a figure from rows with the kit, which kind of figure fits which
facts, and the mistakes already made once. The arguments of each helper are in
the comments of `kit.js`; this file says when to use what.

## Contents

- How a figure is put together
- Kinds of figure
- Roles and colour
- Phones and keyboards
- Mistakes already made once

## How a figure is put together

```html
<figure class="fig">
  <div class="fig-bar"><span class="t"></span> controls </div>
  <div class="fig-body"><div id="runfig"></div></div>
  <figcaption></figcaption>
</figure>
```

Controls go in the bar, the drawing in the body, and what the selected thing
says in the caption. `app.js` fills the drawing from `FACTS`; the HTML holds
no facts beyond headings and opening paragraphs.

Draw boxes as HTML and arrows as an SVG layer over them (`Kit.wires`). HTML
text wraps and reflows on a narrow screen. SVG text does neither, which was
the largest source of rework on the first page built this way. Use `Kit.svg`
only for a drawing with no boxes of text, such as a chart.

Text from a row goes through `Kit.md`, which turns `` `backticks` `` into code
and escapes the rest. A real message that holds a backtick of its own goes in
double backticks, so that it can be shown as the tool prints it.

`Kit.lanes` writes the drawing's `aria-label` from its rows. For a drawing you
build by hand, write the label from the rows too, in one or two sentences.

## Kinds of figure

Each has been built once and worked. Pick by the shape of the facts.

| Kind | Fits when | Rows it needs | Built with |
|---|---|---|---|
| Steps in lanes | Work moves between processes, machines or people over time. Usually the top figure. | `lanes`, `steps` (each with its lane and the caption's answers), `things` it reads or writes, `edges` | `Kit.lanes`, `Kit.stepper` |
| Graph stepped through | Things depend on each other and the order is worked out, not written. | Nodes with a row and column you choose, the edges, and for each node what it is given and from where | Boxes in a CSS grid, `Kit.wires`, `Kit.stepper`; show the declaring code beside it in `.src` boxes with the shared name in `<mark>` |
| Presets | One mechanism behaves differently in a handful of everyday situations. | One row per situation: the command or call, and what answers each part | `.seg` or `.chips` buttons with `Kit.press`, redrawing a small grid |
| Tree with marks | The reader needs to know which file to open. | One row per path: what it holds and where it comes from; one row per task: the paths it touches | A list, with task chips that highlight lines |
| States | A thing moves between a few named states. | The states, the moves, what causes each | Boxes and `Kit.wires` |
| Effect matrix | Many commands or endpoints, a few kinds of effect. | One row per command: which effects always, which with some options, its syntax | A table of dots; selecting a row shows its syntax |
| Ladder | Several levels of check, each reaching further. | One row per check: what it runs on, what it proves, what it does not prove, when it runs | A table with `.cards` |
| Error gallery | The system refuses mistakes with good messages. | One row per mistake: the offending line and the exact message | Chips, a `.src` box, and the message in `.say` with `data-role="bad"` |
| Worked example with controls | A rule is easier to see by changing its inputs. | A fixture small enough to follow by hand, and the rule | Sliders or toggles that recompute the example |
| Timeline | Waiting and concurrency matter. | Calls with a start and a length | Bars positioned in CSS |

A stepper's caption answers the same questions for every step. That is what
makes a figure worth stepping through: the reader learns the questions once
and compares the answers. The first question gets a wide column and the
others narrow ones, so put the longest answer first and keep the rest under
about 150 characters. The stepper keeps the caption as tall as its tallest
step.

A lanes figure holds about nine steps across. With more, group steps or split
the figure in two. When an arrow would run behind a box, give that edge
`"leave": "v"`, or move the box to another column; `probe.py` reports an arrow
behind a box.

A worked example that recomputes in the page copies the system's rule into
JavaScript. That copy is a claim like any other. Keep it to a few lines, give
it a row that cites the code it mirrors, and check its output against the real
tool for at least two inputs.

When a figure shows two modes, such as serial and parallel, give it a `.seg`
switch and redraw. Do not draw one mode and describe the other.

## Roles and colour

A role is a distinction the reader needs in every figure, such as whose code
runs or where data rests. Choose at most three, plus red for "rejected or
failed". Name them in the THEME block of `page.css` and list the ones the
page uses in the key under the lede; the rail's key is copied from it. Put `data-role="NAME"` on a lane, node, tag or
edge to colour it.

If something would get a colour that is not one of the page's roles, leave it
neutral. Selection, hover and controls are always neutral.

## Phones and keyboards

- `Kit.lanes` turns into a list in step order when it is too narrow for its
  columns, and names each step's lane beside it. Give a lane or step a `where`
  that reads well there, such as "in the parent, from sources".
- Give a wide table the class `cards` and each cell a `data-l` label, or wrap
  it in `.scroll`.
- Anything that responds to a click is a `<button>`, or carries
  `role="button"` and `tabindex="0"` and is wired with `Kit.pickable`.
- A pressed control carries `aria-pressed`. `Kit.press` and `Kit.stepper` set
  it.

## Mistakes already made once

- The bundled Inter is a Latin subset with no arrow glyphs. Draw arrows; do
  not type them.
- A caption that changes height makes the page jump. `Kit.stepper` prevents
  it; a caption you fill by hand needs a `min-height` of its tallest state.
- An `id` used for a control also matched the `<body>`, and a slider read as
  `NaN`. Keep ids unique across the page.
- A colour used for something outside its role (amber on an exit code) reads
  as a claim. Use a neutral `.tag`.
- A highlight drawn as a left border looked like a bracket. Use the outline
  the kit gives a selected node.
- Inline code that cannot wrap pushes a narrow box wider than the screen. The
  kit lets code wrap; do not add `white-space: nowrap` to it.
