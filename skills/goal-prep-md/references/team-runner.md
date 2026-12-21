# Prepare a Team Runner goal

Use this reference when the user asks for Team Runner preparation. Local planning can proceed
before registration. For a handoff, name the selected workspace, project and profile when known,
and report unresolved inputs.

## Choose the execution path

| Target | Planning and handoff |
| --- | --- |
| Runner in a registered workspace | Use the native queue below, or continue its existing Tasks.json. Use a saved JSON profile or an approved YAML workflow with `execute --config`. Adaptive v4 uses `route`. |
| Standalone Orca coordinator | Use native Queue.json, a fixed v3 profile, `queue snapshot` and the coordinator journal. Hand off to `orca-goal-manager`. |
| Fixed Cascade or GitHub and Orca pilot | Select the fixed route with mode `off`. Follow the selected cascade or pilot contract. Hand operations to `team-runner-ops`. |

Do not convert an active execution's queue, profile, or state during preparation. Verify the selected
CLI's help and capabilities. The ability to validate a queue does not authorize launching it.

## SHM

For an approved SHM goal, prepare the local queue for Team Runner with the project YAML in `enforce`. A newly registered worktree inherits `cutover-v4.yaml`. Record the project, target worktree and effective profile in the handoff, and verify the mode with `route show` once registered. If the plan is in GitHub, map each Issue to stable queue item keys. For an authorized launch, hand off to `orca-goal-manager` with the Runner path. Дефолт SHM (`docs/workflow-yaml.md#дефолт-проекта-для-новых-worktree` in the Team Runner repository) · Оператор Team Runner (`.agents/skills/team-runner-ops/SKILL.md` in the Team Runner repository)

## Native queue

Start with the [goal and Queue.json template](../assets/goal/Queue.json) and the
[step card template](../assets/step-card.md). Keep requirements, checks and evidence in Markdown.
Use the [Runner contract](runner-contract.md) for paths, dependency resolution, stage gates
and snapshots. Start with the project's actual contracts and check commands. State whether a
coordinator can close a feature and which evidence it must present. ROOT retains final goal
acceptance and shared contract decisions.

Check the prepared tree with the selected Runner release:

```sh
team-runner validate-queue <goal-directory>
```

For an existing legacy goal, retain `Tasks.json` and its historical layout. Run the bundled
read-only validator:

```sh
python3 <skill-dir>/scripts/validate_goal.py <goal-directory>
```

Keep the existing statuses and evidence. Runner owns execution state, snapshots and acceptance
receipts. Report the initial ready items using qualified IDs and link any unresolved contracts.

## Adaptive v4 inputs

V4 changes the workspace profile and routing policy. Native `Queue.json` still uses schema 1.
Put these facts in the Markdown cards alongside the contracts and checks:

- Scope and expected paths, affected contracts, risk and project-specific defect classes.
- Evidence that bounds uncertainties. State the owner's decision and the work it blocks when a requirement conflicts.
- In routing policy 2, give the concrete reason for architecture work where applicable: ambiguity,
  a large module, fundamental architecture, storage model, transactional invariants, contract
  conflict, or a large refactor. Describe the expected decision, invariants, constraints, defect
  classes and verification scenarios. The coordinator turns these facts into `architecture_triggers`.
- Independent checks for one frozen candidate, required early review and exact stage gate commands.
  For a recurring defect, describe the reproducible scenario, violated contract and failed approaches.

Check the intended profile separately with `team-runner route show --project PROJECT --workspace WORKSPACE`
and `team-runner route preview --config PROFILE.yaml --input PROPOSAL.json` when those inputs are available.
Use the selected release's `docs/adaptive-routing.md` for the proposal schema and model capabilities.
Report the profile version, policy version, intended mode, missing model capabilities and any
operator prerequisites. The operator applies profiles and starts a registered goal using `execute`
after authorization. A prepared Markdown plan does not change a workspace's settings.

## YAML workflow and role permissions

Use `format: team-runner/workflow-v1` for an approved Runner-owned process. Define the root, role instructions, primary/reserve settings, delegation and rework edges, and pass limits. Assign each Codex node `permissions.checkout` and `network_access`. Check and review roles can use `read-only` while writing evidence in the attempt directory. Validate with `team-runner workflow compile --input PROCESS.yaml`, then include the YAML path in the handoff for `execute --config`. Keep the approved queue and role workflow in their own files. Workflow format (`docs/workflow-yaml.md` in the Team Runner repository)

For a transition, use the last accepted SHA, remaining queue and original evidence links. Specify the approved YAML and the target workspace. For a fresh `execute --config` after a recorded execution, use a separate registered checkout. In Orca, `Full list` and the expanded coordinator show active child sessions. Runner closes the child terminal after accepting `worker_done` and retains the receipt. Transition guide (`docs/workflow-yaml.md#переход-на-yaml` in the Team Runner repository)

## GitHub and Orca pilot

When the user requests a staged transfer of an active Cascade, follow the
[pilot preparation](github-pilot.md) to prepare local `Queue.json`, Markdown cards and `Pilot.json`.
Verify the selected release with `team-runner github-pilot --help`. If the command is unavailable,
report the release mismatch and which operations it blocks. Hand authorized snapshot recording,
publication, transfer or launch to `team-runner-ops` with the same request UUID throughout.
