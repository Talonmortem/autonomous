import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Bundle(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.project = self.home / "project"
        self.project.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.project, check=True)
        self.skills = self.home / ".codex/skills"
        self.profile = self.skills / "autonomous-team-profile/scripts/team_profile.py"
        self.install = ROOT / "install.py"

    def call(self, *args, ok=True):
        result = subprocess.run(
            [sys.executable, *args], cwd=self.project, capture_output=True,
            env={**os.environ, "HOME": str(self.home)}, text=True,
        )
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout if ok else result.stderr

    def test_install(self):
        self.call(self.install, "--dry-run")
        self.assertFalse(self.skills.exists())
        self.call(self.install)
        self.assertIn("Installed 0 files", self.call(self.install))
        self.profile.write_text("local edit")
        self.assertIn("review existing", self.call(self.install, ok=False))
        self.assertEqual(self.profile.read_text(), "local edit")

    def test_install_all(self):
        self.call(self.install, "--all", "--dry-run")
        self.assertFalse(self.skills.exists())
        self.call(self.install, "--all")
        for path in ("agents/openai-explorer.toml", "skills/playwright/SKILL.md",
                     "skills/blender-core/SKILL.md", "skills/goal-prep-md/SKILL.md",
                     "AGENTS.md", "config.toml"):
            source = ROOT / (f"codex/{path}" if path in ("AGENTS.md", "config.toml") else path)
            self.assertEqual((self.home / ".codex" / path).read_bytes(), source.read_bytes())
        self.assertIn("Installed 0 files", self.call(self.install, "--all"))
        config = self.home / ".codex/config.toml"
        config.write_text("# local settings\n")
        self.assertIn("review existing", self.call(self.install, "--all", ok=False))
        self.assertEqual(config.read_text(), "# local settings\n")

    def test_profiles(self):
        self.call(self.install)
        path = self.project / ".autonomous/team.yaml"
        for team, mode in (("shm", "orca"), ("bone_legion", "native")):
            self.call(self.profile, "create", "--team", team, "--mode", mode)
            self.call(self.profile, "create", ok=False)
            cfg = json.loads(self.call(self.profile, "check"))
            self.assertEqual((cfg["team"], cfg["worker_mode"]), (team, mode))
            self.assertTrue(cfg["sessions"]["auto_close"])
            path.unlink()
        path.write_text("team: shm\nsessions: {auto_close: false}\n")
        cfg = json.loads(self.call(self.profile, "check"))
        self.assertFalse(cfg["sessions"]["auto_close"])
        self.assertFalse(cfg["sessions"]["close_after_acceptance"])
        path.write_text("team: shm\nsessions: {close_after_acceptance: true}\n")
        self.assertTrue(json.loads(self.call(self.profile, "check"))["sessions"]["close_after_acceptance"])

    def test_queue(self):
        self.call(self.install)
        directory = self.project / ".autonomous/feat/example"
        directory.mkdir(parents=True)
        queue = directory / "queue.yaml"
        args = (self.skills / "autonomous-team/scripts/queue.py", queue,
                "feat/example", "--checkout", ".")
        (directory / "plan.md").write_text("# Plan")
        plan = """goal: feat/example
source: plan.md
stop: All checks pass
stages:
  - {id: API, card: plan.md, needs: [], state: todo}
  - {id: UI, card: plan.md, needs: [API], state: todo}
"""
        queue.write_text(plan)
        result = json.loads(self.call(*args))
        self.assertEqual(result["ready"], ["API"])
        self.assertEqual(result["waiting"], ["UI"])
        queue.write_text(plan.replace("needs: []", "needs: [UI]"))
        self.assertIn("cycle", self.call(*args, ok=False))
        queue.write_text(plan.replace("state: todo", "state: accepted"))
        self.assertIn("missing candidate", self.call(*args, ok=False))

    def test_goal_preparation_uses_shared_yaml_queue(self):
        import yaml

        self.call(self.install, "--all")
        for name in ("goal-prep-md", "goal-prep-gh", "orca-goal-manager"):
            guide = (self.skills / name / "SKILL.md").read_text(encoding="utf8")
            self.assertIn("autonomous-team", guide)
            self.assertIn(".autonomous/<goal>/queue.yaml", guide)
        doc = (self.skills / "goal-prep-md/references/minimal-example.md").read_text()
        plan = doc.split("```yaml\n")[1].split("```")[0]
        data = yaml.safe_load(plan)
        directory = self.project / ".autonomous/feat/labels"
        directory.mkdir(parents=True)
        queue = directory / "queue.yaml"
        queue.write_text(plan)
        for ref in [data["source"], *(stage["card"] for stage in data["stages"])]:
            path = (directory / ref).resolve()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        args = (self.skills / "autonomous-team/scripts/queue.py", queue,
                "feat/labels", "--checkout", ".")
        result = json.loads(self.call(*args))
        self.assertEqual(result["ready"], ["CORE"])
        self.assertEqual(result["waiting"], ["INTEGRATION"])

    def test_installed_guides_and_examples(self):
        import re
        import yaml

        self.call(self.install)
        team = self.skills / "autonomous-team"
        directory = self.project / ".autonomous/feat/auction"
        directory.mkdir(parents=True)
        for name in ("SKILL.md", "prepare.md"):
            doc = (team / name).read_text()
            for ref in re.findall(r"\]\(([^)]+\.md)\)", doc):
                self.assertTrue((team / ref).is_file(), ref)
            plan = doc.split("```yaml\n")[1].split("```")[0]
            queue = directory / "queue.yaml"
            queue.write_text(plan)
            data = yaml.safe_load(plan)
            for ref in [data["source"], *(s["card"] for s in data["stages"])]:
                path = directory / ref
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            args = (team / "scripts/queue.py", queue, "feat/auction", "--checkout", ".")
            self.assertEqual(json.loads(self.call(*args))["ready"], ["BID"])
        for key in ("depth", "decision_level"):
            data["stages"][0][key] = "typo"
            queue.write_text(yaml.safe_dump(data))
            self.assertIn("invalid", self.call(*args, ok=False))
            del data["stages"][0][key]

    def test_depth_floor(self):
        self.call(self.install)
        self.call(self.profile, "create")
        path = self.project / ".autonomous/team.yaml"
        for depth in ("fast", "standard", "critical", "invalid"):
            path.write_text(f"team: shm\nverification: {{minimum: {depth}}}\n")
            if depth == "invalid":
                self.assertIn("verification.minimum", self.call(self.profile, "check", ok=False))
            else:
                cfg = json.loads(self.call(self.profile, "check"))
                self.assertEqual(cfg["verification"]["minimum"], depth)

    def metrics_fixture(self):
        self.call(self.install)
        self.directory = self.project / ".autonomous/feat/demo"
        self.directory.mkdir(parents=True)
        (self.directory / "queue.yaml").write_text("goal: feat/demo\n")
        self.log = self.directory / "metrics.jsonl"
        self.metrics = self.skills / "autonomous-team/scripts/metrics.py"
        self.args = (self.metrics, "feat/demo")

    def test_metrics(self):
        self.metrics_fixture()
        self.assertIsNone(json.loads(self.call(*self.args, "stats"))["elapsed_seconds"])
        self.assertFalse(self.log.exists())
        self.call(*self.args, "start", "coord", "coordinator", "model-a")
        self.call(*self.args, "start", "run", "tester", "model-b")
        self.call(*self.args, "start", "run", "tester", "model-b", ok=False)
        self.call(*self.args, "end", "run", "--session", "missing")
        self.call(*self.args, "end", "run", ok=False)
        for event in ("owner q1", "repair A", "accept A", "accept B", "start w wait unknown", "end w"):
            self.call(*self.args, *event.split())
        before = self.log.read_bytes()
        result = json.loads(self.call(*self.args, "stats"))
        self.assertEqual(before, self.log.read_bytes())
        self.assertEqual(result["open_ids"], ["coord"])
        self.assertEqual(result["overall"]["runs"], 2)
        self.assertIsNone(result["by_role"]["tester"]["observed_tokens"])
        self.assertEqual(result["owner_requests"], 1)
        self.assertEqual(result["repairs"], 1)
        self.assertEqual(result["first_pass_fraction"], 0.5)
        self.assertGreater(result["recorded_wait_seconds"], 0)

    def test_metrics_paths(self):
        self.metrics_fixture()
        external = self.home / "external"
        external.touch()
        self.log.symlink_to(external)
        self.call(*self.args, "repair", "A", ok=False)
        self.assertEqual(external.read_bytes(), b"")
        self.call(self.metrics, "../demo", "stats", ok=False)

    def test_usage(self):
        from datetime import datetime, timezone
        from uuid import uuid4

        self.metrics_fixture()
        sessions = self.home / ".codex/sessions"
        sessions.mkdir(parents=True)
        thread = str(uuid4())
        log = sessions / f"rollout-test-{thread}.jsonl"
        meta = {"type": "session_meta", "payload": {
            "id": thread, "cwd": str(self.project), "timestamp": "2020-01-01T00:00:00Z",
        }}
        keys = ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")

        def observe(time, total, last):
            return {"timestamp": time, "type": "event_msg", "payload": {
                "type": "token_count", "info": {
                    "total_token_usage": dict(zip(keys, total)),
                    "last_token_usage": dict(zip(keys, last)),
                },
            }}

        base = [50, 12, 5, 55]
        delta = [10, 3, 1, 11]
        old = observe("2020-01-02T00:00:00Z", base, base)
        for key in ("first", "overlap"):
            self.call(*self.args, "start", key, "tester", "model-b")
        now = datetime.now(timezone.utc).isoformat()
        new = observe(now, [60, 15, 6, 66], delta)
        log.write_text("".join(json.dumps(e) + "\n" for e in [meta, old, new, new]))
        for key in ("first", "overlap"):
            self.call(*self.args, "end", key, "--session", thread)
        self.call(*self.args, "start", "reset", "tester", "model-b")
        with log.open("a") as out:
            out.write(json.dumps(observe(datetime.now(timezone.utc).isoformat(), delta, delta)))
        self.call(*self.args, "end", "reset", "--session", thread)
        summary = json.loads(self.call(*self.args, "stats"))["by_model"]["model-b"]
        self.assertEqual(summary["runs_with_usage"], 1)
        self.assertEqual(summary["observed_tokens"], dict(zip(keys, delta)))
        self.assertNotIn(thread, self.log.read_text())

    def test_orca_mapping_and_recovery(self):
        import sqlite3
        from datetime import datetime, timezone
        from uuid import uuid4

        self.metrics_fixture()
        chat, thread = str(uuid4()), str(uuid4())
        db = self.home / ".config/orca/agent-session-domain.db"
        db.parent.mkdir(parents=True)
        conn = sqlite3.connect(db)
        conn.execute("CREATE TABLE journal_items(session_id TEXT, codex_thread_id TEXT)")
        conn.executemany("INSERT INTO journal_items VALUES (?,?)", [(chat, thread)] * 2)
        conn.commit()
        folder = self.home / ".codex/sessions"
        folder.mkdir(parents=True)
        rollout = folder / f"rollout-test-{thread}.jsonl"
        base = {"id": thread, "cwd": str(self.project), "timestamp": "2020-01-01T00:00:00Z"}
        rows = [{"type": "session_meta", "payload": base}]
        for i, key in enumerate(("direct", "late", "ambiguous"), 1):
            self.call(*self.args, "start", key, "tester", "test")
            at = datetime.now(timezone.utc).isoformat()
            delta = dict(input_tokens=10, output_tokens=2, cached_input_tokens=4, total_tokens=12)
            for time, n in (("2020-01-01T00:00:01Z", 0), (at, i)):
                if n or i == 1:
                    info = {"last_token_usage": delta,
                            "total_token_usage": {k: v*n for k, v in delta.items()}}
                    rows.append({"type": "event_msg", "timestamp": time,
                                 "payload": {"type": "token_count", "info": info}})
            rollout.write_text("".join(json.dumps(r) + "\n" for r in rows))
            if key == "ambiguous":
                conn.execute("INSERT INTO journal_items VALUES (?,?)", (chat, str(uuid4())))
                conn.commit()
            if key == "late":
                self.call(*self.args, "end", key)
            verb = "measure" if key == "late" else "end"
            output = json.loads(self.call(*self.args, verb, key, "--orca-session", chat))
            self.assertEqual(output["tokens"], None if key == "ambiguous" else delta)
        conn.close()
        self.call(*self.args, "measure", "late", "--session", thread, ok=False)
        stats = json.loads(self.call(*self.args, "stats"))
        self.assertEqual(stats["overall"]["observed_tokens"]["total_tokens"], 24)
        self.assertEqual(stats["unmeasured_ids"], ["ambiguous"])
        self.assertNotIn(chat, self.log.read_text())
