---
name: autonomous-team-profile
description: Create, adapt or validate a project's .autonomous/team.yaml and requested autonomous-* Codex worker profiles. Use directly or via $autonomous-team profile. Does not start a goal.
---

# Autonomous Team profiles

Work in the verified project root. Inspect applicable instructions, status and existing profile, templates, registered roles and matching TOMLs. For discussion or Plan Mode only present the proposed mapping. For check requests perform read-only validation. Never dispatch agents, create queues, switch branches or modify unrelated projects.

For creation choose shm for software or bone_legion for art unless directed otherwise. Default new profiles to visible Orca workers. Use native only on explicit selection. From the checkout run:

```sh
python3 ~/.codex/skills/autonomous-team-profile/scripts/team_profile.py create --team shm --mode orca
python3 ~/.codex/skills/autonomous-team-profile/scripts/team_profile.py check
```

Requires Python 3.11 and PyYAML. The helper resolves templates next to the installed autonomous-team skill. Existing files are never overwritten by create. If present, compare and reuse. For a requested edit change only specified fields, preserve comments, custom routing and extra roles, and validate again. A team-only file inherits its template. An explicit roles map replaces the entire roster. Leave ongoing assignments intact. ROOT is the current chat. Report any requested coordinator model or effort differing from the session, never claim that changing YAML switches the current model.

When requested to create an individual worker, reuse an exact matching role where possible. Otherwise derive a distinct autonomous-<role>-<model>-<effort>.toml in ~/.codex/agents from the closest trusted role. Verify model, provider and effort against local configuration and the user's choices. Use exclusive creation. Set name to the filename stem, describe scope and expected evidence, prohibit recursive delegation and Git writes. Preserve existing approval controls. Use read-only for exploration/review and workspace-write for implementers or tests requiring disposable fixtures. Do not copy secrets or arbitrary project instructions to global TOML. Reference the new name in the requested project's role map. Keep an implementer routing rule for each complexity tier. Confirm native registration separately when execution is requested. Orca needs explicit role briefs, model and effort from the resolved role.

For Orca, inherit sessions.auto_close=true and sessions.close_after_acceptance=false even for older profiles. Preserve explicit boolean overrides. Explain that Orca automatically closes settled workers unless retention is configured according to $autonomous-team. Keep users, coordinators, active and unresolved chats protected regardless of profile. Profile creation and checks never close chats.

For adaptive checks see the sibling autonomous-team/references/verification.md.
Report verification.minimum (fast by default). This is a floor, never a forced
downgrade. Keep the complete workflow and roster even for fast tasks. Preserve
project-specific gates and explicit independent testing requirements.

Return the session settings, path, effective mode, role/model/effort mapping, routing, validation outcome and any runtime limitations.
