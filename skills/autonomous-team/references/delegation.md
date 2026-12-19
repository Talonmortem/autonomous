# One assignment at a time

Use a short message in native mode or the required Orca spec file. Keep the brief
self-contained, use fresh context where available and pass pointers instead of pasted
history. Give the reviewer the whole candidate scope without leading them to a verdict.
Include only relevant decisions, known constraints and verified project knowledge.
Substitute actual values. A separate file per assignment is optional.

```text
Stage BID, repair 1, implementer. Baseline <SHA + working diff identity>.
Outcome: a rejected bid leaves balances unchanged, even on retry.
Own: bid service and its tests. Preserve concurrent edits. Shared checkout.
Read: card.md#B2, service interface, findings.md#F1. No live data.
Check: reproduce F1 on a fixture, fix it, rerun the bid suite. Return evidence.
No Git writes, delegation or queue edits. Return questions to ROOT.
Report: STATUS | candidate | result and paths | checks and evidence | risks or next need.
Orca: include the report in worker_done when finished.
```

For every Orca brief explicitly include the following delivery instructions.
Save the result first. Send worker_done from this worker for the exact current
Task and Dispatch. Completed checks with findings still mean succeeded, with
the verdict in the body. If sandbox socket access fails with EPERM, use the
runtime's normal approval path for that exact report only when permitted.
Check settlement before retrying, preserve --retry-request when supplied and
never duplicate a possibly delivered report. If permission is denied or the
outcome is unclear, return the evidence path, error and receipt ID to ROOT.
ROOT can request delivery only from the same idle worker after confirming the
assignment is still current. Never rerun completed checks just to close a chat.

Include role-specific instructions and access limits. For each role ask for one of
these outcomes in the final answer or an interim question. No parser or extra round
trip just for formatting. Preserve the substantive report before cleanup.

| Status | ROOT response |
| --- | --- |
| DONE | Verify observations, then continue the selected workflow. |
| DONE_WITH_CONCERNS | Resolve the concerns or track them explicitly against criteria. |
| NEEDS_CONTEXT | Supply the smallest missing fact or pointer to the same worker. |
| BLOCKED | Remove the obstacle, try an isolated alternative or continue independent work. |
| FAILED | Inspect partial changes and failure evidence before choosing a new approach. |
| NEEDS_OWNER | Check existing delegation first. Batch only genuinely reserved decisions. |

For testing and review include pass/fail/blocked by criterion, reproduction and
specific findings even when the review assignment itself is DONE. A report cannot
substitute for Orca settlement. Use normal questions for interim needs.

## Repairs

Record a short entry on the card per material defect. Keep a stable ID, reproduction,
affected criterion, candidate, round, change, observed result and next decision.
Count a batch of fixes on one candidate as one repair round across resumes.

1. R1. Return reproducible findings together to the original implementer if available.
2. R2. Reproduce any remaining failure independently. Check assumptions and narrow
   the cause before changing code. Reuse the worker only if still appropriate.
3. R3. Switch strategy, specialist or model within the profile. ROOT may take over.
   After this round stop automatic retries for this defect. ROOT decides from evidence
   whether to correct a mistaken finding, isolate a smaller prerequisite or block
   that stage with a concrete next action. Resume only with new evidence or a changed
   prerequisite. Never reset the count by renaming a finding. Continue unrelated work.

After each change invalidate affected evidence. Retest the failure and impacted
contracts. Have an independent reviewer check the fix and its impact on the whole
stage. Expand review for changed scope, shared invariants or new regressions.
Log unrelated findings separately. Never waive a failed requirement at the cap.
