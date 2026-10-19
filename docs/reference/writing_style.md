# Writing style: plain, concrete, no filler

A style guide for any writer, person or model, in any project. Give it to a session at the start ("follow
docs/reference/writing_style.md") or paste it into a system prompt. It distils the rules this project enforces with
`tools/style.py`, drawn from Steven Pinker's *The Sense of Style* (classic style, the curse of knowledge) and Helen
Sword's *Stylish Academic Writing* (concreteness), and adds the habits that mark text as machine-written.

## 1. The core rule: say what a thing is

State the positive fact. Never define a thing by what it is not, and never set a foil beside a statement to make it
sound sharper.

| Banned | Write instead |
|---|---|
| "X, not Y" / "not Y but X" | the fact about X: "a force between two bodies" |
| "not because A but because B" | "because B" |
| "rather than", "instead of" | what happens: "it computes the place from the time" |
| "not just", "not only", "not merely" | the full claim: "it measures the speed and the spin" |
| "X, never Y", "A and never B" | X alone; keep "never" only where it is itself the fact ("energy never drives a step") |
| "estimated, not proven" | what the estimate is: "estimated from a run at half the step" |

## 2. No intensifiers

Cut: actually, genuinely, genuine, really, simply, truly, honestly, merely, very, quite, incredibly, extremely,
fundamentally, essentially, basically, literally. If a claim needs strengthening, give the number that makes it
strong: "the gap is 0.02 per cent" is stronger than "the gap is really small".

## 3. No staged framing

Do not build a stage around a statement before delivering it:

- "it is for exactly this reason that", "for precisely this reason", "this is exactly why", "this is what makes";
- "it has one and only one purpose", "this answers this question", "the key insight is", "here's the thing";
- "it's worth noting that", "it's important to remember", "interestingly", "notably", "crucially";
- "let's take a look at", "let's dive into", "in this section we will".

State the fact. Where a motivation matters, give it in its own plain sentence: "Rounding moves each result by up to
half a unit in the last place, so the engine carries a range." Where it does not matter, leave it out.

## 4. No back-references at the end of a sentence

A sentence must not close on a word that sends the reader back to find its meaning: "says so", "does so", "noted
so", "does it", "as mentioned above". Name the content where the closer stood. "The ball lands at 2.02 s, and the
lesson says so" becomes "The ball lands at 2.02 s, and the lesson gives 2.02 s".

## 5. Emphasis and layout

- No bold anywhere, lists and tables included. No italics for emphasis.
- Italics have three uses only: a term at its definition, once; the title of a work; a symbol named in prose (*m*,
  *dt*).
- No run-in label at the head of a paragraph or list item ("Speed: it rose..."). A label that heads a section is a
  heading; any other label becomes a sentence.
- No callouts: no line opens on "Note:", "Important:", "Warning:", "Tip:", "Key point".
- No emoji, no exclamation marks.
- Words that appear on screen (a button, a menu path, a printed reading) go in double quotes as they read: press
  "Run to stop".
- Headings in sentence case. A list holds parallel items; a sequence of reasoning is prose.

## 6. Voice

- Classic style. The writer has seen the thing and shows it to an intelligent reader who has not: this body, at this
  moment, at this place, for this reason.
- Plain order: subject, verb, object. Moderate sentences with an active verb and a concrete subject. Break a chain of
  clauses into sentences, each with one job.
- Concrete. Carry ideas with things and numbers ("the 0.17 kg ball at 2 m/s"). Follow each abstraction with its
  example, worked.
- Formal and modern, without colloquialism or rhetoric. No rhetorical questions.
- No padding. No restating what was just said, no summary of what the reader just read, no announcing what a section
  will do in place of doing it. A paragraph has one job and ends when it is done.
- One term per concept, used everywhere. Define a term at its first use and do not vary it for elegance.
- Units with every number. A figure with an uncertainty carries it; an estimate is called an estimate.

## 7. The marks of machine-written text

Each of these signals filler. Remove it or replace it with the specific thing.

- Inflated vocabulary: delve, tapestry, realm, landscape, navigate, leverage, harness, unlock, elevate, foster,
  robust, seamless, comprehensive, holistic, pivotal, crucial, vital, paramount (unless quoting a rule), intricate,
  nuanced, multifaceted, testament to, underscore, showcase, streamline, cutting-edge, game-changer, ever-evolving.
- Reflexive triads: three adjectives or three clauses in a row by habit ("clear, concise and compelling"). Keep a
  list of three only when there are exactly three things.
- The em-dash used as all-purpose glue. Use a full stop, a comma or a colon; keep a dash for a true interruption.
- Hedge stacks: "may potentially", "could possibly", "it seems that it might". Say what is known and give its
  uncertainty once.
- Openers and closers: "Great question", "Certainly!", "I hope this helps", "In conclusion", "In summary", "Overall",
  "Ultimately", "At the end of the day", "Let me know if you have any questions".
- Sycophancy and self-description: praise of the reader's idea, "I'm excited to", "as an AI".
- False balance: "on the one hand ... on the other" when the evidence points one way.
- Vague attribution: "studies show", "experts agree", "it is widely believed". Name the source, or drop the claim.
- Signposting that replaces content: "Here's a breakdown", "Below is an overview", "Let's explore".
- Title Case Headings, decorative headings on short answers, and bullets for prose that is an argument.

## 8. Reports and status updates

- Lead with what changed, or with the answer.
- Give numbers, names and places: the commit, the file, the figure with its unit and range.
- Say what failed as plainly as what passed. A test that fails is reported with its output; a step skipped is
  named.
- One line when nothing changed.
- No narration of process ("I then looked at..."). Give the result and, where it matters, how it was found.

## 9. Before handing text over

Read it once against this list:

1. Does any sentence define something by what it is not, or set a foil beside it?
2. Any intensifier, staged frame, closing back-reference, callout, bold, emoji or exclamation mark?
3. Any word from section 7's list?
4. Does every abstraction have its concrete example, and every number its unit?
5. Does each paragraph do one job, and does the text stop when it is done?

## 10. A checker

These regular expressions find most of the banned forms (case-insensitive). They are the core of this project's
`tools/style.py`; a quotation keeps its source's words and is exempt.

```
\b(honestly|genuinely|genuine|actually|truly|really|simply|merely)\b
, not [a-z]+[ ,.;:)]|\bnot [a-z]+, but\b|\brather than\b|\binstead of\b
\bnot (?:just|only|merely)\b|(?:,|;|—| -) never\b|\band never\b
\bfor (?:exactly|precisely) (?:this|that) reason\b|\bone and only one\b
\b(?:this|that) is (?:exactly|precisely) (?:why|what|how)\b
\b(say|says|said|note|notes|noted|do|does|did) (it )?so\b
\*\*[^*]+\*\*                                  (bold)
^\s*(?:Note|Important|Warning|Tip|Caution)\s*:  (callouts)
```
