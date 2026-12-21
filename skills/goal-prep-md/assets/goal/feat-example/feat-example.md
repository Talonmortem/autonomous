# Normalizer and caller

## Result

The existing caller normalizes labels through the agreed helper.

## Input contracts

Use the [shared contract](../goal-example.md#input-contracts).

## Change boundaries

The helper, caller and their focused project checks.

## Dependencies

Implement [step-1](steps/step-1.md), then integrate it in [step-2](steps/step-2.md).

## Acceptance criteria

The helper trims labels and preserves case. The caller retains the established validation
error for whitespace-only labels.

## Checks

Use focused checks for the helper and caller as specified in the cards.

## Expected evidence

The closing item report links the check results and revision for both items. ROOT reviews
these against the goal stopping condition.
