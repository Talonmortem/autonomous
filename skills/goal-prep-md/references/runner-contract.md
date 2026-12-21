# Team Runner planning contract

A new goal has one root `Queue.json` containing `schema_version: 1` and an ordered `queue`.
Each feature has `id`, a goal-relative directory `path`, `depends_on`, and ordered `items`.
Each item has `id`, `task`, `depends_on` and a feature-relative `step_card`. Use
`steps/<item-id>.md` for cards. Use `owner: "пользователь"` for work that requires a user owner.
IDs use letters, digits, dots, underscores or hyphens and start with a letter or digit.
Feature IDs are unique across the goal. Item IDs are unique within their feature.
Use qualified `feature/item` identifiers in handoffs.
Keep route proposals and model settings separate from Queue.json. Put the facts needed for routing
in the Markdown card and hand off the compatible Runner profile separately.

Feature dependencies name features. Item dependencies resolve a local ID, then a feature ID,
then a qualified item ID. All items also wait on their feature's dependencies. The queue
order breaks ties among available items. The Runner validator checks existing paths, card
sections, dependency references and cycles. Run it after changing a plan before its first launch.

Each stage item uses `check_scope: "stage"`, the checkout-relative `gate_roots` and the actual
`gate_command` argument list from the project profile. A feature may use `stage_gate` to name
its required local stage item. Give the stage item explicit dependencies on the work it verifies.
During execution the coordinator writes `stage-gate.json` in the attempt with `path` and
`manifest` relative to that attempt and `sha256` from `team-runner manifest create`. Cite it in
`acceptance.md`. Runner checks the manifest, result and logs and records acceptance in its own state.

Runner saves the queue and card texts at first launch and reuses them across retries, resumes and
changes of selection for that goal. A different execution queue requires a separate goal directory.
Continue editing `Progress.md` with decisions, blockers and evidence links. Runner opens feature
dependencies only after accepting every item, including required stage gates. The coordinator
covers feature-level criteria in the report for the item that closes the feature.
