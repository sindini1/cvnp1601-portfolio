#!/usr/bin/env python3
"""Check independent runtime reports and native screenshot provenance."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent

def read(name):
    return (ROOT / name).read_text()

def verify_runtime():
    for name in ('first_run', 'second_run'):
        text = read(f'reports/{name}.txt')
        recap = re.search(r'localhost\s+:\s+ok=(\d+)\s+changed=(\d+)\s+unreachable=(\d+)\s+failed=(\d+)', text)
        assert recap, name
        ok, changed, unreachable, failed = map(int, recap.groups())
        assert ok > 0 and unreachable == failed == 0, name
        assert (changed > 0 if name == 'first_run' else changed == 0), name
        assert 'Exit status: 0' in text, name
    service = read('reports/service.txt')
    assert re.search(r'^active$', service, re.M) and re.search(r'^enabled$', service, re.M)
    assert re.search(r'^HTTP/\S+ 200\b', read('reports/curl.txt'), re.M)
    assert 'Ansible-managed web server' in read('reports/page.txt')
    assert 'PASS: nginx can read the managed page and cannot rewrite it.' in read('reports/permissions.txt')
    assert 'root:root 755 /var/www/html' in read('reports/permissions.txt')
    assert 'root:root 644 /var/www/html/index.html' in read('reports/permissions.txt')
    for name in ('inventory', 'ping', 'syntax_check', 'check_mode', 'service', 'curl', 'page', 'permissions'):
        assert 'Exit status: 0' in read(f'reports/{name}.txt'), name
    assert '"ping": "pong"' in read('reports/ping.txt')
    assert 'Content copy and service' in read('reports/check_mode.txt')
    print('Deployment verification: PASS (two runs, independent service/HTTP/content/permission checks)')

def verify_full():
    verify_runtime()
    assert re.search(r'localhost\s+:.*changed=0\s+unreachable=0\s+failed=0', read('reports/approved_run.txt'))
    scope = read('reports/privilege_scope.txt')
    # Command headers quote the script too; count only actual result lines.
    assert len(re.findall(r'^DENIED as expected \(exit [1-9]\d*\):.*$', scope, re.M)) == 5
    assert re.search(r'^PASS: approved deployment succeeds', scope, re.M)
    assert re.search(r'\nExit status: 0\s*\Z', scope)
    manifest = json.loads(read('screenshots/manifest.json'))
    assert manifest['kind'] == 'native-terminal-captures' and manifest['complete']
    assert manifest['user'] == 'sindini' and manifest['hostname'] == 'cvnp1601-lab'
    assert len(manifest['images']) == 23
    for view in manifest['images']:
        assert view['exit_status'] == 0 and view['hostname'] == 'cvnp1601-lab' and view['user'] == 'sindini'
        assert hashlib.sha256((ROOT / view['source']).read_bytes()).hexdigest() == view['source_sha256'], view['source']
        assert hashlib.sha256((ROOT / 'screenshots' / view['file']).read_bytes()).hexdigest() == view['image_sha256'], view['file']
    assert sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob('README.md')) == ['README.md']
    print('Unattended privilege boundary: PASS (fixed approved run and five denied alternatives)')
    print('Native VM terminal screenshots: PASS (23 real display captures, identity and hashes verified)')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--runtime-only', action='store_true')
    args = parser.parse_args()
    verify_runtime() if args.runtime_only else verify_full()
