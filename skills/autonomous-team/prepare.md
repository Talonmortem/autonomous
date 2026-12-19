# Prepare one Autonomous Team goal

Preparation creates reviewable plans and a validated local queue. Never start workers, activate a goal, commit, publish or implement from preparation alone. For Plan Mode, a review or a draft-only request, show the proposed graph in chat without writes. Follow any separate explicit authorization for additional actions.

1. Read project instructions, status and matching plans, issue links and .autonomous queues. Resolve one checkout and goal. Prefer existing stable IDs. For docs/auction.md a new default is feat/auction. Use only safe path segments. Reject traversal, symlink escapes and collisions with another source. Leave unrelated goals and the original input untouched.
2. Define one objective, shared contracts, dependency graph, acceptance authority and an observable stopping condition. Give each feature stable checklist IDs, outputs, criteria, checks and expected evidence. Link to the root and prerequisites. Separate planned checks from observed results. Record dated decisions, blockers and the next step.
   - In md mode create or update `feat/goal-<name>/goal-<name>.md` and `Progress.md`. Under that directory give each feature a `feat-<feature>/feat-<feature>.md` and its own `Progress.md`. Reuse compatible plans in place.
   - In gh mode draft the root and feature Issues before publishing. Publish the root first, then the features in dependency order and link each verified Issue from the root checklist. Only publish with explicit authorization. For existing plans use existing verified Issues where supplied. Without publication permission create linked local Issue drafts in .autonomous/<goal>/issues/ with root.md and one file per feature. No remote required for a local draft. With authorized publication follow [GitHub Issue operations](references/github-issues.md), reconcile before writes and verify afterward. Keep stable local cards with Issue links and the information needed for offline execution. If publication is blocked keep drafts and identify unverified URLs. Never manufacture Issue numbers.
3. Map each independently verifiable feature to one stage in .autonomous/<goal>/queue.yaml. Preserve item IDs in the cards. Follow the queue schema in SKILL.md. Set source to a relative root plan or root draft, store source plan and remote URL separately when appropriate. Resolve card paths relative to the queue. Include an observable stop condition. Example for a local Markdown goal:

```yaml
goal: feat/auction
source: ../../../feat/goal-auction/goal-auction.md
stop: "Valid bids persist once and rejected bids leave balances unchanged"
stages:
  - {id: API, card: ../../../feat/goal-auction/feat-api/feat-api.md, needs: [], state: todo}
  - {id: UI, card: ../../../feat/goal-auction/feat-ui/feat-ui.md, needs: [API], state: todo}
```

For GitHub drafts the corresponding paths can be issues/root.md, issues/API.md and issues/UI.md. Keep a single queue across format transitions. Link existing evidence and preserve active, blocked and accepted entries, history and unknown fields. Never infer acceptance from a checkbox. Flag stale evidence for reconciliation before dispatch. Do not edit a live coordinator's queue. No Team Runner files, lease or registration required.
4. Check criteria, evidence mapping, backlinks and ownership manually. From the checkout run `python3 ~/.codex/skills/autonomous-team/scripts/queue.py .autonomous/feat/auction/queue.yaml feat/auction --checkout .` with actual values. Inspect the project profile if present. If absent, preparation can finish without it. Report paths, ready and blocked stages, unresolved dependencies and the next prompt, e.g. `$autonomous-team run feat/auction`. If execution was explicitly combined, continue in the same turn using the validated queue.
