# step-2 — Caller integration

## Result
The existing caller uses the normalizer and retains its validation error behavior.

## Input contracts
[Shared contract](../../goal-example.md#input-contracts): trim outer whitespace, preserve case,
reject an empty normalized label. Select the actual module/interface from the target project.

## Change boundaries
The existing input boundary and its focused caller checks.
No public API, persistence or unrelated validation changes.

## Dependencies
step-1: the normalizer and its focused evidence.

## Acceptance criteria
The existing caller normalizes labels once and exposes the established validation error for empty input.

## Checks
Run target-project caller checks for valid and invalid labels and the applicable stage checks.
Choose the actual commands from project instructions/profile before dispatch.

## Expected evidence
Focused check logs with commands, environment, results and candidate revision; a mapping from
whitespace/case/empty-input cases to the shared contract. Evidence is empty until execution.
