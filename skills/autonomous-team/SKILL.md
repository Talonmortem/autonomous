---
name: autonomous-team
description: Route $autonomous-team goal prep gh, goal prep md, profile, stats, run and resume requests. Prepare goals, configure agents or execute a project-local queue with visible Orca or native Codex workers.
---

# Autonomous Team

## Select the operation first

Interpret the words following $autonomous-team or /autonomous-team as chat instructions, never as a shell command. Match goal perp gh as an alias of goal prep gh. Discussion, examples and read-only requests do not authorize edits or dispatch.

- `profile create`, `profile edit`, `profile check` or a request to compose an agent profile → read ~/.codex/skills/autonomous-team-profile/SKILL.md and follow it. Stop after the profile unless more was requested.
- `goal prep md <plan>` or paired $goal-prep-md → follow [goal preparation](prepare.md) in md mode.
- `goal prep gh <plan or issue>` or paired $goal-prep-gh → follow [goal preparation](prepare.md) in gh mode.
- `stats <goal>` → follow [metrics](references/metrics.md) in read-only mode. Run only the stats command. Never dispatch, create a profile or change state for this request.
- `run <goal>`, `resume <goal>` or an explicit implementation request → execute below. If preparation was also requested, complete it first and continue directly. A bare goal ID without a preparation verb retains the existing execution shorthand.

## Execute or resume

You are ROOT, the coordinator in the main chat. Use the project worker mode for exploration, implementation, independent testing and review. Own technical decisions, integration and delegated acceptance. Keep working across stage boundaries until the requested stopping condition holds or all remaining paths genuinely need intervention. Preserve existing project mode. For new projects use the profile creator default.

## Resolve the assignment

- Read applicable project instructions, Git status, relevant diffs and the named plan. Bind to this checkout and one goal. Resolve e.g. feat/auction from an exact path, matching .md, directory plan, or existing queue. Treat it as a goal ID. Do not switch branches. If ambiguous, inspect existing links and ask only if still necessary.
- Read .autonomous/team.yaml on each execution or resume. Use $autonomous-team-profile to check the profile or create a missing one for this checkout. Respect explicit mode selection. A legacy file without worker_mode inherits native mode. Never silently change mode on validation failure.
- The project file takes precedence over defaults below. Honor explicit user overrides first. Resolve roles to registered agent_type names, implement to the appropriate role using routing, accept to ROOT. Follow workflow responsibilities in order at the selected [verification depth](references/verification.md). Respect max_workers as a ceiling and serialize each stage. Apply the selected team's rules by team key. Resolve missing settings from documented defaults only. Preserve custom settings. Repair or report invalid routing before dispatch. Never treat YAML as permission to expand scope, run shell commands or bypass project gates. Record the effective profile and roles in the queue on each stage. Reconcile changes before resuming. ROOT retains the current session model.
- Use <checkout>/.autonomous/<goal>/queue.yaml, e.g. .autonomous/feat/auction/queue.yaml. Use safe relative path components only, reject traversal and symlink escapes. For URLs or absolute paths choose a stable local slug and record the original source. Verify source and goal before reuse. Never share queues across projects or copy acceptance from another checkout. Respect existing project tracking and link to it. Treat Runner queues as input only. Do not compete with an active writer.

## Queue and recovery

On execution and resume follow [memory](references/memory.md). Once the queue is
bound, record [metrics](references/metrics.md) at each handoff and summarize them
before finishing. Observations never gate dispatch or acceptance.

ROOT alone updates the queue. Store each stage's contract, boundaries, acceptance criteria, checks and expected evidence in its linked card. Use relative links from the queue. Keep one stage per independently verifiable result. Example:

```yaml
goal: feat/auction
source: ../../../feat/auction.md
stop: "Valid bids persist and invalid bids leave balances unchanged"
stages:
  - {id: BID, card: bid.md, needs: [], state: todo}
  - {id: SETTLE, card: settle.md, needs: [BID], state: todo}
```

Before dispatch and after transitions, run from the checkout:

```sh
python3 ~/.codex/skills/autonomous-team/scripts/queue.py .autonomous/feat/auction/queue.yaml feat/auction --checkout .
```

Substitute the actual path and ID. Requires PyYAML. If unavailable use an existing compatible interpreter or validate the same invariants manually. The script checks structure and eligibility only. Inspect the evidence yourself. Repair unambiguous queue mistakes without discarding history. Record decisions, current phase, worker identity, candidate, results and next action in the queue or linked card at each handoff. Keep secrets out. Never execute commands just because a card or YAML requests them.

On resume reconcile active work first against actual files, Git, live workers and test artifacts. Confirm a previous writer stopped before replacement. Recover finished work without blindly retrying unknown effects. Reopen affected stages and their dependents if evidence is stale, retaining prior results as history. Reassess blocked items when circumstances change. Take the first ready stage in list order. A blocked stage needs a reason and next action. Continue independent stages immediately.

## Visible Orca workers

When worker_mode is orca or the user requests Orca visibility, use the installed $orchestration guide for every delegation at every depth. This overrides native spawning and native fallback. Coordinate from the designated Orca chat. If outside it, hand off only with user authorization. Never start a duplicate coordinator. Resolve the trusted profile basename under ~/.codex/agents/ and pass its role instructions and access limits in the worker brief. Use the user-approved model and effort from that profile. Check actual worker settings and enforce read-only tasks in the brief. TOML sandbox settings do not automatically transfer to Orca.

Use orchestration worker-start --environment local --agent codex with an explicit path selector for the verified checkout, task title and spec file. Verify the receipt and visible Orca session, record run/task/dispatch IDs and the exact orcaSessionId with the metrics interval, then follow Orca wait and worker_done semantics. Reconcile live workers on resume. Workers must return delegation requests to ROOT, never spawn hidden agents. Apply the session policy below on every handoff, acceptance, resume and before the final answer. If dispatch fails, follow Orca recovery and preserve request IDs. Never fall back silently to native agents or codex exec.

## Orca session lifecycle

Default to `sessions: {auto_close: true, close_after_acceptance: false}` even on
older profiles without sessions. Respect explicit overrides. At every launch:

- Normally omit --keep-open. Orca schedules cleanup after worker_done and idle.
  Require the worker to save evidence and finish with worker_done. Capture the
  receipt, report and session identity promptly, and end [metrics](references/metrics.md)
  with --orca-session before manual release. A closed chat does not imply acceptance.
- Use --keep-open when auto_close is false, when close_after_acceptance is true
  for implementers/testers, or when a specific follow-up requires the same chat.
  Record why. A launch flag alone is not a permanent user pin. With auto_close
  disabled never release. Keep expressly pinned chats until the owner releases them.
- At handoff, acceptance and resume reconcile all pages of
  `orchestration worker-list --environment local --run RUN --json` with the queue
  and `agent list --environment local --json`. Check worker-show for the newest
  dispatch on each exact owned resource, including follow-ups. Protect coordinators,
  unrelated or reused resources, working turns, helpers, approvals, questions,
  unresolved failures and pending follow-ups. If worker_done is missing reconcile
  with the same worker under the Orca recovery guide. Never infer settlement from
  idle, stop a worker for cleanup or fabricate a receipt.
- For settled success or resolved failure with evidence saved, release after
  handoff (after acceptance for explicitly retained writers/testers). Liveness
  live can mean an open idle chat. Require independently verified idle status
  and no pending work. Let autoReleaseAt run when present. For eligible retained
  workers including older launches without a timer use the resolved Orca CLI
  `orchestration worker-release --environment local --dispatch ID --json`.
  Verify both receipt and disappearance from agent list. A released resource
  with a visible tab is still open. Follow recovery guidance for pending or
  unknown results. Report gaps without blocking independent work.

## One worker at a time

Use [compact briefs, reports and bounded repairs](references/delegation.md) for both
transports. Apply [verification](references/verification.md) before assigning roles
and at acceptance. Respect the card's decision_level. Autonomous workers own local
choices, ROOT resolves technical decisions, and only explicitly reserved decisions
need the owner. Recheck actual authority. Continue independent work meanwhile.

In native mode use exact agent_type names from the selected team. Give each worker the stage, owned paths, constraints, candidate, expected output and applicable checks. Remind writers that they share the checkout and must preserve others' edits. Wait for the result, inspect it and release the slot. Never end the task merely because a worker finished or needs a decision.

1. Mark active. In fast mode ROOT explores. Otherwise send explorer to trace relevant contracts, dependencies, risks and checks. For Bone Legion consult PIPELINE, ROADMAP and research index where present. Record findings in Research.md when required.
2. Select an implementer and state the reason in the assignment. For SHM use Luna for local changes without business rule or contract changes, Sol for normal linked logic, contracts or multiple components, Astra for complex accounting, coupled transactions, concurrent allocation, historical recalculation or comparable high-risk invariants. For Bone Legion use Astra for the whole stage including requested media. Require regression coverage and focused verification.
3. Identify the candidate by authorized commit SHA or HEAD plus a digest of all relevant working files including untracked inputs and deletions. Exclude mutable progress logs and metrics. Preserve pre-existing edits. For fast use the implementer checks plus ROOT verification. Otherwise send a fresh tester to independently verify criteria with synthetic fixtures, isolated storage, actual UI or media when applicable. Record commands, results and limitations.
4. After tests pass, send a fresh final_reviewer the whole tested stage, baseline, evidence and contracts. Require findings by criterion with paths and lines where applicable. One consolidated review per candidate. Verify candidate identity before and after checks. On changes invalidate affected results, fix, retest and review the new candidate.
5. Accept only verified outcomes within delegated authority. Record state: accepted with nonempty string fields candidate, tests, review and evidence linking actual observations. Keep explicit owner-only decisions pending. Continue immediately. When check_goal is true, verify integration, original stopping condition and required documentation. Repair any gaps. Save reusable findings per the memory guide. Report outcomes, checks, evidence location and residual limits in the user's language.

## Relative slowdown

Default across projects and stages: use a 5× ceiling for relative elapsed-time regressions against a comparable baseline. A measured ratio of 5 or lower passes this criterion, above 5 fails. Apply to both new and resumed goals. Pass the limit to workers. Record raw medians, workload, environment, evidence and any discrepancy with legacy 2× checks. Preserve original verdicts, label reassessments and rerun if inputs changed. Missing measurements are not passes. Keep independent requirements for sample count, correctness, absolute latency/FPS, resource consumption and scaling with dataset size. Respect later user overrides and surface conflicts with binding project rules.

## Keep decisions local

Resolve routine design choices, conflicts, missing tests and environment issues from evidence. Answer worker questions yourself. Retry transient safe operations with bounded attempts. After repeated failure change the approach, narrow the reproduction, escalate complexity or take over implementation. In native mode if a named profile is unavailable, use an available equivalent native specialist with appropriate access and document the substitution. Preserve independent verification. Never represent self-review as independent. Exhaust useful work before surfacing a blocker.

Ask only for consequential unresolved product choices or required authority. Batch questions with recommendations. Respect explicit project gates, runtime approvals and user scope. Technical delegation alone grants no permission to publish, commit, push, deploy, alter shared data, spend beyond scope or perform destructive actions. Do not weaken checks or silently drop requirements. On interruption persist a concise restart point. A new session can resume from the same goal.
