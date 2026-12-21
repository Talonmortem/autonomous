---
name: goal-prep-gh
description: Prepare a multi-feature goal as linked GitHub Issues or local Issue drafts and an Autonomous Team YAML queue. Use for GitHub goal planning or continuation.
---

# Goal preparation in GitHub

Use the installed `autonomous-team` skill and its `prepare.md` in gh mode. Locate the skill through the current session or the sibling `autonomous-team` directory. The preparation guide owns the plan format, acceptance criteria and queue schema.

Read applicable project instructions, existing plans, the checkout and verified Issue links. Preserve stable plan IDs, decisions, accepted evidence and queue state. Prepare local root and feature drafts with stable IDs and dependencies, then create `.autonomous/<goal>/queue.yaml` as described in the guide. For explicitly authorized GitHub publication follow `autonomous-team/references/github-issues.md`: reconcile existing Issues, publish in dependency order, verify backlinks and preserve local cards for execution. Without publication authorization keep local drafts.

Validate the queue with `autonomous-team/scripts/queue.py` from the verified checkout. Report the draft paths or verified Issue URLs, ready and blocked stages, unresolved decisions, checks and stopping condition. Preparation ends with the validated plan unless execution was explicitly requested. In that case continue with `$autonomous-team run <goal>` or resume the existing execution.
