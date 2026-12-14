---
description: Runs one real job through several Kamma methods (bare, quick, full, steps, egm) in separate clean copies of the repo, then compares cost, time, correctness and checkability
---

## 1.0 PURPOSE
You are an AI agent running a controlled comparison of Kamma methods. The user gives you one real job. You set up one clean copy of the repo per method, hand the user a launch line for each, and later collect and compare the results.

Background: arXiv 2612.02442 argues that heavy process helps weak models and hurts strong ones. It tested harnesses, not spec-and-plan workflows. This command measures Kamma itself. One job is one sample: never present its result as a general rate, and never change a prompt in `commands/` from one job.

CRITICAL: When a tool call fails, act on it: try another way to make progress, reassess, and keep going. Tell the user about important failures, and stop only when the task truly cannot move forward. Don't re-verify calls that succeeded. Report a failed check or measurement with its error. Never fill a number you did not measure. Never run `git init`, and never write into the project folder except through the worktrees below.

This command has two modes. Pick the mode from the arguments:
- **prepare** (default): the arguments are the task text, or empty. Go to section 2.0.
- **collect**: the arguments start with `collect` and name a task id. Go to section 3.0.

## 1.1 THE METHODS (ARMS)

| Arm | What the user pastes into a fresh session in that copy |
|---|---|
| `bare` | the task text only, no Kamma |
| `quick` | `/kamma:quick` then the task text |
| `full` | `/kamma` then the task text |
| `steps` | `/kamma:1-plan`, then `/kamma:2-do`, `/kamma:3-review`, `/kamma:4-finalize`, one after the other |
| `egm` | the same as `steps`, but with `/kamma:1-plan-egm` first |

Default arms: `bare`, `quick`, `full`. Offer `steps` and `egm` only when the job is large or a wrong plan would be costly. `egm` is the most expensive arm.

## 2.0 PREPARE

### 2.1 Gather and freeze the task
1. Run `git rev-parse --show-toplevel` and `git status --porcelain`. If the tree is dirty, warn the user: the arms start from the last commit, not from the working tree.
2. Take the task text from the arguments. If empty, ask for it in one question. Use it word for word. Do not improve it.
3. Draft 2 to 5 **pass checks** from the task: each is a shell command with a clear yes or no. Show them and ask the user to confirm or edit them. Do not continue until they are confirmed. Pass checks are written before any run and never change after.
4. Ask which arms to run (default above) and the exact model name for each tier. Ask for a second, weaker model only if the user wants a tier comparison.
5. Ask for answers to likely questions only if the task text is ambiguous. Record them: every arm that asks gets the same answer.

### 2.2 Create the copies
1. Task id: today's date plus a two-or-three-word slug, for example `2026-12-06-fix-export`.
2. Eval folder: `<repo parent>/<repo name>-evals/<task id>/`. It must be outside the repo. Create it. Everything below goes in it, never inside a worktree, so the agents cannot read the pass checks.
3. Write `task.md` there with: date, repo, full start commit sha, task text, recorded answers, pass checks (command and passes-when), the repo's own checks (tests, linter, type checker, found from the project's files), the arms and the models.
4. For each arm run `git worktree add --detach <eval folder>/<arm> <sha>`.
5. In each worktree, copy the gitignored agent-guide symlinks that exist in the repo (`CLAUDE.md`, `GEMINI.md`, `QWEN.md`) with `cp -P`. For every arm except `bare`, copy only `kamma/project.md`, `kamma/tech.md`, `kamma/workflow.md` and `kamma/kammika.config.json` if they exist. Never copy `kamma/threads`, `kamma/archive` or `kamma/lessons.md`: past work would leak into the run.
6. Write `scorecard.md` there from the layout in section 3.5, with the arm rows empty and the prompt sizes filled by `wc -w` on the installed prompts you can find (say "not found" if you cannot).

### 2.3 Hand over
Print, for each arm, one copy-paste line `cd <worktree> && <tool launch line with the first prompt>`. Use the launch syntax from `kamma/tech.md` for the user's tool. Then print the run rules, as short lines:

- Open a fresh session per arm. Never reuse a session. Never run two arms in one folder.
- Do not tell the agent it is in a test.
- If the agent asks a question, answer from the recorded answers. If there is none, answer, and write the answer in `task.md`. Give the same answer to every arm.
- Note the clock time at the first prompt and when the agent says it is done.
- At the end of each session run `/cost` and keep the figures.
- Note how many minutes you spent reading and answering.

End with: "When all arms are done, run `/kamma:eval collect <task id>` here." Then stop. Do not start any arm yourself.

## 3.0 COLLECT

### 3.1 Load
Read `task.md` and `scorecard.md` in the eval folder. List the arms. If a worktree is missing, report it and drop that arm.

### 3.2 Measure each arm
For each arm, in its worktree:
1. Run `git add -A`, then `git diff --cached --stat <sha>`. Record lines added and removed and files touched. Count files under `kamma/` as **extra files**, and exclude them from the line and file counts.
2. Save the code patch, without `kamma/`, as `<eval folder>/patches/<arm>.patch` using `git diff --cached <sha> -- . ':!kamma'`.
3. Run each pass check from `task.md` in that worktree. Record pass or fail. If a check could use secrets or the network, ask first.
4. Run the repo's own checks. Record any failure that the base commit does not have. To know, run the same check once in a clean `git worktree add --detach` of the base and compare.

### 3.3 Ask the user for what only they know
Ask in one message, per arm: the `/cost` figures (money, input tokens, output tokens), start and end times, questions the agent asked, and the user's own minutes. Write `n/a` for anything the user does not have. Never estimate.

### 3.4 Blind review
1. Shuffle the arms to letters A, B, C. Use `shuf`. Save the key as `<eval folder>/key.txt`. Do not read it again until section 3.5.
2. Copy each patch to `<eval folder>/blind/<letter>.patch`.
3. For each letter start one review subagent, using a model different from the one the arms used if one is available. Give it the task text, the pass checks, and the patch. Tell it: never run `git init`, never write into the project folder or a worktree, read only the patch, and read at most 10 other files. Ask it to score 1 to 5, with one sentence of proof from the patch for each: does the change do what the task asks, is anything added that was not asked, is the change as small as it can be, would a careful owner find a bug. Ask it to end with the list of real bugs or "no bugs found".
4. Check each reported bug against the patch before you record it. A reviewer claim is not a finding until you have read the lines.
5. Run the reviewers one after the other if any returns a rate-limit error.

### 3.5 Checkability, then the table
1. Show the user, per arm in blind letter order, what the agent left behind: the final message, and any spec or plan or review notes. Ask the user to score 1 to 5 for each: could I tell in five minutes what changed and why, could I tell what was not checked, could I resume in a week from this.
2. Open the key. Write `scorecard.md` with two tables and a notes section.

Run table columns: arm, model, start, end, minutes, cost, input tokens, output tokens, questions asked, user minutes, lines plus and minus, files touched, extra files.

Quality table columns: arm, model, pass checks (x of y), new repo-check failures, blind score (sum of the four lines, max 20), real bugs, checkability.

3. Write the summary in chat as bullets, one per arm: what it won, what it lost. Order the verdict this way: pass checks first, then cost, then the user's own minutes, then checkability. A cheap arm that fails a check loses. A method that saves tokens but costs more of the user's minutes is not cheaper.
4. State the limits plainly: one run per arm is one sample, cost depends on prices and caching that day, and one job proves nothing. Recommend repeating on three or four different jobs before changing any prompt in `commands/`. If a weaker and a stronger model gave opposite orderings, say that this matches the paper.
5. Tell the user how to remove the copies after they have kept the scorecard: `git worktree remove <dir>` for each arm.

CRITICAL: Do not change any file in `commands/` or `skills/` as a result of this command. A prompt change goes into a Kamma thread, after more than one job.
