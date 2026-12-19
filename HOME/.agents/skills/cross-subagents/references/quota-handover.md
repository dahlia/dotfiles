Quota hand-over
===============

Use this procedure when quota blocks an assigned task at selection or dispatch,
or during execution, including a retained session that can no longer resume.
The coordinator owns recovery. Start reselection in the same turn. A quota
failure ends that attempt, not the remaining assignment.

Choose a replacement
--------------------

Reselect under the original quota-read ownership. The quota owner may use
`prepare.py --refresh-quota` with the original scope; workers with
`--quota-state` or `--quota-cache-only` must not replace it with live reads.
`run.py` records observed failures and uses the provider's reset deadline
when available; native callers must record the same
evidence with
`quota.py record-observation --bucket <bucket> --error <error>` using the
affected route's bucket. Distinguish
an account/group limit from an individual model limit: the former blocks
every route in the affected pool, while the latter blocks only that model.
Exclude exhausted buckets from this task's next attempts; never force an exhausted route or retry
its effort variants to evade a shared limit. Independent OpenCode quota can
remain usable when Antigravity quota is exhausted.

Read the failed attempt's metadata and partial answer, then inspect the actual
working tree. Preserve completed work, evidence paths, unanswered questions,
and the remaining acceptance criteria. Partial answers are unverified input,
not completed reviews or successful results.

First look for the same canonical model on another usable quota pool. Then
consider other models on unaffected pools, including other providers and
vendors the task allows. A model-specific limit may leave other models on
the same provider usable. Use the saved selection plan when present and
preserve the task's requirements for fit, quality, context, vision,
tools/sandbox, speed, cost and vendor independence. Check independence
against the routes actually used by the other steps, including replacements.
A cached fallback list is a starting point; refresh selection when it is empty,
stale, or all its routes have failed. Do not treat a route that ran out of quota
as a reason to drop its whole step.

When another route satisfies those requirements and the user's instructions
allow substitution, hand over without waiting for approval. `run.py` may run a
compatible fallback automatically. An explicit route without a tier bound
keeps the canonical model for automatic recovery; use an authorized tier
bound when the request permits similarly capable replacements. Keep genuine
user model pins even with a tier bound. If the constrained chain cannot continue,
the coordinator must reselect and launch a new task. An implementation pin
introduced by `--route` is not necessarily a user's exact-model requirement;
consult the original request before retaining or relaxing it.

When a replacement needs a decision
-----------------------------------

Selection preferences such as ranking and preferred speed can give way to an
available, capable replacement within the task's requirements. Disclose a
material change and launch the replacement in the same turn. The current
host model can take over when it meets those requirements, including any
independence requirement.

If the best available replacement would change a requirement, describe the
specific change and ask the user to choose. An exact model or provider
requirement, required capabilities, review independence, permissions and
spending limits still apply. Silence does not authorize relaxing them.
Continue independent work while the decision is pending.

If no eligible route remains, retain the hand-over context and report the
blocked coverage or work, the limiting requirement, and the next known reset
if useful. A reset timestamp is for reporting and eligibility checks. Do not
sleep, poll or schedule a continuation until reset unless the user explicitly
requests it.

Transfer and report
-------------------

Start a fresh session when changing route; a provider session ID cannot be
moved to another provider. Pass a hand-over context file with the original
request and constraints, completed changes/tests, current file state, failed
attempt/partial-output paths, remaining work, and the replacement rationale.
Carry forward the original write set, execution permissions, guard, and tool
policy. Check for surviving processes before granting the replacement write
ownership. The replacement must verify inherited work before using it.

For a replacement launched as another task (including a native task registered
with `record-native`), record the link after launching it. Use the route IDs
from the actual task metadata so the report can match its outcome:

~~~~ bash
python3 <skill-dir>/scripts/run.py record-handover --run-id <run-id> \
  --from-task <failed-task> --to-task <replacement-task> \
  --from-route <agent/provider/model> --to-route <agent/provider/model> \
  --reason "Quota exhausted; replacement preserves review tier and vision" \
  --decision automatic --context-file <handover.md>
~~~~

Use `--decision user` for an explicit choice. Include changed requirements
and the basis for the choice in `--reason`. `run.py` records its own automatic
fallback links, including eligible replacements for routes blocked at preflight.
Do not record a proposed replacement as an executed hand-over. Inspect metadata and results
for the replacement just as for the original task; another exhaustion starts
the same recovery procedure with accumulated failed routes excluded.

At workflow completion, read `run.py report --run-id <run-id> --human` and
report every hand-over: original and replacement routes, quota failure,
decision, changed properties, and final outcome. Pending
or unsuccessful hand-overs must remain visible even when insignificant tasks
are filtered out. Do not describe the workflow as complete while required
replacement work remains unfinished.
