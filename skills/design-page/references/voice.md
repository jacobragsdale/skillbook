# Voice

How the words on a design page read. These rules come from a page whose first
version was rejected as "AI writing that feels fake". The pairs below are
from that page, before and after it was rewritten.

Write plain declarative sentences. Say what the system does, in the order it
does it, with the subject doing the verb. A reader should be able to check any
sentence against the code.

| Do not write | Write | Why |
|---|---|---|
| A heading that is a claim: "The loading graph is declared, so nobody writes an order or a loop" | The name of the thing: "The loading graph" | A heading is a label for the contents rail. The claim belongs in the first paragraph, where it can be supported. |
| A slogan: "A fixture, a replay and a what-if are one mechanism." | What happens: "A run does not have to read every dataset from a database. It can be given layers: folders of files, or saved runs." | A slogan asks to be believed. A description can be checked. |
| A colon that sets up a reveal: "Must pickle: it travels to the workers." | One sentence that states the reason: "It must pickle, because it travels to the workers." | The pause is a performance. A colon that introduces a list or an example is fine. |
| A question as a label: "Why was P1 rejected?" | The task: "See why a portfolio was rejected" | The reader did not ask. Name what the thing does. |
| A compressed fragment: "Headings only, exit 0." | A sentence: "With no differences it prints the heading alone and exits 0." | Fragments read as notes to self. |
| A cause stated as drama: "Bad data stops everything, because deciding without a declared dataset is how a restricted list gets skipped." | The same cause, plainly: "A failed load stops it because deciding without a dataset the model declared could mean deciding without its list of restricted items." | Keep the reason. Drop the flourish. |

Also:

- Leave out asides set off by em dashes. Use a comma, or a second sentence.
- Use the system's own word for each thing, and one word per thing. Take the
  owner's corrections of vocabulary as rules for the whole page.
- State the normal case as the normal case. Leave out a default nobody uses.
- Give a number or a name where one exists: "exit code 4", not "an error
  code".
- Tell the reader how to use a figure in the last sentence of the paragraph
  above it: "Select a step to see what it does."
- Text inside a figure is short labels. Sentences go in the caption panel and
  the paragraph above.

Before handing over, search the page for " — ", for a colon followed by a
short clause, and for "?". Rewrite each aside, reveal and question you find.
A colon that introduces a list or an example stays.
