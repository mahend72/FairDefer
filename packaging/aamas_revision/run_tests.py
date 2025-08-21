"""Run all sealed tests with the sole, audited AAMAS filename migration.

The original test file is a provenance artifact; edit a temporary copy instead.
No test, assertion, marker or fixture is removed or otherwise changed.
"""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent

def main():
    original = ROOT / 'tests/test_baf_verification.py'
    expected = '6fc8f17282712e0de2da8d816c68c3b7bb84ff18763002358fc3c9effc8a6e7d'
    assert hashlib.sha256(original.read_bytes()).hexdigest() == expected
    source = original.read_text()
    old, new = 'Fairdefer-manuscript.tex', 'AAMAS-manuscript.tex'
    assert source.count(old) == 1
    migrated = source.replace(old, new)
    # Check the complete AST, not just assertion counts: the filename is the
    # only permitted change to this integration/corruption test.
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and node.value == old:
            node.value = new
    assert ast.dump(tree) == ast.dump(ast.parse(migrated))
    with tempfile.TemporaryDirectory(prefix='fairdefer-aamas-tests-') as temp:
        staging = Path(temp)
        shutil.copytree(ROOT / 'tests', staging / 'tests', ignore=shutil.ignore_patterns('__pycache__'))
        (staging / 'scripts').symlink_to(ROOT / 'scripts', target_is_directory=True)
        (staging / 'tests/test_baf_verification.py').write_text(migrated)
        result = subprocess.run([sys.executable, '-B', '-m', 'pytest', '-q',
            '-p', 'no:cacheprovider', '-c', str(ROOT / 'pyproject.toml'),
            str(staging / 'tests'), '--junitxml', str(HERE / 'final_tests.xml')], cwd=ROOT)
    suites = ET.parse(HERE / 'final_tests.xml').getroot()
    counts = {key: sum(int(s.get(key, 0)) for s in suites.iter('testsuite'))
              for key in ('tests', 'failures', 'errors', 'skipped')}
    receipt = dict(counts, passed=counts['tests']-counts['failures']-counts['errors']-counts['skipped'],
        original_test_sha256=expected, adaptation={old: new},
        identical_assertions_and_logic=True, returncode=result.returncode)
    (HERE / 'final_tests.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(receipt, indent=2))
    assert result.returncode == 0 and counts == dict(tests=129, failures=0, errors=0, skipped=0)

if __name__ == '__main__':
    main()
