"""Optional project-local observations. Only ROOT writes. Never dispatch or gate work."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from uuid import UUID

import yaml

FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")


def timestamp(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("missing timezone")
    return dt.timestamp()


def usage(session, start, end):
    """Read only an exact, unique local Codex session. Never persist its contents."""
    folder = Path.home() / ".codex/sessions"
    file, = folder.rglob(f"rollout-*-{UUID(session)}.jsonl")
    if file.is_symlink() or not file.resolve().is_relative_to(folder.resolve()):
        raise ValueError("unexpected rollout path")
    with file.open() as stream:
        meta = json.loads(next(stream))
        header = meta["payload"]
        if (meta["type"] != "session_meta" or header["id"] != session
                or Path(header["cwd"]).resolve() != Path.cwd()):
            raise ValueError("wrong session or checkout")
        previous = baseline = None
        for line in stream:
            if '"token_count"' not in line:
                continue
            event = json.loads(line)
            payload = event["payload"]
            if event["type"] != "event_msg" or payload.get("type") != "token_count":
                continue
            at = timestamp(event["timestamp"])
            info = payload.get("info")
            if not info or at > end:
                continue
            total = [info["total_token_usage"][key] for key in FIELDS]
            if any(type(n) is not int or n < 0 for n in total):
                raise ValueError("invalid counter")
            if at < start:
                previous = total
                continue
            if baseline is None:
                if previous is None:
                    if timestamp(header["timestamp"]) < start:
                        raise ValueError("missing starting counters")
                    previous = [0] * len(FIELDS)
                baseline = previous
            delta = [a - b for a, b in zip(total, previous)]
            if any(delta) and (min(delta) < 0 or delta != [
                info["last_token_usage"][key] for key in FIELDS
            ]):
                raise ValueError("counter reset or incomplete usage")
            previous = total
        if baseline is None or previous == baseline:
            raise ValueError("no observed usage")
        return dict(zip(FIELDS, [a - b for a, b in zip(previous, baseline)]))


def runs(events):
    opened = {}
    last_end = {}
    for event in events:
        key = event["id"]
        if event["kind"] == "start":
            if key in opened:
                raise ValueError("duplicate assignment")
            opened[key] = dict(event)
        elif event["kind"] == "end":
            row = opened[key]
            if "end" in row or event["at"] < row["at"]:
                raise ValueError("invalid or duplicate end")
            if event.get("session_key"):
                session = event["session_key"]
                if row["at"] < last_end.get(session, 0):
                    raise ValueError("overlapping session usage")
                last_end[session] = event["at"]
            row.update(end=event["at"], tokens=event["tokens"])
        elif event["kind"] not in ("owner", "repair", "accept"):
            raise ValueError("unknown event")
    return opened


def summary(rows):
    measured = [row["tokens"] for row in rows if row.get("tokens")]
    return {
        "runs": len(rows),
        "open": sum("end" not in row for row in rows),
        "closed_run_seconds": round(sum(
            row["end"] - row["at"] for row in rows if "end" in row
        ), 2),
        "runs_with_usage": len(measured),
        "observed_tokens": {
            key: sum(item[key] for item in measured) for key in FIELDS
        } if measured else None,
    }


def stats(events):
    items = runs(events)
    result = {"open_ids": [key for key, row in items.items() if "end" not in row]}
    workers = [row for row in items.values() if row["role"] != "wait"]
    result["overall"] = summary(workers)
    for field in ("role", "model"):
        grouped = defaultdict(list)
        for row in workers:
            grouped[row[field]].append(row)
        result["by_" + field] = {key: summary(rows) for key, rows in grouped.items()}
    waits = [r for r in items.values() if r["role"] == "wait" and "end" in r]
    result["recorded_wait_seconds"] = summary(waits)["closed_run_seconds"] if waits else None
    result["elapsed_seconds"] = round(events[-1]["at"] - events[0]["at"], 2) if events else None
    result["observations"] = len(events)
    result["owner_requests"] = sum(e["kind"] == "owner" for e in events)
    repairs = [e["id"] for e in events if e["kind"] == "repair"]
    accepted = {e["id"] for e in events if e["kind"] == "accept"}
    result["repairs"] = len(repairs)
    result["accepted_stages"] = len(accepted)
    result["first_pass_fraction"] = (
        len(accepted.difference(repairs)) / len(accepted) if accepted else None
    )
    if not events:
        for key in ("repairs", "owner_requests", "accepted_stages"):
            result[key] = None
    return result


def journal(goal):
    if any(part in ("", ".", "..") for part in goal.split("/")):
        raise ValueError("unsafe goal")
    directory = Path.cwd() / ".autonomous" / goal
    queue = directory / "queue.yaml"
    log = directory / "metrics.jsonl"
    if (queue.resolve(strict=True) != queue or log.is_symlink()
            or (log.exists() and (not log.is_file() or log.stat().st_nlink != 1))):
        raise ValueError("symlinked goal or journal")
    data = yaml.safe_load(queue.read_text())
    if not isinstance(data, dict) or data.get("goal") != goal:
        raise ValueError("wrong goal")
    return log


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("goal")
    commands = parser.add_subparsers(dest="kind", required=True)
    commands.add_parser("stats")
    for name in ("start", "end", "repair", "owner", "accept"):
        command = commands.add_parser(name)
        command.add_argument("id")
        if name == "start":
            command.add_argument("role")
            command.add_argument("model")
        if name == "end":
            command.add_argument("--session", help="Codex thread UUID for this interval only")
    args = parser.parse_args()
    try:
        file = journal(args.goal)
        raw = file.read_text() if file.exists() else ""
        events = [json.loads(line) for line in raw.splitlines()]
        if args.kind == "stats":
            print(json.dumps(stats(events), indent=2))
            return
        event = {"kind": args.kind, "id": args.id, "at": datetime.now(timezone.utc).timestamp()}
        if args.kind == "start":
            event.update(role=args.role, model=args.model)
        if args.kind == "end":
            row = runs(events)[args.id]
            event["tokens"] = None
            if args.session:
                try:
                    session = sha256(str(UUID(args.session)).encode()).hexdigest()
                    if any(e.get("session_key") == session and e["at"] > row["at"]
                           for e in events):
                        raise ValueError("session overlap")
                    event["tokens"] = usage(args.session, row["at"], event["at"])
                    event["session_key"] = session
                except (OSError, TypeError, ValueError, KeyError, StopIteration, AttributeError):
                    event["usage_unavailable"] = True
        runs(events + [event])
        with file.open("a") as stream:
            if raw and not raw.endswith("\n"):
                stream.write("\n")
            stream.write(json.dumps(event) + "\n")
        print(json.dumps(event))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, yaml.YAMLError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
