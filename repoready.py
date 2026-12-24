"""Read-only repository inventory. Never runs project code."""
import argparse
import json
import os
import re
from pathlib import Path

SKIP = {'.git', 'node_modules', '.venv', 'venv', '__pycache__',
        'vendor', 'dist', 'build', '.tox', '.cache'}


def inventory(root):
    if not root.is_dir():
        raise ValueError('Expected a repository directory')
    def fail(error):
        raise error
    for base, dirs, files in os.walk(root, onerror=fail):
        dirs[:] = sorted(set(dirs) - SKIP)
        for name in sorted(files):
            path = Path(base) / name
            if not path.is_symlink() and path.is_file() and path.stat().st_size:
                yield path.relative_to(root).as_posix()


def audit(root):
    files = sorted(inventory(root))

    def find(pattern):
        return next((f for f in files if re.fullmatch(pattern, f, re.I)), None)

    readme = find(r'readme(?:\.(?:md|rst|txt|adoc))?')
    docs = ''
    if readme:
        with (root / readme).open(encoding='utf8', errors='replace') as handle:
            docs = handle.read(100000)
    version = find(r'version(?:\.txt)?')
    if 'package.json' in files:
        try:
            data = json.loads((root/'package.json').read_text(encoding='utf8'))
            if isinstance(data, dict) and isinstance(data.get('version'), str) and data['version'].strip():
                version = 'package.json'
        except ValueError:
            pass
    if 'pyproject.toml' in files:
        config = (root/'pyproject.toml').read_text(encoding='utf8', errors='replace')
        if re.search(r'''(?m)^\s*version\s*=\s*["'][^"']+["']''', config):
            version = 'pyproject.toml'
    return [
        ('README', readme, 'Describe the project and who benefits.'),
        ('Getting started', readme if re.search(r'(?i)\b(install\w*|quick ?start|getting started|usage|how to run)\b',docs) else None,
         'Add installation steps and a runnable example to the README.'),
        ('License', find(r'(licen[cs]e|copying)(\.(md|txt|rst))?'),
         'Add the full chosen license so others know the reuse terms.'),
        ('Tests', find(r'(?:.*/)?(?:test_[^/]+|[^/]+_test|[^/]+\.(?:test|spec)|tests?)\.(py|js|jsx|ts|tsx|go|rb|html|rs)'),
         'Cover a successful run and an invalid input with automated tests.'),
        ('CI', find(r'\.github/workflows/[^/]+\.ya?ml|\.gitlab-ci\.ya?ml|\.circleci/config\.ya?ml|Jenkinsfile'),
         'Run the test command on clean checkouts for each proposed change.'),
        ('Version', version, 'Record a release identifier in VERSION or package metadata.'),
        ('Release notes', find(r'(changelog|changes|news)(\.(md|txt|rst))?'),
         'Add a CHANGELOG.md entry describing changes and migration steps.'),
    ]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, nargs='?', default=Path.cwd())
    args = parser.parse_args()
    try:
        results = audit(args.directory)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    gaps = sum(not evidence for _, evidence, _ in results)
    print(f'RepoReady | {args.directory} | {gaps} gaps')
    for name, evidence, fix in results:
        mark = 'FOUND' if evidence else 'CHECK'
        print(f'{mark}  {name:17} {evidence or fix}')
    raise SystemExit(int(bool(gaps)))
