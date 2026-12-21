# Label normalization example

## Result

Normalize labels at the existing boundary.

## Input contracts

Trim outer whitespace, preserve case and reject an empty normalized value with the existing
validation error. Preserve the public interface.

## Change boundaries

The normalizer, existing caller and focused project checks. Preserve storage and dependencies.

## Dependencies

Feature order is [CORE](feat-example/feat-example.md). `CORE/step-2` needs the normalizer from
`CORE/step-1`. The declared queue is in [Queue.json](Queue.json).

## Acceptance criteria

1. The normalizer trims labels and preserves case.
2. The existing caller uses the normalizer and preserves the validation error for empty labels.

## Checks

Use the focused normalizer and caller cases from the project profile. The two step cards
identify which cases they cover.

## Expected evidence

Command results and candidate revision from both items. The coordinator presents the feature
evidence in the closing item report. ROOT accepts the goal when both criteria are confirmed
on the accepted revision.

## Stopping condition

Both acceptance criteria have verified evidence on the accepted revision.
