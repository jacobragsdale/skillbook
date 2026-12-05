"use strict";
/* The figures of index.html. Each one is drawn from a table in facts.js by a helper in kit.js, so a change to the
   system means changing a row there, not a drawing here. */
{
const { $, esc, md } = Kit;

/* 1. the check, in the lane where each step happens */
Kit.lanes($("#checkfig"), FACTS.check);
Kit.stepper($("#check figure"), {
  steps: FACTS.check.steps,
  questions: [["What happens", "what"], ["What it reads", "reads"], ["If it fails", "fail"]],
});

/* 2. the four bases */
$("#bases tbody").innerHTML = FACTS.bases.rows.map(r => `<tr><td data-l="Key"><code>${esc(r.id)}</code></td><td data-l="Means">${md(r.means)}</td><td data-l="Example"><code>${esc(r.example)}</code></td><td data-l="The check">${md(r.checked)}</td></tr>`).join("");

Kit.toc();
Kit.footer($("footer"), FACTS);
}
