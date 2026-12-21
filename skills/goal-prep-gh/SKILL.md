---
name: goal-prep-gh
description: Prepare a multi-feature goal as a root GitHub Issue and linked feature Issues with a testable stopping condition. Use for GitHub goal planning or continuation. Support $autonomous-team goal prep gh and explicit Team Runner handoffs.
---

# Goal preparation in GitHub

## Scope

- Read the applicable instructions, relevant contracts and any matching existing plan. For local plans, also check `git status`.
- Continue the matching plan in its compatible format. Preserve stable IDs, accepted decisions, recorded status, completed checkboxes and evidence. Flag conflicts with accepted scope before changing it.
- In Plan Mode or for a read-only request, return a draft in the conversation. Preparation by itself only authorizes the requested draft or planning artifacts. Follow the authorization already given for publication, goal activation or implementation.
- Define one objective and its observable stopping condition. For GitHub operations resolve the provided root Issue URL or an unambiguous GitHub `OWNER/REPO`. Read [GitHub Issue operations](references/github-issues.md) before interacting with GitHub.
- If Codex activation is in scope, inspect the active goal through the available goal mechanism. Reuse a matching active goal and surface any conflict before activation.

## Autonomous Team

For $autonomous-team goal prep gh or a paired Autonomous Team request, use ~/.codex/skills/autonomous-team/prepare.md together with the planning rules below. Skip Team Runner handoffs, templates and launch defaults, including SHM enforce. Preserve binding project requirements. Stop after preparation unless implementation was explicitly requested.

## Prepare

- Prepare one root Issue and one Issue per feature. Give each Result, Input contracts, Change boundaries, Dependencies, Acceptance criteria, Checks and Expected evidence, plus a Checklist and Progress. Use compatible repository templates with the same fields when available.
- At the root, record the feature order and dependency graph, shared contracts, feature acceptance authority and final stopping condition. In each feature, give checklist items stable IDs, criteria, checks and evidence mapped to outcomes. Define discovery outputs and the work that waits for them. Use real project checks and keep dated decisions, status, blockers, evidence links and the next step.
- Draft the entire graph with stable IDs before publishing. For authorized creation, resolve or create the root first, then resolve or create features in dependency order with Markdown links to the root and prerequisites. Update the root checklist with links to each verified feature Issue. On continuation, reconcile existing Issues and only create missing ones in the authorized scope.

## Team Runner handoff

Apply only for an explicitly requested Team Runner workflow or continuation of that workflow.

- GitHub Issues can carry requirements, decisions, evidence and human approval. For an executable handoff, map Issues to stable `feature/item` keys in an approved local queue through `goal-prep-md`. Include the Issue URL, relevant requirements, the expected evidence and who decides unresolved requirements. Runner uses its acceptance receipt for dependency readiness.
- For a new approved SHM goal, use the project Team Runner YAML in `enforce` by default. Map Issues to the local queue through `goal-prep-md` and use `orca-goal-manager` for the authorized Runner launch. The newly registered worktree inherits the workflow. Дефолт SHM (`docs/workflow-yaml.md#дефолт-проекта-для-новых-worktree` in the Team Runner repository)
- If the target is adaptive v4, carry affected paths, contracts, constraints, high-risk scenarios and architecture questions in the card. The coordinator proposes the route in JSON at execution time. Resolve technical contract conflicts in the approved scope or identify the decision that awaits the owner.
- For an approved process with role-specific instructions or rights, link the Team Runner YAML workflow from the local handoff and validate it with `team-runner workflow compile --input PROCESS.yaml`. Record the intended role, checkout access and review transitions. The authorized operator passes the YAML to `execute --config`. Workflow format (`docs/workflow-yaml.md` in the Team Runner repository)
- For transfer of an existing Cascade to a private GitHub Project, use the `goal-prep-md` pilot workflow and publish through the authorized Runner pilot operation. Its fixed route uses `off`. Keep any existing Issues and links for reconciliation rather than creating a second set of pilot Issues.

- For a workflow transition, keep links to accepted commits, evidence and existing Issues in the new handoff. Name the approved YAML and the target workspace for `execute --config`. Team Runner transition guide (`docs/workflow-yaml.md#переход-на-yaml` in the Team Runner repository)

## Verify and hand off

- Check ID uniqueness, links, dependency resolution and cycles. Map each acceptance criterion to a check and expected evidence. Distinguish planned checks from observed results. Report unresolved prerequisites and which work they block.
- Return the plan paths or Issue URLs, validation results, open dependencies and next actionable step.
- After each write, fetch the Issue. Check root and feature backlinks, dependency links and checklist state across the final graph. Show how feature evidence covers the root stopping condition.
- For a Codex goal, include an activation prompt referencing the root Issue, execution order and stopping condition. Activate through the session's goal mechanism only when already authorized. Confirm activation, reuse the matching active goal, and set a token budget only if requested.
