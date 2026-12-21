---
name: goal-prep-md
description: Prepare a multi-feature goal as Markdown plans and an Autonomous Team YAML queue with a testable stopping condition. Use for local goal planning or continuation.
---

# Goal preparation in Markdown

Use the installed `autonomous-team` skill and its `prepare.md` in md mode. Locate the skill through the current session or the sibling `autonomous-team` directory. The preparation guide owns the plan format, acceptance criteria and queue schema.

Read the applicable project instructions, checkout status and existing plans. Preserve stable IDs, decisions, accepted evidence and queue state when continuing work. Prepare the root and feature plans, their progress journals and `.autonomous/<goal>/queue.yaml` using the guide. Use the [local example](references/minimal-example.md) for plan content when needed.

Validate the queue with `autonomous-team/scripts/queue.py` from the verified checkout and report paths, ready and blocked stages, unresolved decisions, checks and the observable stopping condition. Preparation ends with the validated plan unless execution was explicitly requested. In that case continue with `$autonomous-team run <goal>` or resume the existing execution.
