# Choose verification by impact

Before dispatch record the depth and a one-line reason on the stage card.
Use the highest of actual risk, explicit requirements and project
`verification.minimum` (default fast). Reassess on new evidence. Unknown impact
starts at standard. Preserve mandatory project checks, extra workflow steps,
role permissions and any explicit independent testing requirement.

| Depth | When | Execution |
| --- | --- | --- |
| fast | Isolated copy, styling or a trivial local correction with clear checks and no behavior or contract risk | ROOT explores. Standard implementer checks the change. ROOT independently reruns a focused check or inspects the actual result. Fresh final reviewer. |
| standard | Ordinary behavior changes, related components or uncertain scope | Explorer, routed implementer, fresh independent tester, fresh final reviewer. Exercise integrated behavior wherever criteria depend on it. |
| critical | Money, access, data loss, concurrency, migration, coupled state, irreversible effects or equivalent risk | Full standard sequence with the complex implementer when configured, otherwise the strongest suitable project writer. Require an integrated scenario and relevant failure, retry, rollback or boundary checks on isolated data. |

These are responsibilities in workflow order. Only fast combines explorer and tester
duties in ROOT. Use standard or higher if ROOT wrote the fix, cannot verify it
independently or discovers wider impact. Always keep independent final review.

## Verify backwards from the goal

Start with what a user can observe. For each outcome on the card identify:

1. **Exists**. Locate the relevant artifact or changed behavior.
2. **Substantive**. Inspect actual logic or content for missing branches and placeholders.
3. **Wired**. Trace the real entry point through critical connections to the result.
4. **Verified**. Run or observe the scenario against this candidate and compare actual
   vs expected behavior. Capture a command, fixture, screenshot or other evidence.

One observation may cover several checks. Skip irrelevant layers with a reason.
Record uncovered requirements as gaps. A mocked component alone cannot prove
real integration. At final acceptance repeat the original user journey across stages
and check that later changes did not invalidate earlier outcomes. A fully accepted
queue only signals that this check is due.
