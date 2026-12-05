"""Validate distributable skill structure and common private-data remnants, offline."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'prd-craft'
errors = []
required = ['SKILL.md', 'references/writing.md', 'references/extensions.md',
            'references/review.md', 'references/medium-prd.md', 'assets/prd-template.md',
            'assets/prd-medium-template.md', 'assets/example-small-change.md',
            'assets/example-medium-excerpt.md']
for name in required:
    if not (SKILL / name).is_file():
        errors.append(f'Missing skill file: {name}')
entry = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
if not re.match(r'\A---\nname: prd-craft\ndescription: Use when .+\n---\n', entry):
    errors.append('Invalid skill frontmatter')
if len(entry.splitlines()) >= 500:
    errors.append('Skill entry should be below 500 lines')
patterns = {
    'private home path': r'/Users/|[A-Z]:\\Users\\',
    'internal document URL': r'https?://[^\s)]+(?:feishu\.cn|larksuite\.com|figma\.com)/',
    'credential material': r'(?i)gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-ant-[A-Za-z0-9_-]{20,}|-----BEGIN .*PRIVATE KEY',
    'local project name': r'(?i)avant|autel|xiaoxinyu|天盾',
}
for file in ROOT.rglob('*'):
    if not file.is_file() or any(part in {'.git', '__pycache__'} for part in file.relative_to(ROOT).parts):
        continue
    if file.suffix not in {'.md', '.json'}:
        continue
    text = file.read_text(encoding='utf-8')
    for label, pattern in patterns.items():
        if re.search(pattern, text):
            errors.append(f'{file.relative_to(ROOT)}: {label}')
    if file.suffix == '.md':
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', text):
            if re.match(r'^[a-z]+:|^#', target):
                continue
            local = target.split('#', 1)[0]
            if local and not (file.parent / local).is_file():
                errors.append(f'{file.relative_to(ROOT)}: broken link {target}')
    if file.stat().st_size > 100_000:
        errors.append(f'{file.relative_to(ROOT)}: unexpectedly large text file')
evals = json.loads((ROOT / 'evals' / 'evals.json').read_text(encoding='utf-8'))
if evals.get('skill_name') != 'prd-craft' or len(evals.get('evals', [])) != 5:
    errors.append('Expected five behavioral scenarios')
for case in evals['evals']:
    if not case.get('prompt') or not case.get('assertions'):
        errors.append(f'Incomplete evaluation {case.get("id")}')
if errors:
    raise SystemExit('\n'.join(errors))
print('PASS: skill metadata, 9 bundled files, Markdown links, 5 scenarios, privacy patterns and size checks')
print('NOTE: static checks do not replace manual privacy or behavioral review')
