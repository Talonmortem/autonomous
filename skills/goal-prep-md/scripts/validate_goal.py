#!/usr/bin/env python3
"""Read-only Team Runner planning validation; no runner imports or execution."""
import argparse
import graphlib
import json
from pathlib import Path, PureWindowsPath
import re


def text(value):
    return isinstance(value, str) and bool(value.strip())


class Validator:
    def __init__(self, goal):
        self.goal = Path(goal).resolve()
        self.errors = []
        self.warnings = []
        self.features = {}
        self.items = {}
        self.graph = {}

    def error(self, where, message):
        self.errors.append(f'{where}: {message}')

    def path(self, base, value, where, directory=False):
        if (not text(value) or Path(value).is_absolute() or PureWindowsPath(value).drive
                or '\\' in value):
            self.error(where, 'path must be a nonempty relative POSIX path')
            return None
        try:
            path = (base / value).resolve()
            if not path.is_relative_to(self.goal):
                self.error(where, 'path escapes goal directory')
                return None
            if not (path.is_dir() if directory else path.is_file()):
                self.error(where, f'missing {"directory" if directory else "file"}: {value}')
                return None
        except (OSError, RuntimeError, ValueError) as exc:
            self.error(where, f'invalid path: {exc}')
            return None
        return path

    def load(self, path):
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(data, dict):
                raise ValueError('document must be an object')
            return data
        except (OSError, ValueError) as exc:
            self.error(path, str(exc))
            return None

    def status(self, data, where):
        if not text(data.get('status')):
            self.error(where, 'status must be a nonempty string')

    def verification(self, data, where):
        value = data.get('verification')
        if isinstance(value, list) and value and all(text(c) for c in value):
            self.warnings.append(f'{where}: legacy verification list preserved; use an object for new work')
            return
        if not isinstance(value, dict):
            self.error(where, 'verification must have status, checks and evidence')
            return
        self.status(value, f'{where}.verification')
        checks = value.get('checks')
        if not isinstance(checks, list) or not checks or not all(
                text(c) or isinstance(c, dict) and bool(c) for c in checks):
            self.error(where, 'verification.checks must contain planned checks')
        if not isinstance(value.get('evidence'), list):
            self.error(where, 'verification.evidence must be a list')

    def criteria(self, data, where):
        acceptance = data.get('acceptance')
        values = [data.get('stopping_condition'), data.get('acceptance_criteria')]
        if isinstance(acceptance, dict):
            values.extend([acceptance.get('condition'), acceptance.get('criteria')])
        if not any(text(v) or isinstance(v, list) and bool(v) and all(text(x) for x in v)
                   for v in values):
            self.error(where, 'missing acceptance criteria or stopping condition')

    def document(self, base, data, where):
        if not text(data.get('objective')):
            self.error(where, 'objective must be a nonempty string')
        self.status(data, where)
        self.verification(data, where)
        self.path(base, 'Progress.txt', f'{where}.Progress')
        if 'plan' in data:
            self.path(base, data['plan'], f'{where}.plan')
        elif not any(self.path(base, p.name, f'{where}.plan') for p in sorted(base.glob('*.md'))):
            self.error(where, 'missing Markdown plan')

    def queue(self, data, where):
        queue = data.get('queue')
        if not isinstance(queue, list) or not queue:
            self.error(where, 'queue must be a nonempty list')
            return []
        result = []
        seen = set()
        for index, entry in enumerate(queue):
            loc = f'{where}.queue[{index}]'
            if not isinstance(entry, dict):
                self.error(loc, 'entry must be an object')
                continue
            identifier = entry.get('id')
            if not text(identifier) or '/' in identifier:
                self.error(loc, 'id must be a nonempty string without /')
                continue
            if identifier in seen:
                self.error(loc, f'duplicate id: {identifier}')
                continue
            seen.add(identifier)
            self.status(entry, loc)
            deps = entry.get('depends_on')
            if not isinstance(deps, list) or not all(text(d) for d in deps):
                self.error(loc, 'depends_on must be a list of nonempty strings')
            self.criteria(entry, loc)
            result.append(entry)
        return result

    def card(self, base, item, where):
        path = self.path(base, item.get('step_card'), f'{where}.step_card')
        if path is None:
            return
        try:
            content = path.read_text(encoding='utf-8')
        except (OSError, ValueError) as exc:
            self.error(where, f'cannot read card: {exc}')
            return
        # Structural checks only; the agent reviews semantic completeness separately.
        sections = {}
        heading = None
        fenced = False
        for line in content.splitlines():
            if line.lstrip().startswith(('```', '~~~')):
                fenced = not fenced
            match = re.match(r'^#{1,6}\s+(.+?)\s*#*$', line) if not fenced else None
            if match:
                heading = match[1].strip().casefold()
                sections.setdefault(heading, [])
            elif heading and line.strip():
                sections[heading].append(line.strip())
        for label, aliases in [('acceptance criteria', ('acceptance criteria', 'критерии приёмки', 'критерии приемки')),
                               ('checks', ('checks', 'проверки'))]:
            if not any(sections.get(a) for a in aliases):
                self.error(where, f'card missing nonempty {label} section')

    def validate(self):
        root_path = self.path(self.goal, 'Tasks.json', 'root')
        root = self.load(root_path) if root_path else None
        if root is None:
            return self
        self.document(self.goal, root, 'root')
        if not text(root.get('stopping_condition')):
            self.error('root', 'missing stopping_condition')
        used_paths = set()
        for feat in self.queue(root, 'root'):
            fid = feat['id']
            self.graph[('feature', fid)] = set()
            self.features[fid] = (feat, {})
            path = self.path(self.goal, feat.get('path'), fid, directory=True)
            if path is None:
                continue
            if path == self.goal or path in used_paths:
                self.error(fid, 'feature directory must be distinct and cannot be the goal root')
                continue
            used_paths.add(path)
            tracking_path = self.path(path, 'Tasks.json', fid)
            data = self.load(tracking_path) if tracking_path else None
            if data is None:
                continue
            self.document(path, data, fid)
            local = {}
            for item in self.queue(data, fid):
                iid = item['id']
                key = f'{fid}/{iid}'
                if not text(item.get('task')):
                    self.error(key, 'task must be a nonempty string')
                self.verification(item, key)
                self.card(path, item, key)
                local[iid] = item
                self.items[key] = (fid, item)
                self.graph[('item', fid, iid)] = set()
            self.features[fid] = (feat, local)
        self.dependencies()
        try:
            tuple(graphlib.TopologicalSorter(self.graph).static_order())
        except graphlib.CycleError as exc:
            self.error('dependencies', 'cycle: ' + ' -> '.join('/'.join(n[1:]) for n in exc.args[1]))
        return self

    @staticmethod
    def deps(entry):
        deps = entry.get('depends_on')
        return deps if isinstance(deps, list) and all(text(d) for d in deps) else []

    def dependencies(self):
        for fid, (feat, local) in self.features.items():
            fnode = ('feature', fid)
            inherited = set()
            for dep in self.deps(feat):
                if dep not in self.features:
                    self.error(fid, f'unknown feature dependency: {dep}')
                else:
                    inherited.add(('feature', dep))
            self.graph[fnode].update(inherited)
            for iid, item in local.items():
                node = ('item', fid, iid)
                self.graph[fnode].add(node)
                self.graph[node].update(inherited)
                for dep in self.deps(item):
                    if dep in local:
                        target = ('item', fid, dep)
                    elif dep in self.features:
                        target = ('feature', dep)
                    elif '/' in dep and dep in self.items:
                        other_fid, other_item = self.items[dep]
                        target = ('item', other_fid, other_item['id'])
                    else:
                        self.error(f'{fid}/{iid}', f'unknown item dependency: {dep}')
                        continue
                    self.graph[node].add(target)


def validate_goal(goal):
    return Validator(goal).validate()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('goal', type=Path, help='directory containing root Tasks.json')
    args = parser.parse_args()
    result = validate_goal(args.goal)
    for warning in result.warnings:
        print(f'WARNING: {warning}')
    for error in result.errors:
        print(f'ERROR: {error}')
    if result.errors:
        return 1
    print(f'Structurally valid: {len(result.features)} features, {len(result.items)} items.')
    print('Stopping-condition coverage, acceptance and dispatch readiness require agent review.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
