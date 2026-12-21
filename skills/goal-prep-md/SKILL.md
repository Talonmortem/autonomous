---
name: goal-prep-md
description: Prepare a multi-feature goal with a root Markdown plan, nested feature plans and a testable stopping condition. Use for $autonomous-team goal prep md, local Codex goals, Team Runner queues including adaptive v4, or GitHub and Orca pilot preparation. For one feature use task-prep-md.
---

# Goal preparation in Markdown

## Scope

- Read the applicable instructions, relevant contracts and any matching existing plan. For local plans, also check `git status`.
- Continue the matching plan in its compatible format. Preserve stable IDs, accepted decisions, recorded status, completed checkboxes and evidence. Flag conflicts with accepted scope before changing it.
- In Plan Mode or for a read-only request, return a draft in the conversation. Preparation by itself only authorizes the requested draft or planning artifacts. Follow the authorization already given for publication, goal activation or implementation.
- Define one objective and its observable stopping condition. If Codex activation is in scope, inspect the active goal through the available goal mechanism. Reuse a matching active goal and surface any conflict before activation.

## Autonomous Team

For $autonomous-team goal prep md or a paired Autonomous Team request, use ~/.codex/skills/autonomous-team/prepare.md together with the planning rules below. Skip Team Runner handoffs, templates and launch defaults, including SHM enforce. Preserve binding project requirements. Stop after preparation unless implementation was explicitly requested.

## Prepare

- Create or update `feat/goal-<name>/goal-<name>.md` and `Progress.md`. Give each feature a `feat-<feature>/feat-<feature>.md` and `Progress.md` under that root. Use a compatible project template or [the example](references/minimal-example.md).
- Use Result, Input contracts, Change boundaries, Dependencies, Acceptance criteria, Checks and Expected evidence in the root and feature plans. Link the shared contracts and feature plans from the root. Include feature order, prerequisites, who accepts each feature and the final stopping condition.
- Give feature items stable IDs and criteria, checks and evidence mapped to outcomes. Use real project checks. Give discovery items concrete outputs and link the dependent work. Each journal records dated decisions, status, blockers, evidence links and the next step.
- For a Team Runner request, read [Team Runner planning](references/team-runner.md) to choose the queue format and execution path, prepare adaptive routing inputs, and validate the handoff. Use the YAML workflow guidance when the execution needs its own process or role permissions.

- For a workflow transition, record the accepted SHA, remaining queue, and evidence links. Name the target checkout and YAML path. Keep active attempts tied to their frozen snapshots.

## Verify and hand off

- Check ID uniqueness, links, dependency resolution and cycles. Map each acceptance criterion to a check and expected evidence. Distinguish planned checks from observed results. Report unresolved prerequisites and which work they block.
- Return the plan paths or Issue URLs, validation results, open dependencies and next actionable step.
- Show how feature evidence covers the root stopping condition. For Team Runner, include the checked release, validation and any launch prerequisites from the reference.
- For a Codex goal, include an activation prompt referencing the root, execution order and stopping condition. Activate through the session's goal mechanism only when already authorized. Confirm activation, reuse the matching active goal, and set a token budget only if requested.
