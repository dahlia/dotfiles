Review evidence from a disposable copy
======================================

Use this with Step 3 of [the skill](../SKILL.md). The origin report protects
the user's work; the copy report identifies evidence that may be stale.
Neither before/after comparison tells you when a command ran relative to a
write. An unchanged end state does not prove a file was never changed and
restored; take observed or reported temporary changes into account too.

Evidence and confirmation
-------------------------

Verify termination and an unchanged origin first. Then inspect the copy
guard's changed paths, answer, and available tool trace. Set aside untracked
or Git-ignored changes in the copy when the available context shows they are
incidental tool output and have no bearing on the review. For example, browser
snapshots or logs under `.playwright-mcp/` can qualify even when the path was
undeclared. Consider what produced the files and whether they were inputs to
the code or checks under review. Use the path name and Git status as clues.
When the context already establishes that the files are incidental, continue
without a confirmation attempt or reconstructing when each file was written.
Use the evidence rules below for tracked files, Git metadata, and any
untracked or Git-ignored changes whose impact remains uncertain. If a report
also contains incidental output, assess only the remaining changes.

If a reviewer left scratch files in the copy, use its reported paths and
the tool trace to identify new files created solely for this attempt. Move
those files to the attempt's private scratch directory after verified
termination and keep their paths with the evidence. Preserve anything that
predated the attempt or whose origin is unclear. Moving a file does not
establish that the checks ran on the baseline.

1. For changes that could affect the review, use the available evidence to
   determine which reads and checks still apply. In the absence of a trace
   or other corroboration, do not infer order from a reviewer's assurance or
   a clean sentinel.
2. Keep findings you can verify against the baseline. For example, a test
   added in scratch that fails against unchanged implementation can support
   a finding. A test that passes only after the reviewer edits implementation,
   fixtures or configuration cannot establish that the original works. Treat
   unidentified inputs and timing as unverified. Triage confirmed findings
   against the existing scope contract. Write any authorized fixes yourself;
   never copy a reviewer's edits into the real checkout.
3. Count the round as usable if its ordinary completion, model, permission
   and coverage checks pass **and** the necessary reads and checks are shown
   to apply to the baseline. A protected but irrelevant output written after
   inspection need not invalidate any coverage. If evidence for any required
   portion is missing, keep the initial result and run at most one
   confirmation attempt for this round, before applying fixes. Use the same
   route and baseline, a new copy, task/session and prefix, and checks that
   will not alter their own inputs. Ask for only the missing coverage if
   the rest is established; ask for a full fresh review if you cannot tell
   what was affected. The coordinator's own verification can establish a
   finding, but cannot replace missing independent review coverage.
4. If coverage still cannot be established, mark the step `unknown`, apply
   only verified in-scope fixes under the normal commit rules, and run the
   remaining independent steps. A clean sentinel from the confirmation
   attempt can cover only the scope actually sent to it. Do not retry the
   confirmation itself. Honor round caps; if no confirmation fits, report
   the gap. Never treat validation on reviewer-edited inputs as a clean
   result.

For a confirmation prompt, use the normal role, scope and read-only rules,
followed by the specific gaps (or a request to review the entire baseline).
Do not present an earlier clean verdict as evidence. Prefer static inspection
or checks with stdout and scratch-only outputs over repeating a command
that rewrote protected inputs.

Follow the [retention rules in Step 5](../SKILL.md#step-5-report). After
verified termination and classification, successful copies with only
incidental output can be removed alongside unchanged copies. Keep other
mutated or uncertain copies private under `$WORK` for diagnosis.

Recovering from origin changes
------------------------------

Keep the changed-path report and any partial copy. Check whether the report
contains previously undeclared disposable output. Use the same criteria as
in Step 1 and confirm that each excluded entry is untracked in HEAD and the
index, contains no tracked descendant or nested Git state, and could not
affect the reads and checks needed for this review. If all changes qualify,
treat the origin as verified for this attempt and continue immediately.
Add the confirmed paths to `REVIEW_GENERATED_PATHS` for future attempts.
If preparation did not finish, retry once with a fresh prefix and the
updated paths. In a mixed report, use the following procedure for the
remaining changes.

When termination is verified and the only remaining changes are newly
added, unstaged scratch files that
the coordinator can establish it created solely for this review, move just
those files to a private directory under `$WORK`, keeping their relative
paths. Before moving, confirm the paths were absent at baseline, are still
untracked, and contain the expected scratch output. Leave pre-existing
directories and uncertain paths alone. If an empty directory that the
review created is the only remaining difference, move it too. Preserve the
first report under a fresh filename before rerunning `--verify-origin`
against the same saved baseline if one exists. If the recheck is unchanged
or shows only disposable output, classify the original attempt and continue
without waiting or repeating the review. If preparation stopped before
recording a baseline, prepare a new copy immediately.

For remaining changes, notify the user with the paths and the proposed
fallback. Start a single 30-minute waiting window for this loop when
sending the first notice. Use asynchronous notification or an in-turn
update and interruptible waits of at most a minute, so a reply can steer
the current turn. Keep the deadline across retries and honor a reply as
soon as it arrives. Keep working on independent read-only triage during
the wait. Do not launch a new reviewer against the moving checkout or use
a question that blocks the turn indefinitely.

At the deadline, take a fresh baseline and re-resolve the review range
within the original scope contract. Restart the review from step 1 with
fresh copies and sessions, keeping prior artifacts and re-verifying any
reused findings. Existing in-scope fixes can stay in place. If the checkout,
range, or staged changes now include work whose ownership or scope is
unclear, preserve it and review the identifiable scope read-only. Do not
reset, clean, stash, restore, stage, or commit unexpected changes as a way
to recover. If the authorized scope cannot be identified or verified,
report the completed coverage and the blocker. If the original moves
again after the automatic restart, finish any safe read-only triage against
the isolated snapshot, identify the snapshot in the report, and leave
edits and commits pending. Do not wait another 30 minutes or claim that the
moving original was reviewed.

Unsupported checkouts and hosts
-------------------------------

The copier rejects checkouts that cannot be copied directly without following
external Git metadata (e.g. linked worktrees, absorbed submodules, shared
object stores) and symlinks whose targets would change when copied. Never
substitute a lossy clone or `git worktree`. If preparation reports origin
drift, use the recovery procedure above. If files disappeared while being
copied and no reviewer was launched, retry preparation once with a fresh
prefix before treating the copy as unavailable.

For an unsupported layout, use a **protected inspection-only** CLI pass if
available. Use a fresh prefix and the same guarded CLI invocation with
`--root "$REPO_ROOT"` and `--cwd "$REPO_ROOT"`, but omit `--prepare-copy` and
`--verify-origin`; `guard.json` now guards the original. Use the same origin
recovery procedure for detected changes. A failed guard is a safety failure.
Set `[OUTPUT PATHS]` to none and `[SCRATCH DIR]` to the attempt's
writable `"$SCRATCH"`. Clear `REVIEW_OUTPUT_PATHS` and export
`CROSS_SUBAGENTS_CACHE_DIR="$WORK/cross-cache"` for this invocation.
Replace the `bwrap` line with:

~~~~ bash
bwrap --ro-bind / / --bind "$WORK" "$WORK" --dev /dev --proc /proc \
  --unshare-pid --die-with-parent --setenv TMPDIR "$SCRATCH" -- \
~~~~

Keep `$WORK` outside the original checkout and its Git storage. This mount
also protects shared metadata outside the checkout. Do not add writable
exceptions for the CLI's home or repository just to make startup succeed.
Tell the reviewer to use static inspection or checks with scratch-only
outputs. Report checks that could not run; never call a blocked pass clean.
If no protected execution is available, report the route unavailable and
continue with the others where possible. Never fall back to unprotected
execution against the original.
