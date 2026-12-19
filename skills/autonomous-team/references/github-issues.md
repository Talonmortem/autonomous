# GitHub Issue operations

## Resolve the target

Use the supplied Issue URL or an unambiguous GitHub `OWNER/REPO`, such as the confirmed
repository for the current checkout. Resolve URLs to their repository and Issue number and
verify the target by reading it. Use the GitHub connector for repository reads, Issue search,
fetch, create and update. If an operation is unavailable there, use `gh issue` only when its API
is reachable with the required authorization. Set `--repo OWNER/REPO` explicitly for every CLI
call and use `--body-file` for create or edit.

## Preserve identity

Before an authorized create, assign a stable plan ID and derive a search token from its
repository, plan and card identity. For single-hyphen kebab-case IDs, use forms such as
`prep-task-trim-labels`, `prep-goal-labels`, and `prep-feature-labels--core`. The double
hyphen separates the goal ID and feature ID. Use an unambiguous encoding for existing IDs.
Put the token in a searchable line such as `Plan ID: prep-feature-labels--core` and include
an exact marker such as `<!-- codex-prep:prep-feature-labels--core -->` in the Issue body.
Reuse the same marker across title edits, continuation and retries. Retain the plan ID, marker
and any observed Issue number in the draft or existing plan until reconciliation is complete.

Search the target repository across open and closed Issues, using the search token and the
planned title if needed. Fetch candidates and match the exact marker, repo and intended scope.
Reuse a unique confirmed match. Surface conflicts or duplicate matches for resolution. When an
older continuation has no marker, use its confirmed Issue URL or existing links and preserve
the Issue identity. Review the current body before editing and preserve checklist state,
decisions, evidence and unrelated text.

## Write and verify

For each authorized creation or update, fetch the resulting Issue by number and verify the
canonical URL, body, state and relevant links. If a write response contains a number but the
immediate read fails, retain the number and reconcile by reading it.

If the result of creation is uncertain, keep the original marker and search the same repository
for it before considering any retry, even if switching tools. Read candidates and verify the
exact marker. One verified match records the original effect. Multiple matches block work that
requires that Issue. A failed search or no matches can reflect delayed visibility. Use bounded
read-only rechecks and leave an unresolved result pending with its repository, marker and known
Issue number, if any. Preserve that pending record across sessions. Reconcile it before
entering the normal create path, including after a title change or a tool switch. A new
create is safe only when reliable evidence confirms the earlier
request had no effect, after reconciling the marker. Report confirmed URLs and blocked writes
when publication is partial.
