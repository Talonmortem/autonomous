"""Read a single local queue and report eligible stages. Never dispatch or write."""
import argparse
import json
from graphlib import TopologicalSorter
from pathlib import Path

import yaml


class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError("duplicate mapping key")
        return result


def require(test, message):
    if not test:
        raise ValueError(message)


def present(value):
    return isinstance(value, str) and bool(value.strip())


def evaluate(q, goal):
    require(isinstance(q, dict) and q.get("goal") == goal, "wrong goal")
    require(present(q.get("stop")), "missing stopping condition")
    stages = q.get("stages")
    require(isinstance(stages, list) and stages, "empty queue")
    graph, states = {}, {}
    for stage in stages:
        require(isinstance(stage, dict), "invalid stage")
        key = stage.get("id")
        require(present(key) and key not in graph, "missing or duplicate id")
        deps = stage.get("needs")
        require(isinstance(deps, list) and all(map(present, deps))
                and len(set(deps)) == len(deps), f"{key}: invalid needs")
        state = stage.get("state")
        require(state in ("todo", "active", "blocked", "accepted"), f"{key}: invalid state")
        require(present(stage.get("card")), f"{key}: missing card")
        if state == "accepted":
            for field in ("candidate", "tests", "review", "evidence"):
                require(present(stage.get(field)), f"{key}: missing {field}")
        if state == "blocked":
            require(present(stage.get("reason")), f"{key}: missing blocker")
        if "depth" in stage:
            require(stage["depth"] in ("fast", "standard", "critical"), f"{key}: invalid depth")
        if "decision_level" in stage:
            require(stage["decision_level"] in ("autonomous", "coordinator", "owner"),
                    f"{key}: invalid decision level")
        graph[key], states[key] = deps, state
    for key, deps in graph.items():
        require(all(d in graph for d in deps), f"{key}: unknown dependency")
    TopologicalSorter(graph).prepare()
    groups = {s: [] for s in ("active", "ready", "waiting", "blocked", "accepted")}
    for key, state in states.items():
        ready = all(states[d] == "accepted" for d in graph[key])
        if state in ("active", "accepted"):
            require(ready, f"{key}: unmet prerequisites")
        if state == "todo":
            state = "ready" if ready else "waiting"
        groups[state].append(key)
    require(len(groups["active"]) <= 1, "multiple active stages")
    groups["check_goal"] = len(groups["accepted"]) == len(states)
    return groups


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("queue", type=Path)
    parser.add_argument("goal")
    parser.add_argument("--checkout", type=Path, help="validate local plan and card paths")
    args = parser.parse_args()
    try:
        data = yaml.load(args.queue.read_text(encoding="utf8"), Loader=Loader)
        result = evaluate(data, args.goal)
        if args.checkout:
            root = args.checkout.resolve(strict=True)
            parts = args.goal.split("/")
            require(all(p not in ("", ".", "..") for p in parts), "unsafe goal id")
            expected = root.joinpath(".autonomous", *parts, "queue.yaml")
            require(args.queue.resolve(strict=True) == expected, "wrong queue location")
            for ref in [data.get("source"), *(s["card"] for s in data["stages"])]:
                require(present(ref) and not Path(ref).is_absolute(), "expected relative file")
                path = (expected.parent / ref).resolve(strict=True)
                require(path.is_relative_to(root) and path.is_file(), "invalid plan path")
        print(json.dumps(result, ensure_ascii=False))
    except (OSError, ValueError, TypeError, yaml.YAMLError) as exc:
        parser.error(str(exc))
