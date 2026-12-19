# Observations, never gates

ROOT alone records metrics automatically during execution from the checkout root.
No daemon, hooks or telemetry. Use the installed script below (M is shorthand).
Keep metrics.jsonl beside queue.yaml and outside candidate inputs. Never reconstruct
times by starting a replacement timer for completed work.

```sh
M=~/.codex/skills/autonomous-team/scripts/metrics.py
python3 "$M" feat/auction start root-1 coordinator MODEL
python3 "$M" feat/auction start BID-1 implementer MODEL
python3 "$M" feat/auction end BID-1 --orca-session ORCA_CHAT_UUID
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

For each local Orca worker capture its exact orcaSessionId at launch alongside
the interval ID. Pass it to end with --orca-session, including follow-ups.
This reads only the unique thread mapping from the local Orca journal in
read-only mode. For native workers pass --session CODEX_THREAD_UUID. Never use
ROOT's ID for workers, guess by title or time, or attribute concurrent shared work.
For coordinator intervals end automatically uses CODEX_THREAD_ID. Keep the
coordinator interval open through actual work rather than timing one shell command.
Do not attribute waits to tokens.

Check the returned tokens. For unmeasured_ids with verified identity, retry
`python3 "$M" feat/auction measure BID-1 --orca-session ORCA_CHAT_UUID` after
flush or use --session with a verified Codex UUID. This appends only a measurement
for the original closed interval. It cannot overwrite existing usage. Do not
backfill on a read-only stats request. The script checks checkout and counters
under ~/.codex/sessions. Missing or ambiguous sources remain unknown. Only
observations within the interval count. Cached input is included in input.
The journal stores a hashed thread identifier and counts, never prompts.

For stats report elapsed span between observations, summed closed assignment time
(which can overlap), recorded waiting time, open IDs, measured/total runs, observed
input, cached, output and total tokens by role and model, owner requests, repair
batches and fraction of recorded accepted stages without repairs. Cross-check
coverage against the queue. Missing logs, open runs, partial measurements and
unobserved history are unknown. Do not report a complete cost or first-pass rate
for partial history. If recording fails, note the gap and keep working.
