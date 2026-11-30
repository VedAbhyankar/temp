# Agent operations: running long work cheaply and safely

How an AI agent runs long work so that tokens, memory and the owner's attention go only where they change the outcome. It applies to any repository. The project's own rules file names the local paths: the scripts folder, the logs folder, the memory guard, the check command and the status list. Where this guide and the project's rules differ, the project's rules win. Each rule comes from a failure seen in practice, and the failure is named where it explains the rule.

## 1. Tokens: the agent turn is the expensive resource

Every turn re-reads the whole conversation, so the cost of a turn grows with the session. Work that needs no judgement does not belong in a turn.

- **Detach anything that runs longer than a minute.** Write it as a script in the project's scripts folder, start it detached with its output going to a log file (`nohup <script> > <log> 2>&1 & disown`, with a keep-awake wrapper such as `caffeinate -i` on macOS), and end the turn. The script runs at no token cost.
- **Chain steps in the script, not across turns.** A script that runs every stage of a pipeline in order costs one turn to start. The same stages started one per turn cost a turn of context each.
- **Wait with one blocking watcher; never poll.** Use a background shell loop that ends when the job ends and then prints the outcome, for example `while pgrep -f "[r]un-x.sh" >/dev/null; do sleep 60; done; <print outcome>`. It wakes the agent once. Do not check a log every few minutes to see how the job is going.
- **A watcher prints only what the next decision needs:** step headers, guard lines, errors and the output listing. Filter with `grep -E` and cut long lines; never print a whole log.
- **Read narrowly.** Find the function with a search, then read that range. Do not read a whole file to change three lines, and do not re-read a file you have just edited.
- **Batch independent tool calls in one message.**
- **Run one agent at a time, and resume agents rather than restart them.** A resumed agent keeps its context; a new one rebuilds it from nothing. Start the next agent once the previous one has reported. Choose the agent whose output feeds the critical path.
- **Do small jobs yourself.** Filling a table from a cited page, fixing a test or writing a 20-line script costs less inline than briefing an agent and reviewing its work.
- **Keep status short.** Give a table of task, state and ETA, and name the decision the owner has to make, if there is one.
- **When the owner asks for a run, start it now,** in parallel with other work where resources allow, rather than queueing it behind unrelated runs.

## 2. Memory: one heavy step at a time, measured

One run once took a machine past 100 GB of swap and hung it.

- **Wrap every command that may pass about 2 GB in a memory guard.** The guard is a shell function that takes a lock, starts the command, polls the resident memory of the whole process tree every few seconds, and kills the tree above a cap. The rule binds sub-agents' scratch runs too.
- **Give each kind of work its own lock class,** for example the main pipeline, agents' scratch runs, training and experiments. Unrelated work then cannot block itself. Read the class when the guard is called, not when its file is loaded: one class read too early let a training queue block the data pipeline.
- **Add up the caps of everything that runs at once.** Keep the total well under physical memory, with room left for the system and the editor.
- **Treat a step killed at its cap as a defect, not as a reason to raise the cap.** Profile it first: a scratch script that runs the step batch by batch and prints time, resident memory and peak memory per batch shows which input causes the spike. In one case the spike came from a 12 GB table being decoded whole for every batch, not from the batch size that had been blamed first.
- **Make data code stream.** Read columnar files by row group or in batches. Filter keys in the columnar library before converting rows to native objects. Skip row groups whose min/max statistics cannot hold a wanted key. Cache readers of inputs that never change. Write output as you go. A design that holds a whole corpus in memory is a bug.

- **Run every gate through the machine-wide queue:** `python tools/queue_run.py -- <command>` for compare_runs, a test suite, language_coverage or a film. It holds one of three slots shared by every worktree and waits for a free one. On 2026-11-30 ten agents ran their gates together and the load average reached 190 on ten cores. The base of a compare_runs gate comes from `python tools/base_snapshot.py <ref>`, which prints the path of the ref's snapshot, made once per commit and shared: `python tools/compare_runs.py --against $(python tools/base_snapshot.py origin/<base>)`.

## 3. Scripts that survive restarts

- **Idempotent:** each step records itself in a done file, or checks for its own output (a run card, a manifest), and is skipped when that exists.
- **Retried:** each step gets two or three attempts with a pause between them. A step that fails every attempt stops the script with a clear log line.
- **Ordered by condition, not by time:** wait for the thing actually needed, such as a line in a done file. Do not wait only for "process X is not running": a stale process-name pattern once held a pipeline for 70 minutes.
- **`pgrep -f` matches its own caller.** Write the pattern as `"[r]un-x.sh"` so that the watcher's own command line does not match it.
- **Pipes hide exit codes.** `cmd | tail -1 && git commit` commits even when `cmd` failed. Capture the code instead: `cmd > log 2>&1; rc=$?`.
- **macOS has no `timeout` command.** Put the time limit inside the script, or use a background loop that kills the process.
- **Every script is listed in one index file** with a one-line description. A superseded script moves to a history section. No two scripts do the same job.

## 4. After a crash, power loss or session reset

Take stock before starting anything, then restart one thing at a time.

1. Check uptime, the battery and power state, and the running processes.
2. Read the last lines of each log and every done file.
3. Find stale locks. Their process IDs died with the machine; remove them only when no live job holds them.
4. Find half-written outputs. A staging folder is not a snapshot, so remove it. A run folder with no checkpoint cannot resume, so move it aside with a dated suffix rather than deleting it.
5. Check any database that was being written at the moment of the crash for corruption (for SQLite, `PRAGMA quick_check`). If it is corrupt, copy it aside, recover it into a new file, compare row counts, and swap the new file in.
6. Resume training from its latest checkpoint. A resume error is a bug to fix (one was random-number state loaded onto the GPU instead of the CPU), not a reason to start again from step 0.
7. Restart jobs in priority order with a short pause between starts, and confirm that each one gets past its first step.
8. Restart every job that was running before the crash, not only the ones in view. Check the status list for every job marked running.

## 5. Verify, then claim

- **Measure when the number decides something:** memory per batch, time per batch, how many items an algorithm changed. Give each ETA as a calculation from the live speed (work left divided by rate) and state its assumptions.
- **Re-check your own reasoning about ETAs.** Two runs sharing one resource finish at about the same time if they have similar amounts of work left, so "the other one speeds up when the first ends" only matters when one ends early.
- **Run the project's check command before every commit.** Commit small: one fix per commit, with the measured before and after in the message.
- **Treat an agent's report as a claim.** Check its numbers against the data before merging, and look for the pattern behind them. A pass that changed 24 of 2.3 million records pointed to where the real problem sat.
- **Never give a figure from memory.** Read it from a source and cite it where it is used, or mark it "to read".

## 6. The owner's authority

- **Never pause, stop or reorder the owner's running jobs on your own.** Propose the change with its trade-off ("run A finishes 2.5 hours sooner, run B 30 minutes later") and act when the owner agrees.
- **Standing decisions in the project's rules stay decided.** Do not reopen them.
- **Decide technical questions yourself,** from evidence or established practice: sample sizes, batch sizes, caps, splits. Ask the owner only about preferences and policy.
- **Treat the owner's examples as instances of a class,** and cover the whole class (see `research-guide.md`, section 1).

## 7. Checklist for a new task

1. Does it need judgement? If not, write a script, detach it and add a watcher.
2. May it pass 2 GB? Wrap it in the guard with the right class, and add up the caps of everything running.
3. Is it safe to restart? Give it done records and retries.
4. Is it registered? Add it to the script index and the status list.
5. When it reports, verify the result, commit, and send a short status: what finished, what runs now with ETAs, and what comes next.
