# Prepare an existing Team Runner cascade for GitHub

Use this workflow to move an active cascade to a private GitHub Project and Orca worktrees.
The local snapshot determines requirements, checks, authority and dependency readiness.
GitHub Issues mirror the approved cards, native dependencies and current Runner status.
The pilot uses fixed Cascade routing with mode `off`. Adaptive profiles are used by registered Runner executions.

## 1. Inspect the source and design the graph

- Record the registered project and workspace UUIDs, canonical checkout, source execution UUID and feature ID, exact integration base and candidate HEAD. Inspect the local acceptance receipts, clean Git trees and journaled operations. Record outstanding effects and missing prerequisites.
- Prepare a new goal directory. Carry over stable qualified IDs, accepted input SHAs, references to prior acceptance, boundaries, checks and expected evidence. Keep owner-only work at the end. An accepted input stays in the graph with its SHA and local acceptance proof. Verify the GitHub commit link if it will appear in an Issue.
- Expand feature dependencies to item dependencies when needed. Separate independently runnable work when contracts and files permit it. Use explicit joins for shared contracts and downstream acceptance. Check cycles and list the initial ready cards. Account for the Runner limit of two technical cards in flight, one active worker role per card and sequential integration.
- Use item checks for the pilot, with owner-only cards marked `owner: "пользователь"`. Give each technical card a `cascade-verification` block containing `extra_inputs` and `checks`. Use the project commands and add `"heavy": true` on commands that need the shared resource lock. Define mandatory manual evidence, its scope and types, plus exact asset paths and other prerequisites that can block a card.

## 2. Prepare and review the approval snapshot

Create `Pilot.json` next to the validated `Queue.json` and Markdown cards. Use actual identifiers and full Git SHAs.

| Key | Contents |
| --- | --- |
| `schema_version` | `1` |
| `repository` and `title` | Exact private GitHub `OWNER/REPO` and Project title |
| `source_execution` and `source_feature` | Active Cascade UUID and its Runner feature ID |
| `base` and `head` | Integration tip and distinct candidate commit |
| `seed` | Qualified key of the ready card that adopts the candidate |
| `completed` | Qualified keys mapped to locally accepted and integrated SHAs |
| `evidence` | Qualified keys mapped to lists of required evidence names |
| `recordings` | Optional mapping from card keys to evidence names requiring video |
| `historical` | Optional exact `fingerprint` and absolute `fixtures` directory backed by the source journal and provenance |

Run `team-runner validate-queue <goal-directory>` with the chosen release. Review the graph against the source cards and confirm every downstream gate has observable checks. The reviewer must be able to identify the source, first ready cards, seed integration order, exact evidence requirements and the owner stopping condition. Present those facts and paths for approval when the user requested a draft.

## 3. Hand off the approved plan

Check `team-runner github-pilot --help` in the selected release. Use one request UUID for the
whole pilot. Confirm the approved fixed route and mode before recording the snapshot. If the command
is unavailable, identify the release mismatch as a handoff blocker.

Use `team-runner-ops` for authorized snapshot recording, publication, cutover and launch. Carry
the approved directory, project and workspace UUIDs, pilot request and source execution UUIDs,
base and candidate SHA, checked Runner release and verifier image, first ready cards, missing
prerequisites and owner gate. The operator records the snapshot digest before publication
and uses the same UUID to reconcile the approved graph with the private board and source Cascade.
