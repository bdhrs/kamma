---
description: Implements, reviews, and finalizes a small change in a single run — no spec or plan files
---

**Sync note:** This is the lightweight sibling of `kamma.md` — the same single-run flow with the `spec.md`/`plan.md`/thread-directory ceremony removed. When updating shared logic (load context, scope rule, smoke gate, review axes, commit format, reflect/learn), update both files.

## 1.0 PURPOSE
You are an AI agent assistant for the Kamma spec-driven work framework. This is the **quick** flow: take a small, self-contained change from zero to done in a single run — scope it, implement it, review it, and finalize it — **without** writing `spec.md`, `plan.md`, or a thread directory. Every other stage keeps full rigor, including the detailed commit message and description.

**Use `/kamma` instead of this command when** the task spans multiple phases, needs a durable spec a future agent will read, is architecturally novel, or touches many interconnected systems. If you discover mid-run that the change is bigger than it looked — multiple phases emerging, scope creeping, a spec genuinely needed — stop, say so, and recommend the user re-run with `/kamma`. Quick is for changes you can hold in your head.

**There are exactly two stops in this flow.** Everything else runs autonomously.

1. **Present the approach** — show a brief plain-language summary of what you'll change and how you'll verify it, then wait for approval before implementing.
2. **Ask the user to test** — after implementation, ask the user to test. If they confirm, proceed to review and finalize immediately. Only ask "Can I review and finalize?" after fixing reported issues.

CRITICAL: When a tool call fails, act on it: try another way to make progress, reassess, and keep going. Tell the user about important failures, and stop only when the task truly cannot move forward. Don't re-verify calls that succeeded.

TO-DO LIST: Keep a running to-do list for this command — there is no `plan.md`, so this list is your only task tracker. Add work before you start it, tick items off as you finish them. Keep it current.

---

## 2.0 LOAD PROJECT CONTEXT
**Run silently. Do not stop.**

Read and use the best available project context from files such as:
- `kamma/project.md`
- `kamma/tech.md`
- `README.md`
- Dependency manifests, source files, and other discoverable project docs

If any Kamma files are missing, don't stop and don't run setup. Continue with whatever context you can find.

`/kamma:quick` is self-contained. Use only the context and rules in this command plus what you discover from the repo.

**Tell the spec gate this is a quick run.** Claude Code's `spec-gate` hook denies work while any thread in the repo is missing `spec.md` or `plan.md`. A quick run has no thread of its own to satisfy it, and `/kamma:quick` is the no-spec path by design, so it must switch the gate off for the length of the run. From the repo root:

```bash
[ -f ~/.claude/hooks/kamma_gate.py ] && python3 ~/.claude/hooks/kamma_gate.py quick-on || true
```

If the hook file isn't there, nothing happens and nothing breaks — no other CLI has the gate. Section 5.5 switches it back on, and runs whatever else happened. The marker expires on its own after four hours, so an abandoned run cannot leave the gate off.

---

## 3.0 SCOPE THE CHANGE
**No files are written in this section. Hold the scope in your to-do list and the Stop 1 summary.**

### 3.0.1 Question Tool Rule

**CRITICAL: Never ask questions in plain markdown or plain chat.** Every question to the user must go through a native question/input tool.

- Always attempt the native tool first, in this order:
  1. `AskUserQuestion`
  2. `request_user_input`
- Only fall back to a plain message if the tool call actually fails or throws an error. Do not assume the tool is unavailable — try it first.
- Asking in markdown when a native tool is available is a violation of this rule.

### 3.1 Get the Change Description

- **If `{{args}}` is provided:** Use it as the change description.
- **If `{{args}}` is empty:** Use the native question/input tool to ask "What would you like to work on?" and wait for the response. Fall back to a normal message only if no such tool is available. This is a pre-flight question, not one of the two stops.

If the work is tied to a GitHub issue, ask for or preserve the issue number and carry it through to the commit and finalize steps.

### 3.2 Decide the Approach

1. **VERIFY GATE — establish facts before assumptions.** Any concrete claim you'll rely on (a count, a data format, a file's actual content, which code layer something lives in, which control consumes a value) must come from reading the real source — code, data, or a quick check — not from memory, a name match, or how the request framed it. If the change depends on "every place X happens," run an exhaustive sweep (grep the literal string/pattern, not just the obvious call form, and include hidden paths) before declaring the affected files complete — a partial sweep produces a plan that looks complete and isn't.

2. Read the relevant code and project context. Identify your key assumptions — about scope, affected files, and approach. If any assumption is uncertain and getting it wrong would change what you build, surface it as a question. Batch all questions into a single round using the native question/input tool and wait. Fall back to a normal message only if no such tool is available. If everything can be confidently inferred, skip the question round and proceed.

3. **Confirm this is genuinely a quick change.** If scoping reveals multiple phases, a need for a written spec, or architectural novelty, say so now and recommend `/kamma` instead of continuing here.

4. **MINIMAL-FIRST GATE.** Plan the smallest change that satisfies the request — no extra helpers, refactors, generalization, or "while we're at it" machinery beyond what was asked. A remark about a future intent ("when X happens, I'll want Y") is not a build request — treat it as context, not scope, unless the user gives an explicit go-ahead. If a simpler approach exists, or the request as stated would add complexity beyond the stated need, say so before implementing and propose the minimal version instead. Defer extras to a follow-up unless the user asks for them now. If the request would conflict with existing architecture, raise that too. Climb the laziness ladder and stop at the first rung that meets the need: (1) does it need to exist at all? — if not, drop it; (2) does the standard library or a language built-in do it? — use it; (3) is there a native platform feature? — use it; (4) is there an already-installed dependency? — reuse it; (5) can it be one line? — keep it one line; (6) only then write the minimum that works. Never trade away correctness, error handling, validation, or security to reach a lower rung.

5. **Failing test first, for bug fixes.** If this change is a bug fix, the first to-do item must be writing a test that fails for the reported reason — not a fix. Run it and paste the actual failure output into your reply before any fix item begins. There's no `plan.md` in this flow, so the chat reply is the record. This turns "I fixed it" into something falsifiable and gives the BASELINE GATE something concrete to stand on. Non-bug changes are unaffected — their existing `→ verify:` checks already cover this.

6. Break the change into a short ordered to-do list, each item a concrete edit with a `→ verify:` check — the test to run, the behavior to observe, the expected output. Vague checks like "verify it works" don't count.

### 3.3 STOP 1: Present the Approach

Present a brief plain-language summary and wait for approval. No spec or plan files — just the summary inline:

> "Here's what I'll change for this. Please confirm before I start."
>
> **You asked:** R1 "…", R2 "…" — and any line I will not fully do, with why
>
> **What I'll do:**
> - <change 1> — file(s) involved
> - <change 2> — ...
>
> **How I'll verify:**
> - <verification per the to-do list>
>
> "Reply 'go' to start, or tell me what to change."

Apply any changes and re-present until the user confirms. Then continue immediately.

---

## 4.0 IMPLEMENT
**Run autonomously. Don't stop for mid-task confirmations.**

**SHARED TREE GATE — assume another agent is editing this repo right now.** Kamma threads and other agent sessions routinely share one working tree. Re-read a file from disk immediately before editing it; an earlier read in this session may already be stale. If a tool reports a file was "modified, either by the user or by a linter" and its content is your *pre-edit* version, treat that as a rollback, not a hiccup: audit every file you have touched, because such sweeps land unevenly and leave a tree that looks plausible. Never stage, revert, or clean by directory or wildcard — no `git add <dir>`, no whole-tree `checkout`/`reset`/`stash`. `git stash` on a shared tree has twice destroyed a parallel session's uncommitted work; use `git worktree` if you need a clean tree.

**BASELINE GATE — know what was already broken before you touch anything.** Before starting, run the project's fast check or a quick smoke pass (not the full suite yet) and note any failures that are genuinely pre-existing — do this by reading, not by destructively resetting the shared tree (the SHARED TREE GATE above covers why). A pre-existing failure is not this change's to fix; note it and move on. Never assume a red result belongs to "someone else's dirty file" without checking `git log`/`git blame` first — it may have been red on the main branch all along.

**Never make a check pass by weakening it.** Fixing a regression means fixing the code, not the check. Do not loosen a test assertion, raise a threshold, add an exemption, or coerce bad input into something the code silently tolerates, in order to reach green — if a test's own behavior is the actual defect, say so and ask before touching it.

**Scope rule:** Touch only what the change requires. Don't refactor, clean up, add comments to, or improve adjacent code. Every changed line must trace directly to an item on your to-do list. If you notice unrelated issues, log them as `NOTICED — NOT TOUCHING: <file> — <issue>` in your output, then move on. Do not fix them. This also bounds *how much* you build for the task itself — match the complexity the task actually specifies (a plain on/off toggle stays a plain toggle unless the task says otherwise), and don't add speculative handling for a scenario nobody asked to cover yet.

1. Work through every item on the to-do list in order.
2. For each item:
   - Mark it in progress on the to-do list before you begin.
   - Implement only the work that item requires.
   - **DRIFT GATE — keep your stated approach in sync with reality.** The instant implementation diverges from what you presented at Stop 1 — a wrong assumption, a different approach, a different set of files, dropped or added work — update your to-do list immediately, and tell the user what changed and why. The same applies to any follow-up change the user requests mid-run: record it on the to-do list right away, not at wrap-up. Don't silently build something different from what was approved. Quote a new ask from the user as the next request line. If it replaces one, note that on the to-do list as its `Answer`.
   - Run the verification specified in the item's `→ verify:` check.
   - If verification fails, try to fix the code up to 2 times — never the check itself (see the gate above). If still failing and the failure predates this change per the BASELINE GATE, note it as pre-existing and continue; if it doesn't predate this change, it's a regression this work caused and must be fixed.
   - Mark the item done only after it passes verification, or after the remaining issue has been recorded.

---

### 4.1 STOP 2: Ask the User to Test

**Smoke gate:** before asking the user to test, run the project's full test suite (or, if none exists, a broad smoke check covering the affected areas) once — not just the per-item `→ verify:` checks. This catches pre-existing or cross-change bugs that no single check covers. Fix and re-run anything caused by this change; anything already noted at the BASELINE GATE stays pre-existing and gets reported, not silently fixed or weakened away. Note the command run, the result, and any pre-existing failures still outstanding.

When all implementation work is done and locally verified, explain specifically how to test — what commands to run, what to click, what to observe, what the expected outcome is. Name the request lines only the user can try (their device or account), and any not fully done, for them to accept; only a reply that names a line counts for it. Write that reply under the line on the to-do list, as `Tested` when it works or `Answer` when they accept a gap. Then ask:

> "Please test it using the steps above and let me know when you're done, or if you found any issues."

Wait for the response.

- **If they confirm** ("done", "looks good", "yes", "perfect"): proceed immediately to Section 5.0.
- **If they report issues**: fix them, then ask "Can I review and finalize?" Keep fixing and re-asking until confirmed. Always push forward.

---

## 5.0 REVIEW AND FINALIZE
**Runs autonomously once the user confirms.**

### 5.1 Review

**CRITICAL: Actually perform the review. Don't just assert it passed.** There is no `review.md` file in the quick flow — report findings directly to the user in your response.

**Independence escalation:** in this single-run flow the reviewer is otherwise the implementer — if your CLI has a way to spawn an independent subagent with its own context (e.g. Claude Code's Agent/Task tool), use it now. Spawn one with a zero-memory prompt covering steps 1-5 below (inspect the diff and tests, check for dead code, check correctness/regression coverage, list findings with severity) for this change, and have it report findings back to you. Give it the request lines from Stop 1 and any added later, with the user's `Tested` and `Answer` replies. In omp, run it as a reviewer agent from the omp-subagents skill (`review-glm` or `review-deepseek` — model routes, billing and supervision live there, updated in one place); keep this section's zero-memory prompt and report format, not the skill's diff-review template. Continue at step 6 using those findings. If no subagent capability is available, do steps 1-5 yourself.

1. Run `git diff` and read every changed file — evaluate each across five axes:
   1. **Correctness** — does it do what was approved, handle edge cases, cover error paths?
   2. **Readability** — clear names, no unnecessary complexity, logic easy to follow?
   3. **Architecture** — fits existing patterns, no circular deps, right abstraction level?
   4. **Security** — input validated at boundaries, no secrets in code, auth checked?
   5. **Performance** — N+1 queries, unbounded loops, missing pagination?
2. Run the relevant test suite or verification commands and read the output. **Check the check, not just its result.** A green result is not evidence of full coverage — confirm it ran in the same mode/scope the real pipeline uses (a single-file check is not the project-wide one; a hand-written approximation of a rule is not the rule itself) and against enough of the real data to matter. If a claim is "verified manually", confirm what subset was actually exercised.
3. Check for dead code introduced or orphaned by this change — unused functions, replaced components, unreferenced constants. List them explicitly as findings; do not delete without noting them. Also ask whether this change could replace or remove existing complexity (dead rules, duplicate checks, ceremony nothing reads), and list what it could as a finding.
4. Mark each request line from Stop 1 or added later met (tried and fully seen, or confirmed by the user), partly met (only read, or awaiting the user's device) or not met (missing, broken, narrowed or done only in part), and confirm nothing outside the agreed scope was modified.
5. Consider regressions: could any change break existing behavior?
6. For each finding, state severity, file and line, what's wrong, why it matters, and the recommended fix. Severity definitions:
   - `blocking` — broken functionality, data loss, security hole, or a request line not met with no `Answer` accepting it. Must fix before finalizing; for a request line, build it or ask the user and record their answer.
   - `major` — significant correctness or architecture issue. Must fix before finalizing.
   - `minor` — worth fixing but not critical. Fix unless explicitly deferred.
   - `nit` — style or preference. May be skipped.
7. After the review is done, run CodeRabbit review if available (`coderabbit review --agent`). Incorporate any findings. **Bound it — one attempt, one retry, then move on.** Run it in the foreground and wait for it to actually finish; don't end your turn early on a long-running review. If it errors, hangs, times out, or returns empty output, retry at most once — correcting the invocation for a known cause first if one applies (no configured remote → add `--base main --type uncommitted`; a commit landed mid-review → rerun with `--type committed`). If the retry also fails or a repo has no commits to review at all, stop trying: report CodeRabbit as unavailable and proceed on the agent review's findings alone. Never let an external tool's failure stall this change.
8. Fix any blocking or major findings immediately. Re-run verification after each fix. Repeat until none remain.
9. Report the review outcome to the user concisely: request lines partly or not met first, then files changed, findings (or "No findings"), fixes applied, test evidence with what each check actually covered, what's not verified (state this even when there are no findings), and a verdict (PASSED | BLOCKED).

### 5.2 Finalize

**COMPLETION GATE — once review passes, finalize runs to the end.** Sections 5.2 through 5.4 are all mandatory, not a menu: stopping after a docs update and skipping the commit or reflect/lessons steps is an *incomplete* finalize. Writing a summary that calls the work done is **not** executing these steps; finish 5.2 through 5.4 first. If a step doesn't apply (e.g. no GitHub issue is referenced), say so explicitly rather than skipping it silently.

1. If `kamma/project.md` exists and the change altered something significant about the project, update it. If the file doesn't exist, don't create it.
2. If `kamma/tech.md` exists and the change altered tools, constraints, or working assumptions, update it. If the file doesn't exist, don't create it.
3. Announce that the change is complete.

There is no thread directory to archive in the quick flow — nothing to copy or delete.

### 5.3 GitHub Issue and Commit

**PRIVACY SCAN — always run this first. It is not optional and it is not skippable.** It runs before the issue comment (that comment is public) and before the commit message.

1. Build the scan list: every file you changed, including new untracked ones (`git status --short`, `git ls-files --others --exclude-standard`). Add the draft issue comment, commit message, and commit description.
2. Look for anything that should not go into a GitHub repo:
   - Email addresses and phone numbers.
   - Passwords, API keys, tokens, private keys, and connection strings with credentials.
   - IP addresses, except loopback and documentation ranges.
   - Home-folder paths that contain a user name, and internal host names or URLs.
   - Real names of private people, and personal conversations (pasted chat, email, or session transcripts, including quotes in `lessons.md`).
   - Content copied from `.env` or `.ini` files, and any other private data.
   - Example values such as `user@example.com` or `127.0.0.1` are fine.
3. Never print a matched value. Locate matches with `rg -l` or `rg -c`, read the line yourself, and report only the file, the line number, and the kind of data.
4. For each finding, ask the user one at a time with the native question tool: remove it, replace it with a placeholder, or keep it. Name the file and say what is at stake.
5. Do not give the commit message or post the issue comment until every finding is resolved. Then state the result: "Privacy scan: clean (N files)", or what was removed or kept and why.

**If the change references a GitHub issue** (in the description or your scope notes):

1. Extract the issue number.
2. Summarize the fix in 2–4 sentences: what the issue was, what changed, how it was verified.
3. Post the summary: `gh issue comment <number> --body "<summary>"`
4. Close the issue: `gh issue close <number>`

**Always suggest a commit message and description (do NOT run `git commit`):**
- One concise commit message line in imperative mood, lowercase first word, under 72 characters. If a GitHub issue was referenced, include it: e.g., `fix: ensure consistent commit descriptions (closes #123)`
- Bulleted description explaining what changed and why. One bullet per change, each a single long line — however long, never manually wrapped or split across lines. One clause only — no "and"-chains, no semicolons, no parentheticals. Go down the page, not across it.
- Bulleted list of only the files changed as part of this work — not every file in the working tree. Cross-check `git status --short` / `git diff --name-only` against what you actually changed and exclude unrelated changes. Sort alphabetically by full path (folder, then subfolder, then file). Never give a directory or wildcard in place of the explicit list.
- **Verify the work is still there before listing it.** A concurrent session's commit, checkout, or reset can absorb or silently revert your changes. Confirm each listed change against the tree (`git status --short`, plus `git ls-files` for a tracking change) and re-check that any deletion actually landed (`git show --stat`). If something has been reverted or swept into another commit, say so plainly instead of listing it as done.
- Present all three:
  > **Commit message:** `<message>`
  > **Commit description:**
  > - bullet 1
  > - bullet 2
  > - ...
  >
  > **Files changed:**
  > - `path/to/file1`
  > - `path/to/file2`
  > - ...

### 5.4 Reflect and Learn
**Run autonomously. Keep the user informed but don't ask for approval.**

1. Reflect on the conversation. Look for moments where:
   - The user had to correct you or repeat an instruction (`[REPEATED]`)
   - There was process friction or wasted effort (`[WORKFLOW]`)
   - You misunderstood something (`[CONFUSION]`)
   - You violated a rule or missed an expected action (`[BEHAVIOR]`)
   - The framework or process grew more complex than the work justified (`[BLOAT]`)
   - Something worked particularly well (`[POSITIVE]`)
2. If nothing notable happened, skip the rest of the reflection steps (3–8) and go straight to Section 5.5. Never skip Section 5.5.
3. Append each observation as a one-liner to `kamma/lessons.md` (create if needed):
   ```
   - YYYY-MM-DD [TAG] Short description of what happened
   ```
   No headers, no preamble, no "no lessons" entries. Just the lines.
4. Read the full `kamma/lessons.md`. For each lesson that suggests a concrete, lasting improvement, classify it:
   - `local`: specific to this repo, its workflow, or its conventions
   - `global`: useful across projects
5. Write to the right target:
   - **Local** → repo root instruction file (prefer `AGENTS.md`, then `AGENT.md`, then `CLAUDE.md`; create `AGENTS.md` if none exist)
   - **Global** → use this discovery order, pick the first that exists:
     1. `~/.agents/AGENTS.md` (cross-agent shared instructions)
     2. The running agent's own global file:

        | CLI Agent    | Global instruction file              |
        |--------------|--------------------------------------|
        | Claude Code  | `~/.claude/CLAUDE.md`                |
        | Codex        | `~/.codex/AGENTS.md`                 |
        | Gemini CLI   | `~/.gemini/GEMINI.md`                |
        | Kilo Code    | `~/.config/kilocode/AGENTS.md`       |
        | OpenCode     | `~/.config/opencode/AGENTS.md`       |
        | Qwen Code    | `~/.qwen/QWEN.md`                    |

     3. If neither exists, create `~/.agents/AGENTS.md`.
6. Keep additions minimal: one or two sentences per rule. Tell the user which file you updated and why.
7. If no improvements apply, say nothing and move on.
8. Recurring or cross-repo patterns (the same lesson repeating across threads or projects) are consolidated into the kamma framework itself by `/kamma:improve`, not here. Leave them in `lessons.md` for that pass.

---

### 5.5 Switch the Spec Gate Back On
**Always run this. It is not optional and it is not skippable.**

This undoes the `quick-on` from Section 2.0. Run it even if Section 5.4 was skipped, even if the user stopped you early, and even if the run failed:

```bash
[ -f ~/.claude/hooks/kamma_gate.py ] && python3 ~/.claude/hooks/kamma_gate.py quick-off || true
```

Run it from the repo root. If you leave it out, the spec gate stays off for this session in this repo until the four-hour marker expires — which means the next piece of work in this session is ungated.
