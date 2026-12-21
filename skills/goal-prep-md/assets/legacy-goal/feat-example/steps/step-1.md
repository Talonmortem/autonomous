# step-1 — Normalizer

## Result
A normalizer satisfying the shared contract.

## Input contracts
[Shared contract](../../goal-example.md#shared-contract): trim outer whitespace, preserve case,
reject an empty normalized label. Select the actual module/interface from the target project.

## Change boundaries
The existing normalization helper or its smallest appropriate module and focused checks.
No public API, persistence or unrelated validation changes.

## Dependencies
No queued prerequisites; the shared contract must be resolved.

## Acceptance criteria
Outer whitespace is trimmed, case preserved and empty normalized values rejected.

## Checks
Run target-project focused checks for whitespace, case preservation and empty input.
Choose the actual commands from project instructions/profile before dispatch.

## Expected evidence
Focused check logs with commands, environment, results and candidate revision; a mapping from
whitespace/case/empty-input cases to the shared contract. Evidence is empty until execution.
