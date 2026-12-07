#!/usr/bin/env python3
"""Validate independent Docker inspect output, not a mock or a sample transcript."""
import json
from pathlib import Path

c = json.loads(Path('reports/docker_inspect.json').read_text())[0]
assert c['State']['Running'] is True, 'Container is not running'
assert c['State']['Health']['Status'] == 'healthy', 'Container is not healthy'
assert c['Config']['User'] == '101:101', 'Unexpected container user'
assert c['HostConfig']['RestartPolicy']['Name'] == 'unless-stopped'
assert c['HostConfig']['ReadonlyRootfs'] is True
assert 'ALL' in c['HostConfig']['CapDrop']
assert any(x.startswith('no-new-privileges') for x in c['HostConfig']['SecurityOpt'])
assert c['HostConfig']['PortBindings']['8080/tcp'] == [{'HostIp': '127.0.0.1', 'HostPort': '8080'}]
assert any(m.get('Name') == 'final-web-data' and m['Destination'] == '/usr/share/nginx/html'
           and m['RW'] is False for m in c['Mounts']), 'Missing read-only named volume'
assert 'CVNP1601-W16-FINAL' in Path('reports/page.txt').read_text()
print('PASS: running, healthy, non-root, restart policy, read-only filesystem, dropped capabilities,')
print('no-new-privileges, loopback-only port, persistent read-only volume, and expected page content.')
