"""Install the skill bundle into the default Codex home without replacing files."""
import argparse
import sys
from pathlib import Path

if sys.version_info < (3, 11):
    sys.exit("Python 3.11+ required")
try:
    import yaml  # noqa: F401
except ImportError:
    sys.exit("Install PyYAML from requirements.txt first")

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--all", action="store_true", help="Install the complete collection and Codex settings")
    args = parser.parse_args()
    home = Path.home() / ".codex"
    sources = sorted((ROOT / "agents").glob("autonomous-*.toml"))
    for name in ("autonomous-team", "autonomous-team-profile"):
        skill = ROOT / "skills" / name
        sources.extend([skill / "SKILL.md", skill / "agents/openai.yaml"])
    team = ROOT / "skills/autonomous-team"
    sources.extend(team / path for path in (
        "prepare.md", "references/github-issues.md", "team.yaml",
        "bone-legion.yaml", "scripts/queue.py", "scripts/metrics.py",
        "references/delegation.md", "references/verification.md",
        "references/memory.md", "references/metrics.md",
    ))
    sources.append(ROOT / "skills/autonomous-team-profile/scripts/team_profile.py")
    if args.all:
        sources = sorted((ROOT / "agents").glob("*.toml"))
        for skill in sorted((ROOT / "skills").iterdir()):
            if not (skill / "SKILL.md").is_file():
                continue
            sources.extend(sorted(
                path for path in skill.rglob("*")
                if (path.is_file() or path.is_symlink())
                and not any(part.startswith(".") or part == "__pycache__"
                            for part in path.relative_to(skill).parts)
                and path.suffix != ".pyc"
            ))
        sources.extend((ROOT / "codex" / name for name in ("AGENTS.md", "config.toml")))
    pending = {}
    conflicts = []
    for src in sources:
        if src.is_symlink() or not src.is_file():
            parser.error(f"unexpected source: {src}")
        relative = src.relative_to(ROOT)
        dest = home / (relative.relative_to("codex") if relative.parts[0] == "codex" else relative)
        if dest.is_symlink() or (dest.exists() and (
            not dest.is_file() or dest.read_bytes() != src.read_bytes()
        )):
            conflicts.append(str(dest))
        elif not dest.exists():
            pending[dest] = src
    if conflicts:
        parser.error("review existing files before installation:\n" + "\n".join(conflicts))
    for dest, src in pending.items():
        print(dest)
        if not args.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as out:
                out.write(src.read_bytes())
    print("Planned" if args.dry_run else "Installed", len(pending), "files")


if __name__ == "__main__":
    main()
