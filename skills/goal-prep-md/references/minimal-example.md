# Local goal example

Structure a goal that normalizes labels at the caller boundary:

```text
feat/goal-labels/
  goal-labels.md
  Progress.md
  feat-core/
    feat-core.md
    Progress.md
  feat-integration/
    feat-integration.md
    Progress.md
```

The root and each feature use Result, Input contracts, Change boundaries, Dependencies,
Acceptance criteria, Checks and Expected evidence. The root links both features, orders CORE
before INTEGRATION and states who accepts each feature. The result is complete after CORE's
boundary cases and INTEGRATION's caller checks pass on the same accepted revision. The evidence
must cover trimming, case preservation and the documented error for whitespace-only input.

CORE owns `CORE/normalize` and its focused cases. INTEGRATION owns `INTEGRATION/check-caller`,
which depends on `CORE/normalize` and uses its output. Both features link the shared root contract
and name their check outputs. The journals keep dated decisions, statuses, blockers, evidence
links and next steps. Use the actual project commands and results when available.

Save the executable queue as `.autonomous/feat/labels/queue.yaml`:

```yaml
goal: feat/labels
source: ../../../feat/goal-labels/goal-labels.md
stop: Label normalization cases and caller integration checks pass
stages:
  - {id: CORE, card: ../../../feat/goal-labels/feat-core/feat-core.md, needs: [], state: todo}
  - {id: INTEGRATION, card: ../../../feat/goal-labels/feat-integration/feat-integration.md, needs: [CORE], state: todo}
```
