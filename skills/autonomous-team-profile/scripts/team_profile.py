"""Create a project profile once or inspect the effective worker roster."""
import argparse
import json
import re
import subprocess
import tomllib
from pathlib import Path

import yaml

TEMPLATES = Path(__file__).resolve().parents[2] / "autonomous-team"
TEAMS = {"shm": "team.yaml", "bone_legion": "bone-legion.yaml"}


class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep)
        if len(mapping) != len(node.value):
            raise ValueError("duplicate YAML key")
        return mapping


def read_mapping(text):
    data = yaml.load(text, Loader=Loader)
    if not isinstance(data, dict):
        raise ValueError("expected a YAML mapping")
    return data


def validate(data):
    team = data.get("team")
    if team not in TEAMS:
        raise ValueError("unknown team template")
    base = read_mapping((TEMPLATES / TEAMS[team]).read_text())
    cfg = base | data
    sessions = data.get("sessions", {})
    if not isinstance(sessions, dict) or any(
        key not in base["sessions"] or type(value) is not bool
        for key, value in sessions.items()
    ):
        raise ValueError("sessions accepts boolean auto_close and close_after_acceptance")
    cfg["sessions"] = base["sessions"] | sessions
    verification = data.get("verification", {})
    if not isinstance(verification, dict) or verification.get("minimum", "fast") not in (
        "fast", "standard", "critical"
    ):
        raise ValueError("verification.minimum must be fast, standard or critical")
    cfg["verification"] = {"minimum": "fast", **verification}
    mode = cfg.get("worker_mode", "native")
    if mode not in ("native", "orca"):
        raise ValueError("invalid worker_mode")
    if type(cfg["max_workers"]) is not int or cfg["max_workers"] < 1:
        raise ValueError("expected a positive max_workers")
    roles, routing = cfg["roles"], cfg["routing"]
    if not isinstance(roles, dict) or not isinstance(routing, dict):
        raise ValueError("invalid roles or routing")
    flow = cfg["workflow"]
    if not isinstance(flow, list) or any(
        step not in roles and step not in ("implement", "accept") for step in flow
    ):
        raise ValueError("unresolved workflow step")
    required = base["workflow"]
    if [s for s in flow if s in required] != required or flow[-1] != "accept":
        raise ValueError("keep exploration, implementation, testing, review and acceptance in order")
    writers = {r for r in roles if r.startswith("implementer_")}
    if not writers or writers != set(routing) or not all(
        isinstance(v, str) and v.strip() for v in routing.values()
    ):
        raise ValueError("provide routing for each implementer")
    result = {}
    for role, name in roles.items():
        if not re.fullmatch(r"autonomous-[a-z0-9]+(?:-[a-z0-9]+)*", name):
            raise ValueError(f"invalid profile for {role}")
        path = Path.home() / ".codex/agents" / (name + ".toml")
        if path.is_symlink():
            raise ValueError(f"unexpected symlink for {role}")
        agent = tomllib.loads(path.read_text())
        fields = ("model", "model_provider", "model_reasoning_effort", "sandbox_mode")
        if agent["name"] != name or not all(
            isinstance(agent[k], str) and agent[k].strip()
            for k in (*fields, "description", "developer_instructions")
        ):
            raise ValueError(f"incomplete or mismatched profile for {role}")
        access = agent["sandbox_mode"]
        if access not in ("read-only", "workspace-write") or (
            role in ("explorer", "final_reviewer") and access != "read-only"
        ) or (role in writers and access != "workspace-write"):
            raise ValueError(f"unexpected sandbox for {role}")
        result[role] = {"name": name, **{k: agent[k] for k in fields}}
    return {**cfg, "worker_mode": mode, "roles": result}


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action", required=True)
    create = commands.add_parser("create")
    create.add_argument("--team", choices=TEAMS, default="shm")
    create.add_argument("--mode", choices=("orca", "native"), default="orca")
    commands.add_parser("check")
    args = parser.parse_args()
    try:
        root = Path(subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], text=True
        ).strip())
        file = root / ".autonomous/team.yaml"
        if file.parent.is_symlink() or file.is_symlink():
            raise ValueError("refusing symlinked project profile")
        if args.action == "create":
            text = (TEMPLATES / TEAMS[args.team]).read_text()
            text = f"worker_mode: {args.mode}\n" + text
            result = validate(read_mapping(text))
            file.parent.mkdir(exist_ok=True)
            with file.open("x") as out:
                out.write(text)
        else:
            result = validate(read_mapping(file.read_text()))
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
