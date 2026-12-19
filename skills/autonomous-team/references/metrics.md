# Observations, never gates

ROOT alone records metrics automatically during execution from the checkout root.
No daemon, hooks or telemetry. Use the installed script below (M is shorthand).
Keep metrics.jsonl beside queue.yaml and outside candidate inputs. Never reconstruct
times by starting a replacement timer for completed work.

```sh
M=~/.codex/skills/autonomous-team/scripts/metrics.py
python3 "$M" feat/auction start root-1 coordinator MODEL
python3 "$M" feat/auction start BID-1 implementer MODEL
python3 "$M" feat/auction end BID-1 --session CODEX_THREAD_UUID
python3 "$M" feat/auction repair BID
python3 "$M" feat/auction owner question-1
python3 "$M" feat/auction start pause-1 wait unknown
python3 "$M" feat/auction end pause-1
python3 "$M" feat/auction accept BID
python3 "$M" feat/auction end root-1
python3 "$M" feat/auction stats
```

These illustrate separate events. Record only actual events. Start one coordinator
interval on entry to execution, one interval per assignment before dispatch and
explicit wait intervals for idle periods, external blockers or approvals. End each
once on return, before releasing a worker, pausing or handing off. Use unique IDs
across resumes. Read stats and reconcile open IDs before resuming. Leave unknown
endpoints open, do not charge a later resume as work. Record actual role and model
or unknown. Log repair once per batch before redispatch, owner once per request
and accept per stage at acceptance. Use stable stage IDs for repair and accept.

For end, pass only a verified local Codex thread UUID dedicated to this interval,
never an Orca session ID. Omit --session if unavailable, shared concurrently or
ambiguous. For ROOT use CODEX_THREAD_ID only after confirming identity. The script
reads matching counters under ~/.codex/sessions for this checkout. It attributes
observed usage by timestamp, cannot include later flushes or the final response,
and stores a hashed thread identifier to detect overlapping intervals, never prompts. Cached input is part of input. Do not add it twice.

For stats report elapsed span between observations, summed closed assignment time
(which can overlap), recorded waiting time, open IDs, measured/total runs, observed
input, cached, output and total tokens by role and model, owner requests, repair
batches and fraction of recorded accepted stages without repairs. Cross-check
coverage against the queue. Missing logs, open runs, partial measurements and
unobserved history are unknown. Do not report a complete cost or first-pass rate
for partial history. If recording fails, note the gap and keep working.
