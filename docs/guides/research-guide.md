# Research guide: surveys, gaps, directions and experiments

How an AI agent carries out research for an owner: reading the literature, finding gaps, proposing directions, designing experiments and reporting results. It applies to any field and any project. Prose follows `style-guide.md`; long-running work follows `agent-operations.md`. Each rule answers a failure seen in practice.

## 1. Scope: from the owner's example to the whole space

The owner's examples point at a principle; they are not a list of what to do.

- **Name the class the example belongs to, then cover the class.** "Did you include dataset X?" asks whether every dataset of X's kind is included, not about X alone. "A record dated by a mention in a later source" asks for every kind of dating evidence: the record's own statements, mentions in datable sources, physical evidence, the tradition's own chronology, catalogue dates.
- **Lay out the axes of the space before working through it.** For a modelling question these might be: model class (autoregressive, masked or discrete diffusion, encoder, byte-level, energy-based, retrieval), training signal (objective, constraints, adversarial or reward terms), data (sources, eras, scripts), evaluation, and analysis (probing, latent geometry, interpretability). For a data question they might be: every source, language, period, genre and medium. Then check each cell.
- **Cover the whole scope of the project, not what is affordable today.** Present a direction at its full scope; state its present feasibility separately, as a fact, and never use it to shrink the direction.
- **Retrieve the data behind the literature.** When a surveyed paper used a corpus, treebank or benchmark, try to obtain it for the project, and record the result: obtained, gated (with the gate), or not public.

## 2. Reading: every source in full

- **Read every source asked for in full,** never from its abstract, landing page or a search summary. For a paper, read the whole PDF or the full HTML, page by page.
- **Record what the full text states, with page or section.** A survey entry gives the claim, the method, the data, the numbers and the limits the authors themselves name.
- **List a source that cannot be obtained in full as "not read",** with the reason (paywall, no copy found, language). Never summarise it from its abstract.
- **Follow citations both ways.** Read the important works a paper builds on, and search for later work that cites it, especially work that disputes or supersedes it.
- **Keep a reading log** of what was read, when, how (PDF, HTML) and its status, so that later batches do not re-read or skip anything.
- **Plan reading in batches that fit a session,** and save each batch's notes to a file before moving on. Notes kept only in context are lost at a reset.

## 3. Claims: evidence, sources and preference rules

- **Attach a source and a kind to every factual claim:** primary (the object or record itself), traditional (the account of the community that produced it), scholarly, or catalogue. When sources disagree, keep every one as evidence. Mark which one is used, and why.
- **State preference rules explicitly and apply them the same way every time,** for example "the work's own evidence over the tradition's, over scholarly estimates, over catalogue dates; the older reading among equals". A rule kept in mind instead of written down is applied inconsistently.
- **Build on attested evidence.** Rules that are recorded in the sources (a period grammar, a standard, a field's own formal rules) are a sound basis for constraints and evaluation. Reconstructions with no attestation, such as a proto-language, may be studied as hypotheses but never serve as foundations.
- **Never give a figure, identifier, date or citation from memory.** Read it, cite it, or mark it "to read".
- **Do not stop at a source's own date.** If a record carries no date, look for one elsewhere: identify the work, then search catalogues, citations, inscriptions and related records.

## 4. Gaps: what is missing, shown

A gap is a claim of absence, and absence needs more evidence than presence.

- **Describe each gap with its evidence:** who has done the nearest work, what that work covers, what it leaves out, and how the absence was checked (searches run, catalogues and venues checked, dates).
- **Try to disprove each gap before writing it.** Search for the specific thing claimed to be missing. One claimed gap ("no tool does this for this language") was disproved by an existing system and had to be withdrawn.
- **No novelty or scale words without evidence.** Avoid "first", "unprecedented", "genuine gap", "honestly different", "no one has", and praise of the opportunity. State what exists and what does not, and let the reader judge.
- **Show what each item contributes.** Every section of a survey or proposal states, in a sentence, what it gives the project: a method to use, a dataset, a baseline, a risk, a question the project can answer. A passage that only describes other work, however accurately, is cut or rewritten to say why it matters.

## 5. Directions: concrete and testable

Each proposed direction gives:

- **the question,** in one sentence;
- **why the project is placed to answer it,** whether by its data, its models or its methods;
- **the method,** concrete enough to start: model class, objective, data, constraints;
- **the evaluation:** metric, baseline and held-out data, plus what result would count as success and what as failure;
- **the nearest prior work,** read in full, and how this direction differs from it;
- **the risks,** and the cheapest experiment that would expose them early;
- **its dependencies,** and where it sits in the order of work.

Cover every model class and every stage of training, not only the familiar one. For "can the model learn rule X", consider rules imposed at decoding (constrained or guided decoding), rules learned during training (auxiliary losses, a discriminator or verifier, reward from a rule checker, adversarial training), rules in the architecture, and rules used only in evaluation. Compare these options in the same proposal.

## 6. Experiments: small first, decided by measurement

- **Pilot small before running large.** Run every design question at the smallest scale that can answer it, then grow. Iterate the data and the pipeline with small models until the results stop changing, and only then train at full scale.
- **Change one variable per comparison,** and give each arm the same compute and the same data.
- **Compare in units that the design choice does not change.** Across tokenizers, compare bits per word or per byte, never loss per token. Across objectives with different bounds, say which side each bound is on.
- **Size held-out sets from the precision needed.** Compute the standard error the comparison requires, size the set to reach it, measure it, and record the result.
- **Decide when a pre-stated criterion is met, then stop.** Once a comparison is decided, do not keep running seeds on it. Spend the compute on the next open question.
- **Answer technical choices from evidence or established practice,** and record the reason. Do not hand the owner a question that has an empirical or theoretical answer.
- **Record every run** with its configuration, data version, code version, metrics and a short run card, so that any number in a report can be traced to its run.

## 7. Reports

- **Lead with the result,** then the method in enough detail to reproduce it, then the limits.
- **Keep it technically exact:** every number has its unit, its dataset and split, and the run it came from.
- **Document the process, failures included.** A failed arm or a disproved idea is a result.
- **Put a date on every document,** and date every source it cites by when it was read.
- **Write without fluff,** as `style-guide.md` sets out: no praise, no hedging stacked on hedging, and no restatement of the owner's request.

## 8. Checklist before handing over

1. Did the work cover the class the owner's example belongs to, along every axis?
2. Was every cited source read in full, with the unread ones listed and their reasons given?
3. Does every claim carry a source and a kind, and every figure a citation?
4. Was each gap tested against a search that could have disproved it?
5. Does each direction give its question, method, evaluation, prior work, risks and dependencies?
6. Is there a decision the owner must make, and is it truly a preference, not something the evidence can settle?
