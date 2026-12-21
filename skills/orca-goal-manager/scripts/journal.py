"""Persist a coordinator's decisions, with Orca as the authority for worker state."""
import argparse
import json
from pathlib import Path

from team_runner.manager_journal import read_journal, replay
from team_runner.manager_plan import read_snapshot
from team_runner.runner_store import atomic_json, lock, read_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', required=True, type=Path)
    parser.add_argument('--journal', required=True, type=Path)
    parser.add_argument('--append', type=Path, help='one JSON event file')
    args = parser.parse_args()
    try:
        payload, sha256 = read_snapshot(args.snapshot)
        with lock(args.journal.with_name(args.journal.name + '.lock')):
            record = read_journal(args.journal, sha256)
            events = record['events']
            if args.append:
                events.append(read_json(args.append))
            state = replay(payload['queue']['items'], events)
            if args.append:
                atomic_json(args.journal, record)
        print(json.dumps(state, ensure_ascii=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f'{exc}\n')


if __name__ == '__main__':
    main()
