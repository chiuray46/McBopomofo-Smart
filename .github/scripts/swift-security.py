"""Local security audits plus macro-aware Swift syntax validation; no cloud scan."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

CONFIG = '.github/swiftlint/security.yml'
BINARY = os.environ['SWIFTLINT_BINARY']
assert subprocess.check_output([BINARY, 'version'], text=True).strip() == '0.65.1'

def lint(files, output, reporter):
    result = subprocess.run([BINARY, 'lint', '--config', CONFIG, '--no-cache',
                             '--strict', '--reporter', reporter, *files],
                            text=True, capture_output=True)
    Path(output).write_text(result.stdout)
    print(result.stderr, flush=True)
    return result

with tempfile.TemporaryDirectory() as tmp:
    control = Path(tmp) / 'control.swift'
    control.write_text('import Testing\n@Test func control() {\n#expect(true)\nvar generator = SystemRandomNumberGenerator()\n}\n')
    subprocess.run(['xcrun', 'swiftc', '-frontend', '-parse', str(control)], check=True)
    result = lint([str(control)], str(Path(tmp) / 'control.json'), 'json')
    assert result.returncode == 2, result
    assert any(x['rule_id'] == 'security_random_audit' for x in json.loads(result.stdout))
    print('Harmless macro and security-rule control: PASS', flush=True)

files = sorted(x for x in subprocess.check_output(
    ['git', 'ls-files', '-z', '--', '*.swift']).decode().split('\0') if x)
assert files
# Parse only: no typechecking, builds, plugin execution or macro expansion.
for file in files:
    subprocess.run(['xcrun', 'swiftc', '-frontend', '-parse', file], check=True)
result = lint(files, 'swift-security.sarif', 'sarif')
count = re.search(r'in (\d+) files?\.', result.stderr)
assert count and int(count.group(1)) == len(files), 'Incomplete SwiftLint coverage'
sarif = json.loads(result.stdout)
summary = {'scanner': 'SwiftLint 0.65.1', 'rules': 2, 'syntax_parser': 'Xcode Swift frontend',
           'expected': len(files), 'scanned': int(count.group(1)), 'files': files,
           'findings': sum(len(x.get('results', [])) for x in sarif['runs']),
           'exit_code': result.returncode}
Path('swift-security-coverage.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2), flush=True)
assert result.returncode == 0, 'Strict security audits failed'
