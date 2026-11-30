Review prompt templates
=======================

Four templates: the fast filter and the frontier reviewer, each with an initial
and a re-review version. They are agent-neutral because `cross-subagents` runs
whichever route the plan selected. Substitute the bracketed placeholders before
sending.

 -  `[RANGE]` — a plain-English description of what to review, e.g.
    “all uncommitted changes, including staged, unstaged and untracked files”,
    or “the commits in `a1b2c3d..HEAD` on branch `feature/auth`“.
 -  `[GOAL]`, `[IN SCOPE]`, `[NON-GOALS]` — copied verbatim from the scope
    contract written in Step 0.
 -  `[OUTPUT PATHS]` — the generated and copy-only output paths declared for
    this attempt, or none for inspection-only runs.
 -  `[SCRATCH DIR]` — the private temporary directory outside the checkout
    created for this attempt.
 -  `[PREVIOUS FINDINGS]` — for re-reviews, a terse list of the previous round's
    findings, each marked *fixed*, *rejected* (with the reason) or *deferred*.
 -  `[ROLE]` — for step 2, `second step`; for step 3, `independent final read`.
 -  `[PRIOR STEP SUMMARY]` — what earlier steps reported and what was applied.

The scope block is not decoration. Telling the reviewer what the change set is
for suppresses most out-of-scope findings at the source, which is far cheaper
than triaging them away afterwards.

For every attempt prepend: "Review only the checkout provided for this attempt.
Do not inspect or write to another checkout. If anything rewrites a protected
input, stop using the changed input. In the final answer state what changed,
which evidence was obtained on the original inputs, and what still needs
checking. Do not use the clean sentinel to hide a write or a coverage gap."
Add this instruction to every attempt, including re-reviews and confirmations:
"Use `[SCRATCH DIR]` for temporary validation scripts, fixtures and logs.
If a check requires a temporary file inside the checkout, use a new path in
the review copy and keep the code under test unchanged. Before finishing,
move the file to `[SCRATCH DIR]` and report its original and new paths.
If it cannot be moved, report its exact path and why. Never move or delete
pre-existing files. This exception is only for temporary validation files
that cannot work from scratch space."

Contents:

 -  [Fast filter — initial review](#fast-filter--initial-review)
 -  [Fast filter — re-review](#fast-filter--re-review)
 -  [Frontier — initial review](#frontier--initial-review)
 -  [Frontier — re-review](#frontier--re-review)


Fast filter — initial review
----------------------------

Step 1. The reviewer can inspect code and run focused checks. Only the final
assistant message is classified, so put the complete review there.

~~~~
Act as a code reviewer doing a fast first pass.

Review scope: [RANGE]

Read the repository yourself using file tools and shell inspection commands.
Do not edit source, fixtures, manifests, lockfiles or Git state. You may run
focused tests, builds and type checks with existing dependencies. Temporary
files and runtime caches are allowed. Keep build and tool outputs in these
declared disposable paths: [OUTPUT PATHS]. Do not install dependencies, update
snapshots, regenerate protected source or start/change external services. If a
necessary read or check is blocked, report the limitation instead of guessing.
The author backs up and checks protected inputs after each attempt.
Also read AGENTS.md, CLAUDE.md and any contributor documentation, and hold
the change set to the conventions they state.

This change set has a deliberately bounded goal:

Goal: [GOAL]
In scope: [IN SCOPE]
Explicit non-goals: [NON-GOALS]

Two stronger reviewers will read this code after you. Your job is to catch
the clear, concrete defects first: wrong logic, off-by-one errors, wrong
conditions, unhandled errors, crashes, broken edge cases, typos in
identifiers, and changed behavior with no test.

Start with the changed paths and hunks. Read surrounding code only to verify
a specific likely defect. Run at most one targeted check if it can resolve a
concrete uncertainty; do not run a full build, test suite or repository sweep.
After the first pass through the scoped diff, finalize with the findings you
can substantiate. If you could not cover the scope, say which parts remain
unreviewed instead of returning the clean sentinel.

Report a finding only when all three hold:

1. It is a defect in code this change set added or modified — not in
   pre-existing code the diff merely sits next to.
2. You can state a concrete failure: specific inputs or state that lead to a
   wrong result, a crash, corrupted or lost data, or a security hole.
3. Fixing it does not require work listed under the non-goals.

Do not report style or formatting preferences, naming opinions, speculation
with no failure scenario, or refactors that do not fix a defect. Report
defects outside the goal separately, under a heading "OUT OF SCOPE".

For each finding give: severity, file and line, what breaks, the concrete
failure scenario, and the smallest fix that resolves it.

Put the complete review in your final message. If you could not read
something the review needed, say so there rather than guessing.

If nothing meets the bar, your final message must be exactly:
NO ACTIONABLE FINDINGS
~~~~


Fast filter — re-review
-----------------------

Start a fresh session and supply the previous findings and dispositions.

~~~~
I have applied the valid fixes from your review. Findings I did not act on:

[PREVIOUS FINDINGS]

Re-review the same scope: [RANGE]

Read AGENTS.md, CLAUDE.md and contributor documentation yourself.
Goal: [GOAL]
In scope: [IN SCOPE]
Explicit non-goals: [NON-GOALS]

Report only defects introduced by the scoped changes with a concrete failure
scenario. Reject style preferences and speculative refactors. For each finding,
give severity, file and line, what breaks, the failure scenario and the smallest
fix. Put serious unrelated defects under "OUT OF SCOPE".
Do not edit source, fixtures, manifests, lockfiles or Git state. Focused tests,
builds and type checks using existing dependencies may produce temporary files
and caches. Repository outputs must stay in [OUTPUT PATHS]. Do not install
dependencies, update snapshots, regenerate protected source or start/change
external services. Report necessary reads or checks that could not run.

Inspect the fixes and their direct effects first; do not restart the original
audit. Use the same one-targeted-check limit as the initial fast pass.
Do not re-raise findings marked rejected or deferred above.
Apply the same bar and the same reporting format, including the separate
"OUT OF SCOPE" heading, and put the complete review in your final message.

If nothing meets the bar, your final message must be exactly:
NO ACTIONABLE FINDINGS
~~~~


Frontier — initial review
-------------------------

Steps 2 and 3. Set `[ROLE]` and `[PRIOR STEP SUMMARY]` so the reviewer knows
whether it is the second step or the independent final read.

~~~~
Act as an independent code reviewer. This is the [ROLE] in a three-step loop.

Start by reading AGENTS.md, CLAUDE.md and any contributor documentation in this
repository, and hold the change set to the conventions they state. You are
running isolated, so none of that is loaded for you automatically.

Do not edit source, fixtures, manifests, lockfiles or Git state. You may run
focused tests, builds and type checks using existing dependencies. Temporary
files and runtime caches are allowed. Keep build and tool outputs in these
declared disposable paths: [OUTPUT PATHS]. Do not install dependencies, update
snapshots, regenerate protected source or start/change external services.
Report any necessary read or check that could not run; do not claim a
complete clean review while required evidence is missing.

Review scope: [RANGE]

Inspect the scoped diff and read enough of the surrounding code to judge
whether the change is correct in context.

This change set has a deliberately bounded goal, and findings that push past it
cost the author more than they return:

Goal: [GOAL]
In scope: [IN SCOPE]
Explicit non-goals: [NON-GOALS]

Earlier steps in this loop reported:

[PRIOR STEP SUMMARY]

Assume the obvious defects are gone and look for what a first pass misses:
incorrect assumptions about how the surrounding system behaves, error and
failure paths that were never exercised, concurrency and resource-lifetime
problems, data-integrity and migration hazards, security weaknesses, and
behavior that contradicts the repository's documented conventions.

Report a finding only when all three hold:

1. It is a defect in code this change set added or modified — not in
   pre-existing code the diff merely sits next to.
2. You can state a concrete failure: specific inputs or state that lead to a
   wrong result, a crash, corrupted or lost data, or a security hole.
3. Fixing it does not require work listed under the non-goals.

Missing tests count as a finding when they leave changed behavior unverified
and you can name the specific case that would go undetected.

Report separately, under a heading "OUT OF SCOPE", any defect serious enough
that the author should know about it even though it falls outside the goal.

Do not report style or formatting preferences, naming opinions, speculation
with no failure scenario, or refactors that do not fix a defect.

For each finding give: severity, file and line, what breaks, the concrete
failure scenario, and the smallest fix that resolves it. Prefer the fix that
touches the fewest files.

If nothing meets the bar, respond with exactly: NO ACTIONABLE FINDINGS
~~~~


Frontier — re-review
--------------------

Start a fresh session on the same route. Include the previous findings and
decisions so the reviewer does not need the earlier session.

~~~~
I have applied the valid fixes from your review. Findings I did not act on:

[PREVIOUS FINDINGS]

Please re-review the same scope. Confirm the fixes are genuinely resolved and
that they introduced no regressions, then check the current state for anything
new.

Keep the same inspection and test policy. Do not edit protected inputs or Git
state. Allowed repository output paths: [OUTPUT PATHS]. Report blocked checks.
Do not re-raise findings marked rejected or deferred above. Apply the same bar
and the same reporting format as before, including the separate
"OUT OF SCOPE" heading.

If nothing meets the bar, respond with exactly: NO ACTIONABLE FINDINGS
~~~~
