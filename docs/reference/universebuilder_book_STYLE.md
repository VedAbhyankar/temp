# The book: style sheet

This sheet fixes how the book is written. It draws on the practice of university-press reference works in the history
of science and on four standard guides: *The Chicago Manual of Style* (the notes-and-bibliography system, which the
book follows), Steven Pinker's *The Sense of Style* (classic style, and the curse of knowledge), Helen Sword's
*Stylish Academic Writing* (concreteness and engagement in scholarly prose), and William Germano's *From Dissertation
to Book* (the throughline, chapter architecture, and the discipline of notes). The project's own rules (`CLAUDE.md`:
word style and sourcing) hold throughout.

## Voice

- **Classic style.** The author has seen something in the texts and shows it to the reader: the passage, what it
  says, why it matters, what follows. The prose is addressed to an intelligent reader who does not yet know the
  matter; every term, name and step the reader needs is given where it is first needed. The test is the curse of
  knowledge: what a specialist would skip, the book explains.
- **Formal and modern.** The register of a university-press monograph: precise, measured, without colloquialism or
  rhetoric. The vocabulary is modern where a modern term fits exactly, and the difference is stated where it does not.
  The authorial "we" is used for walking the reader through a derivation or a reconstruction ("we can now compute
  the second difference"), and nowhere else.
- **Concrete.** Ideas are carried by things: the arrow leaving the bow, the pot in the kiln, the gnomon's shadow at noon,
  the table of twenty-four numbers. Each abstraction is followed by its example.
- **The theology as part of the subject.** Where a text makes a theological claim part of its physics (the Lord's wish
  at creation, the unseen merit that moves the atoms, the uncreated Veda, Brahman as the material cause), the book
  states it in the same exact register as the physics, with the reasons the text gives for it.
- **Sentences** vary in length; most are of moderate length, with active verbs and concrete subjects. A paragraph has
  one job and ends when the job is done.

## Structure

- **The book's throughline** (`PLAN.md`) is present in every chapter: each chapter states, early, what question it
  answers and why it matters to the whole, and closes by stating what it has established.
- **A chapter** opens with a passage, a problem or an event the sources record, posed so that the reader wants the
  answer; then the necessary background, no more; then the body in numbered sections with titles that say what the
  section does; then a short conclusion. A chapter on a subject treats the schools in historical order where the
  history matters, and by position where the argument matters, and says which it is doing.
- **Signposting** is brief and exact: where the chapter is going, where the reader has arrived. It accompanies the content.
- **Cross-references** name the chapter and section ("see Chapter 16, §3").

## Quotations and Sanskrit

The book is a history of science: physics, mathematics, astronomy, chemistry and medicine as the texts state them.
Sanskrit serves the argument and stays out of its way.

- **Passages** are quoted in English, the book's own translation, as a block (`::: passage`) or inline. The original, in
  IAST, goes in the footnote with the source and its locus. Devanāgarī is not used.
- **Terms**: a technical term is given in English, with the Sanskrit in italics in parentheses at its first use in a
  chapter; the glossary carries every term. No word-by-word gloss tables; where a reading turns on a word, the prose
  says so in a sentence.
- **Translations** are the book's own, compared with a published translation, which a footnote names when the two
  differ in sense.
- **Where a source is not openly accessible**, the note gives where it is: the edition, volume and page as a catalogue
  or a scholar on disk records it, and the scholar who reports the passage.

## Mathematics

- Every rule a text states in words is given also as an equation in modern notation, every symbol defined, and worked
  on numbers. Display equations are numbered by chapter where the text refers to them.
- A derivation is given where the reader needs it to follow the argument, and a table of computed values where a
  computation has many steps.
- The modern counterpart of a result is stated with its exact relation to the traditional one.

## Figures and tables

- A figure accompanies every geometric construction, every process in space or time, every argument with more than two
  turns (as an argument map), and the chronology of the people and texts a chapter treats.
- Figures are numbered by chapter, captioned with a full sentence that says what the reader should see, and referred
  to in the text. They are made by scripts in `book/figures/<chapter>/` from the sources' numbers or from the sandbox.
- Tables are used for data, comparisons of positions, and glosses; prose is used for argument.

## Notes, references and the apparatus

- **The notes-and-bibliography system** of *The Chicago Manual of Style*, shortened notes: each citation is a footnote
  at the foot of the page, made by Quarto from the citation key (`[@key, 2.2.6]`); the bibliography at the end gives
  every work in full. Primary texts are cited by their own divisions (book, chapter, verse; page and line of the named
  edition), and studies by page.
- **Discursive footnotes** are kept for what a careful reader needs and the main text does not: a textual variant, a
  different numbering, a point where scholars differ, a technical aside. A note that grows past a short paragraph
  belongs in the text or in an appendix.
- **The glossary** at the end gives every technical term once: the English the book uses, the Sanskrit in Devanāgarī
  and IAST, a definition from the sources, the modern counterpart and the difference, and the chapters where it
  matters. The English terms are a controlled vocabulary: one term per concept, used everywhere in the book, chosen to
  carry into the physics of later periods.
- **The chronology** gives the people and texts with their dates as the sources give them; a contested date appears as
  a range with the positions in a note.
- **The indexes**: passages cited, and a general index.

## Evidence

- Every quotation, date, place and attribution rests on a file in the source library, recorded in the chapter's
  research dossier. A contested matter is presented as contested, with the positions and their sources.
- The book reports what the texts say and what scholars have argued about them; where the book takes a position, it
  says so and gives its reasons.

## Words and forms to avoid

- The word style of `CLAUDE.md`, with every construction it bans: definition by negation and its variants, the foil
  set beside a statement, and the intensifiers.
- No formulaic labels in place of exposition ("Objector:", "Where it stands."): debates are told as the history they
  are, and an argument map carries a long exchange.
- No padding: no restatement for its own sake, no summary of what the reader has just read, no announcement of what
  a section will do in place of doing it.
