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
        self.assertTrue(cfg["sessions"]["close_after_acceptance"])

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
