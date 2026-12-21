"""Run pinned local Swift security rules and require nonempty full coverage."""
import json
from pathlib import Path
import subprocess
import tempfile


def scan(targets, outputs):
    subprocess.run([
        'semgrep', 'scan', '--config', '.github/semgrep', '--metrics=off',
        '--disable-version-check', '--no-git-ignore',
        '--max-target-bytes=0', '--timeout=0', *outputs, *targets,
    ], check=True)


# Harmless standard-library usage verifies the actual Swift security rule matches.
with tempfile.TemporaryDirectory() as tmp:
    control = Path(tmp) / 'control.swift'
    control.write_text('var generator = SystemRandomNumberGenerator()\n')
    report = Path(tmp) / 'control.json'
    scan([str(control)], ['--json-output', str(report)])
    result = json.loads(report.read_text())
    assert any(x['check_id'].endswith('insecure-random') for x in result['results']), result
    print('Harmless Swift audit control: PASS', flush=True)

Path('.semgrepignore').write_text('# Scan every explicitly enumerated tracked Swift file.\n')
files = subprocess.check_output(['git', 'ls-files', '-z', '--', '*.swift']).decode().split('\0')
files = sorted(x for x in files if x)
assert files, 'No tracked Swift source files'
scan(files, ['--json-output', 'swift-security.json', '--sarif-output', 'swift-security.sarif'])
report = json.loads(Path('swift-security.json').read_text())
scanned = {str(Path(x)) for x in report['paths']['scanned']}
missing = sorted(set(files) - scanned)
sarif = json.loads(Path('swift-security.sarif').read_text())
rules = sarif['runs'][0]['tool']['driver']['rules']
summary = {'expected': len(files), 'scanned': len(scanned), 'missing': missing,
           'rules': len(rules), 'findings': len(report['results']), 'errors': report['errors']}
Path('swift-security-coverage.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2), flush=True)
assert not missing, 'Swift coverage incomplete'
assert len(rules) == 2, 'Expected two pinned Swift security rules'
assert not report['errors'], 'Scanner reported errors; inspect evidence'
