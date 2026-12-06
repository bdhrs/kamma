# Kamma eval: one job, several methods

Purpose: run the same real piece of work through several methods. Compare cost, time, quality, and how well you can check the result. This is a test of the method, not of the model.

Origin: arXiv 2612.02442 ("Freehand") argues that heavy process helps weak models and hurts strong ones. It tested harnesses, not spec-and-plan workflows. This eval fills that gap for Kamma. Nothing in the paper has been reproduced here.

## How to run it

Use the command. It does the setup and the comparison, and it carries this protocol.

1. In the repo that holds the job, run `/kamma:eval <task text>`. It freezes the task and the pass checks, makes one clean copy of the repo per method, and prints a launch line for each.
2. Run each arm in a fresh session.
3. Run `/kamma:eval collect <task id>`. It measures each result, runs the pass checks, runs the blind review, and writes the score sheet.

The command file in `commands/` is the source of truth for the steps. This file explains the reasons. If the two disagree, the command wins.

The sections below describe the same protocol in full.

## The methods (arms)

Each arm gets the same task text and the same start commit. Only the method line changes.

| Arm | What it is | Method line to paste after the task text |
|---|---|---|
| `bare` | No Kamma. One plain prompt. | (nothing) |
| `quick` | One run, no spec or plan files. | `/kamma:quick` followed by the task text |
| `full` | One run, spec and plan files, review, finalize. | `/kamma` followed by the task text |
| `steps` | The separate steps by hand, in order. | `/kamma:1-plan`, then `2-do`, `3-review`, `4-finalize` |
| `egm` | Same as `steps`, but planning uses fresh stress-test reviewers. | `/kamma:1-plan-egm`, then `2-do`, `3-review`, `4-finalize` |

Run `bare` and `quick` on every job. They are the cheap end. Add the others only if the job is big enough to justify the cost. `egm` is the most expensive arm, so run it only on a job where a wrong plan would hurt.

## Model tiers

The paper's central claim depends on model strength. Run the arms on two models if you can afford it.

- Strong tier: your best model.
- Weaker tier: a cheaper model from the same family.

Name the exact model in every scorecard row. Do not mix models inside one arm.

## Rules that keep the test fair

1. Pick the job before you read this section again. Use a real job, with a clear end state, that you can check by running something. Avoid jobs that depend on taste.
2. Freeze the task text and the pass checks first. Write the pass checks before any run. Never change them after you see a result.
3. Start every arm from the same commit, in its own worktree. Never run two arms in one folder.
4. Start a fresh session for every arm. An old session carries memory that the other arms do not have.
5. Do not tell the agent it is in a test. Do not tell it about the other arms.
6. Give the agent the task text exactly as frozen. If it asks you a question, answer from the frozen text first. If the text has no answer, give the answer and write it in the scorecard notes. Give the same answer to every arm that asks.
7. Run `/cost` at the end of each session and copy the figures. Note start and end clock times yourself.
8. Run each arm once. If one result looks odd, run that arm a second time. One run per arm is a single sample. Do not quote a rate from it.

## What to record (per run)

Machine numbers:

- Money cost, input tokens, output tokens (from `/cost`).
- Wall-clock minutes from first prompt to the agent saying it is done.
- Number of questions the agent asked you.
- Your own minutes of attention: time spent reading, answering, approving.
- Lines added and removed, and files touched (from `git diff --stat` against the start commit).
- Number of extra files written outside the code (spec, plan, review notes).

Quality, in this order:

1. Pass checks: how many of the frozen checks pass. Run them yourself on each result, the same way.
2. Hidden regressions: run the repo's own checks (tests, linter, type checker). Record any new failure.
3. Blind review score, below.
4. Checkability score, below. This is the one the paper does not measure.

## Blind review

Goal: judge the diffs without knowing which arm made which.

1. In each worktree, save the diff: `git diff <start commit> > diff-<arm>.patch`.
2. Rename the files to `A.patch`, `B.patch`, and so on. Keep the key in a separate file. Do not look at it until scoring ends.
3. Give each patch to a reviewer model that is not the model used in the arms. Give it the frozen task text and the pass checks. Use the prompt below.
4. Record the scores. Then open the key.

Reviewer prompt:

```
You review one code change. You get the task text, the acceptance checks, and a patch.
Do not run git. Do not write into the project folder.
Score 1 to 5 on each line, with one sentence of proof from the patch for each:
 - Does the change do what the task asks?
 - Is anything added that the task did not ask for?
 - Is the change as small as it can be?
 - Would a careful owner find a bug in it?
End with the list of real bugs, or the words "no bugs found".
```

## Checkability score (you fill it in)

Answer after you have read each arm's output, still blind if possible. Score 1 to 5.

- Could you tell, in five minutes, what the agent changed and why?
- Could you tell what it did not do or did not check?
- If you came back in a week, could you resume from what it left behind?

The low-process arms may lose here and still win on cost. The scorecard shows both, so you can decide.

## Reading the result

- Compare each arm to `bare`. The question is what the extra process bought and what it cost.
- Look at pass checks first, then cost, then checkability. A cheap arm that fails a check loses.
- Count the gap in your attention minutes. A method that saves tokens but needs more of your time is not cheaper.
- If the strong and weak tier give opposite orderings, that matches the paper. Write that down.
- One job proves nothing. Repeat on three or four different jobs before you change a prompt in `commands/`.

## Limits to remember

- One run per arm is a single sample. Model output varies between runs.
- Cost figures depend on prices and caching on the day of the run.
- The agent can see the files in its folder. Keep pass checks outside the worktrees.
- Arms that write spec and plan files add words to the context. That is part of what you are measuring.
- The quick prompt is about 3,900 words long. The full prompt is about 4,800. Neither is light. Record the size of each prompt in the scorecard header, so a later prompt change is visible.

## After the runs

1. Read the summary the command prints. Keep the score sheet from the eval folder.
2. Write three lines: what each method won, what it lost, which job type you would use it for.
3. Only then decide whether any prompt in `commands/` should change. Put the decision in a kamma thread, not here.
4. Delete the worktrees with `git worktree remove <dir>` after you have saved the patches and the score sheet.
