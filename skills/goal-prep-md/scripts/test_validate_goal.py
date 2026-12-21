#!/usr/bin/env python3
"""Isolated validator regression scenarios. No runner launch or external data."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from validate_goal import validate_goal

ASSETS = Path(__file__).resolve().parents[1] / 'assets' / 'legacy-goal'
SCRIPT = Path(__file__).with_name('validate_goal.py')


class GoalValidationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='goal-prep-validator-')
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name)
        self.goal = self.parent / 'goal'
        shutil.copytree(ASSETS, self.goal)

    def edit(self, relative, change):
        path = self.goal / relative
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data))

    def item(self, change, index=0, feature='feat-example'):
        self.edit(f'{feature}/Tasks.json', lambda d: change(d['queue'][index]))

    def add_feature(self, fid='UI', directory='feat-ui', depends=None):
        shutil.copytree(self.goal / 'feat-example', self.goal / directory)
        def add(data):
            row = copy.deepcopy(data['queue'][0])
            row.update(id=fid, path=directory, depends_on=depends or [])
            data['queue'].append(row)
        self.edit('Tasks.json', add)

    def valid(self):
        result = validate_goal(self.goal)
        self.assertEqual(result.errors, [])
        return result

    def invalid(self, phrase):
        result = validate_goal(self.goal)
        self.assertTrue(any(phrase in e for e in result.errors), result.errors)
        return result

    def snapshot(self):
        return {str(p.relative_to(self.goal)): (hashlib.sha256(p.read_bytes()).hexdigest(),
                                               p.stat().st_mtime_ns)
                for p in self.goal.rglob('*') if p.is_file()}

    def test_one_feature_and_read_only_cli(self):
        before = self.snapshot()
        self.assertEqual(len(self.valid().items), 2)
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.goal)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(before, self.snapshot())

    def test_dependent_features_and_repeated_local_ids(self):
        self.add_feature(depends=['CORE'])
        result = self.valid()
        self.assertEqual(set(result.items), {'CORE/step-1', 'CORE/step-2', 'UI/step-1', 'UI/step-2'})

    def test_partial_continuation_preserves_evidence_and_statuses(self):
        self.item(lambda i: i.update(status='completed', verification={
            'status': 'passed', 'checks': ['Existing focused check'],
            'evidence': [{'path': 'existing-log', 'result': 'PASS'}]}))
        self.edit('Tasks.json', lambda d: d.update(status='in_progress'))
        before = self.snapshot()
        self.valid()
        self.assertEqual(before, self.snapshot())

    def test_legacy_verification_is_warned_and_preserved(self):
        self.edit('feat-example/Tasks.json', lambda d: d.update(verification=['Existing check']))
        before = self.snapshot()
        self.assertTrue(self.valid().warnings)
        self.assertEqual(before, self.snapshot())

    def test_qualified_cross_feature_dependency(self):
        self.add_feature()
        self.item(lambda i: i.update(depends_on=['CORE/step-2']), feature='feat-ui')
        self.valid()

    def test_item_dependency_on_feature(self):
        self.add_feature()
        self.item(lambda i: i.update(depends_on=['CORE']), feature='feat-ui')
        self.valid()

    def test_local_id_precedes_colliding_feature_id(self):
        self.add_feature(fid='step-1', depends=['CORE'])
        self.valid()  # CORE/step-2 waits for local step-1, not the other feature.

    def test_missing_feature_directory(self):
        self.edit('Tasks.json', lambda d: d['queue'][0].update(path='missing'))
        self.invalid('missing directory')

    def test_missing_feature_tracking(self):
        (self.goal / 'feat-example/Tasks.json').unlink()
        self.invalid('missing file: Tasks.json')

    def test_missing_card_and_nonzero_cli(self):
        (self.goal / 'feat-example/steps/step-1.md').unlink()
        self.invalid('missing file: steps/step-1.md')
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.goal)], capture_output=True)
        self.assertEqual(result.returncode, 1)

    def test_unknown_root_dependency(self):
        self.edit('Tasks.json', lambda d: d['queue'][0].update(depends_on=['missing']))
        self.invalid('unknown feature dependency')

    def test_unknown_item_dependency(self):
        self.item(lambda i: i.update(depends_on=['missing']))
        self.invalid('unknown item dependency')

    def test_cross_feature_bare_id_rejected_even_when_unique(self):
        self.add_feature()
        self.item(lambda i: i.update(id='unique'))
        self.item(lambda i: i.update(depends_on=['unique']), index=1)
        self.item(lambda i: i.update(depends_on=['unique']), feature='feat-ui')
        self.invalid('unknown item dependency: unique')

    def test_root_dependency_cannot_be_qualified_item(self):
        self.add_feature(depends=['CORE/step-1'])
        self.invalid('unknown feature dependency: CORE/step-1')

    def test_local_cycle(self):
        self.item(lambda i: i.update(depends_on=['step-2']))
        self.invalid('cycle:')

    def test_feature_cycle(self):
        self.add_feature(depends=['CORE'])
        self.edit('Tasks.json', lambda d: d['queue'][0].update(depends_on=['UI']))
        self.invalid('cycle:')

    def test_cycle_through_feature_and_item_dependencies(self):
        self.add_feature(depends=['CORE'])
        self.item(lambda i: i.update(depends_on=['UI/step-1']))
        self.invalid('cycle:')

    def test_duplicate_feature_id(self):
        self.add_feature(fid='CORE')
        self.invalid('duplicate id: CORE')

    def test_duplicate_local_id(self):
        self.item(lambda i: i.update(id='step-1'), index=1)
        self.invalid('duplicate id: step-1')

    def test_duplicate_feature_path(self):
        self.add_feature()
        self.edit('Tasks.json', lambda d: d['queue'][1].update(path='feat-example'))
        self.invalid('feature directory must be distinct')

    def test_paths_cannot_escape_goal(self):
        (self.parent / 'outside').mkdir()
        self.edit('Tasks.json', lambda d: d['queue'][0].update(path='../outside'))
        self.invalid('path escapes goal directory')

    def test_card_cannot_escape_goal(self):
        (self.parent / 'outside.md').write_text('External file')
        self.item(lambda i: i.update(step_card='../../outside.md'))
        self.invalid('path escapes goal directory')

    def test_symlink_escape_rejected(self):
        (self.parent / 'outside.md').write_text('External file')
        link = self.goal / 'feat-example/steps/step-1.md'
        link.unlink()
        link.symlink_to(self.parent / 'outside.md')
        self.invalid('path escapes goal directory')

    def test_root_tracking_symlink_escape_rejected(self):
        outside = self.parent / 'outside.json'
        shutil.move(self.goal / 'Tasks.json', outside)
        (self.goal / 'Tasks.json').symlink_to(outside)
        self.invalid('path escapes goal directory')

    def test_absolute_and_windows_paths_rejected(self):
        for path in [str(self.goal / 'feat-example'), 'C:/goal/feature', r'feat-example\steps']:
            with self.subTest(path=path):
                self.edit('Tasks.json', lambda d: d['queue'][0].update(path=path))
                self.invalid('relative POSIX path')

    def test_missing_criteria_and_checks(self):
        self.item(lambda i: i.update(acceptance={}, verification={
            'status': 'not_started', 'checks': [], 'evidence': []}))
        self.invalid('missing acceptance criteria')
        self.invalid('must contain planned checks')

    def test_card_requires_nonempty_criteria_and_checks(self):
        (self.goal / 'feat-example/steps/step-1.md').write_text(
            '# Card\n## Acceptance criteria\n## Checks\n')
        self.invalid('card missing nonempty acceptance criteria')
        self.invalid('card missing nonempty checks')

    def test_malformed_documents_report_errors(self):
        for value in ['[]', '{invalid', '{"queue": 42}']:
            with self.subTest(value=value):
                (self.goal / 'Tasks.json').write_text(value)
                self.assertTrue(validate_goal(self.goal).errors)

    def test_malformed_entry_and_dependency_types_report_errors(self):
        self.item(lambda i: i.update(depends_on=[{'invalid': 'dependency'}]))
        self.invalid('depends_on must be a list')
        self.edit('Tasks.json', lambda d: d['queue'].append(None))
        self.invalid('entry must be an object')


if __name__ == '__main__':
    unittest.main()
