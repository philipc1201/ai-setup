#!/usr/bin/env python3
"""Copy this repo's agreement, Codex profile, agents, grilling skill and own catalog skills to
where Claude and Codex read them, and rebuild the catalog index.

    python -X utf8 sync.py            show what would change (writes nothing)
    python -X utf8 sync.py --apply    back up changed files, then write

Standard library only. No network, no model calls.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEXT = {'.md', '.toml', '.yaml', '.yml', '.txt', '.json', '.csv', ''}


def read(path: Path) -> bytes:
    data = path.read_bytes()
    # One line-ending style, whatever git did to the working copy.
    return data.replace(b'\r\n', b'\n') if path.suffix.lower() in TEXT else data


def tree(source: Path, target: Path) -> dict[Path, bytes]:
    return {target / f.relative_to(source): read(f) for f in sorted(source.rglob('*'))
            if f.is_file() and f.suffix.lower() != '.zip'}


def load_sources() -> list[dict]:
    """Skill folders kept outside this repo: [{"path": folder, "skills": [names]}]."""
    listing = ROOT / 'catalog-sources.json'
    return json.loads(read(listing)) if listing.exists() else []


def missing_sources(sources: list[dict]) -> list[str]:
    """Listed skills that are not on this machine; they are skipped, not treated as an error."""
    return [str(Path(entry['path']) / name) for entry in sources for name in entry['skills']
            if not (Path(entry['path']) / name / 'SKILL.md').is_file()]


def description(skill_md: bytes) -> str:
    """The frontmatter description of a SKILL.md: plain, quoted or folded."""
    text = skill_md.decode('utf-8', 'replace').replace('\r\n', '\n')
    match = re.match(r'---\n(.*?)\n---', text, re.S)
    if not match:
        return ''
    lines = match.group(1).split('\n')
    for i, line in enumerate(lines):
        if not line.startswith('description:'):
            continue
        value = line[len('description:'):].strip()
        if value[:1] in ('>', '|') or not value:
            block = []
            for nxt in lines[i + 1:]:
                if nxt.strip() and not nxt.startswith((' ', '\t')):
                    break
                block.append(nxt.strip())
            value = ' '.join(b for b in block if b)
        return value.strip('"\'')
    return ''


def cell(text: str, limit: int = 220) -> str:
    text = ' '.join(text.split()).replace('|', '/')
    return text if len(text) <= limit else text[:limit - 1].rstrip() + '…'


def build_index(state: Path, planned: dict[Path, bytes]) -> bytes:
    """Every catalog skill on disk or about to be written, plus reference-only notes."""
    notes = json.loads(read(ROOT / 'catalog-notes.json')) if (ROOT / 'catalog-notes.json').exists() else {}
    catalog = state / 'catalog'
    skills: dict[str, bytes] = {}
    if catalog.is_dir():
        for folder in sorted(catalog.iterdir()):
            if (folder / 'SKILL.md').is_file():
                skills[folder.name] = (folder / 'SKILL.md').read_bytes()
    for path, data in planned.items():
        if path.name == 'SKILL.md' and path.parent.parent == catalog:
            skills[path.parent.name] = data
    lines = ['# Skills catalog', '',
             'A toolbox, not a rulebook. No skill here is mandatory and none is banned: open the ones that fit the task, or none.',
             '`grilling` is the only skill that is always installed. To use anything else, read its SKILL.md from the path below.', '',
             f'{len(skills)} skills with files, {sum(1 for n in notes if n not in skills)} reference notes.', '',
             '| Skill | What it is for |', '|---|---|']
    for name in sorted(skills):
        purpose = notes.get(name, {}).get('purpose') or description(skills[name])
        lines.append(f'| [{name}]({(catalog / name / "SKILL.md").as_posix()}) | {cell(purpose)} |')
    references = sorted(n for n in notes if n not in skills)
    if references:
        lines += ['', '## Reference notes', '',
                  'Sources and ideas recorded without local skill files. Fetch from the source if one is wanted.', '',
                  '| Name | What it is | Source |', '|---|---|---|']
        for name in references:
            lines.append(f'| {name} | {cell(notes[name].get("purpose", ""))} | {cell(notes[name].get("source", ""), 120)} |')
    return ('\n'.join(lines) + '\n').encode('utf-8')


def plan(home: Path, sources: list[dict] | None = None) -> dict[Path, bytes]:
    state = home / '.ai-dev-workflow'
    agreement = read(ROOT / 'agreement/AGENTS.md').decode('utf-8').replace('{{STATE}}', state.as_posix()).encode('utf-8')
    out: dict[Path, bytes] = {
        state / 'global/AGENTS.md': agreement,
        home / '.codex/AGENTS.md': agreement,
        home / '.codex/pw.config.toml': read(ROOT / 'profiles/pw.config.toml'),
        home / '.claude/CLAUDE.md': ('@' + (state / 'global/AGENTS.md').as_posix() + '\n').encode('utf-8'),
    }
    out.update(tree(ROOT / 'agents/claude', home / '.claude/agents'))
    out.update(tree(ROOT / 'agents/codex', home / '.codex/agents'))
    # The catalog keeps the upstream original of grilling; only the installed copies get Philip's version.
    for skills_root in (home / '.claude/skills', home / '.agents/skills'):
        out.update(tree(ROOT / 'skills/grilling', skills_root / 'grilling'))
    out.update(tree(ROOT / 'catalog-local', state / 'catalog'))
    for entry in sources or []:
        for name in entry['skills']:
            folder = Path(entry['path']) / name
            if (folder / 'SKILL.md').is_file():
                out.update(tree(folder, state / 'catalog' / name))
    out[state / 'CATALOG-INDEX.md'] = build_index(state, out)
    return out


def run(home: Path, apply: bool, sources: list[dict] | None = None) -> list[tuple[str, Path]]:
    """Return the (action, path) changes; write them only when apply is True."""
    home = Path(home)
    changes, backup_root = [], None
    for path, data in plan(home, sources).items():
        if path.is_file() and path.read_bytes() == data:
            continue
        action = 'replace' if path.exists() else 'create'
        changes.append((action, path))
        if not apply:
            continue
        if action == 'replace':
            backup_root = backup_root or home / '.ai-dev-workflow/backups' / time.strftime('sync-%Y%m%d-%H%M%S')
            saved = backup_root / path.relative_to(home)
            saved.parent.mkdir(parents=True, exist_ok=True)
            saved.write_bytes(path.read_bytes())
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return changes


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--apply', action='store_true', help='write the changes (default: only list them)')
    parser.add_argument('--home', type=Path, default=Path.home(), help=argparse.SUPPRESS)
    args = parser.parse_args()
    sources = load_sources()
    changes = run(args.home, args.apply, sources)
    for action, path in changes:
        print(f'{action:8} {path}')
    for path in missing_sources(sources):
        print(f'skipped  {path} (not found on this machine)')
    if not changes:
        print('Everything is already in sync.')
    elif args.apply:
        print(f'\n{len(changes)} files written. Replaced files were backed up under {args.home / ".ai-dev-workflow/backups"}.')
    else:
        print(f'\n{len(changes)} files would change. Nothing was written. Run again with --apply to install.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
