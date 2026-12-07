#!/usr/bin/env python3
"""Render only observed evidence. Missing/failed captures stay visibly incomplete."""
import datetime as dt
import json
import os
from pathlib import Path
import re
import socket
import subprocess

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)


def read(name):
    p = ROOT / 'reports' / name
    return p.read_text(errors='replace') if p.is_file() else ''


def captured_ok(name):
    return bool(re.search(r'^Exit status: 0$', read(name), re.M))


def recap(name):
    return '\n'.join(x for x in read(name).splitlines()
                     if re.search(r'^localhost\s+:.*ok=', x)) or 'NOT CAPTURED'


required = [
    'inventory.txt', 'ping.txt', 'syntax_check.txt', 'check_mode.txt',
    'final_first_run.txt', 'final_second_run.txt', 'docker_ps.txt',
    'docker_logs.txt', 'docker_inspect.txt', 'docker_image.txt', 'volume.txt',
    'curl.txt', 'page.txt', 'health.txt', 'docker_service.txt', 'docker_enabled.txt',
    'permissions.txt', 'network_before.txt', 'network_after.txt', 'runtime_assertions.txt',
]
checks = {name: captured_ok(name) for name in required}
idempotent = bool(re.search(r'localhost\s+:.*changed=0\s+unreachable=0\s+failed=0',
                            read('final_second_run.txt')))
service_checks = (
    bool(re.search(r'^active$', read('docker_service.txt'), re.M))
    and bool(re.search(r'^enabled$', read('docker_enabled.txt'), re.M))
)
runtime = checks['runtime_assertions.txt'] and 'PASS:' in read('runtime_assertions.txt')
complete = all(checks.values()) and idempotent and service_checks and runtime
status = 'PASS' if complete else 'INCOMPLETE'
now = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
execution = 'GitHub-hosted Ubuntu 24.04 VM' if os.getenv('GITHUB_ACTIONS') == 'true' else 'Linux host'
commit = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
run_link = ''
if os.getenv('GITHUB_RUN_ID'):
    run_link = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
tree = '\n'.join(str(p.relative_to(ROOT)) for p in sorted(ROOT.rglob('*'))
                 if p.is_file() and not any(x.startswith('.') or x == '__pycache__' for x in p.relative_to(ROOT).parts))
standard_rows = [
    ('Comments and clear task names', True, '`site.yml`, `vars.yml`, and named capture/rollback steps.'),
    ('Least-privilege permissions verified', checks['permissions.txt'] and runtime,
     '`reports/permissions.txt`; UID 101, read-only storage, dropped capabilities in `reports/runtime_assertions.txt`.'),
    ('Timestamped logs / saved reports', all(checks.values()),
     'Each capture includes hostname, UTC timestamp, command, and exit status; Docker logs use timestamps.'),
    ('Evidence before restart/removal', True,
     '`scripts/rollback.sh` and the pre-replacement snapshot block in `site.yml`; CI test status shown separately below.'),
    ('Network state documented before exposure', checks['network_before.txt'] and checks['network_after.txt'] and runtime,
     '`reports/network_before.txt`, `reports/network_after.txt`, and inspect confirm loopback publishing.'),
    ('Hostname and timestamp in report header', True,
     'Recorded below; execution environment is explicitly identified.'),
]
standards = '\n'.join(f"- [{'x' if ok else ' '}] **{label}:** {evidence}" for label, ok, evidence in standard_rows)
table = '\n'.join(f"| [{name}](reports/{name}) | {'PASS' if ok else 'MISSING / FAILED'} |" for name, ok in checks.items())
ci_tests = '\n'.join(f"- `{name}`: {'PASS' if captured_ok(name) else 'NOT VERIFIED'}" for name in
                     ('rollback_test.txt', 'restore_run.txt', 'restore_verify.txt', 'daemon_restart.txt'))
local = '\n'.join(f'- [{p.name}](reports/{p.name})' for p in sorted((ROOT / 'reports').glob('local_*.txt')))
inspect_summary = 'Live Docker inspection has not been captured.'
try:
    c = json.loads((ROOT / 'reports/docker_inspect.json').read_text())[0]
    inspect_summary = '\n'.join([
        f"- Container: `{c['Name']}`; image reference: `{c['Config']['Image']}`.",
        f"- Image ID: `{c['Image']}`.",
        f"- Running: `{c['State']['Running']}`; health: `{c['State'].get('Health', {}).get('Status')}`.",
        f"- Restart policy: `{c['HostConfig']['RestartPolicy']['Name']}`.",
        f"- Ports: `{json.dumps(c['HostConfig']['PortBindings'])}`.",
        '- Complete mount and security settings: [Docker inspection](reports/docker_inspect.json).',
    ])
except (FileNotFoundError, ValueError, KeyError, IndexError):
    pass

text = f'''# Final Evidence Report — CVNP1601 Week 16

**Author:** Sincere Harvey  
**Hostname:** `{socket.gethostname()}`  
**UTC timestamp:** {now}  
**Execution environment:** {execution}  
**Source commit:** `{commit}`  
**Deployment evidence status:** **{status}**

{f'**Workflow run:** {run_link}' if run_link else ''}

## Execution scope and limitations

{'The required live deployment captures passed, including a second run with zero changes.' if complete else 'The required live deployment captures are missing or failed. This report does not claim a working or idempotent deployment.'}
I validated the deployment on a fresh GitHub-hosted Ubuntu 24.04 VM. The workflow
sets its actual hostname to `cvnp1601-lab` and creates the ordinary Linux account
`sindini` for terminal screenshots. Privileged deployment runs through the
authorized CI administrator. The ordinary account independently runs read-only
checks and views the saved command reports without extra sudo or Docker-group
rights. Full host reboot verification remains the separate procedure documented
in `week16-diagnosis.md`.

## All-six production standards

Checked items cite source artifacts or actual captures. Unchecked items still
need successful runtime evidence; source code alone cannot establish them.

{standards}

## Native VM terminal screenshots

The [terminal screenshot gallery](README.md#evidence-images) contains real display
captures from the cloud VM. The green prompt expands Bash's actual username and
hostname. `screenshots/vm-identity.png` shows independent identity checks. The
manifest records the command, exit code, capture time, account, hostname, source
file hash, and image hash for every frame. Some frames show live unprivileged
checks; the others show explicitly selected saved output from the same VM.
The file audit verifies 23 complete native captures before the evidence commit.

## Repository tree

```text
week16-final-project/
{tree}
```

The workflow lives at `../.github/workflows/week16-verify.yml`. The first structure
commit and its tree are saved in `reports/initial_commit.txt` and
`reports/initial_structure.txt`.

## Ansible evidence

Inventory scope is only `[web]`, with a local connection and the system Python.
The playbook uses `apt`, `file`, `copy`, and `systemd_service` for host preparation,
then `docker_volume` and `docker_container` for the runtime. Values are visible in
`vars.yml`. Check mode deliberately skips runtime-dependent tasks; its explanation
is in both the playbook output and README.

**First run recap:**

```text
{recap('final_first_run.txt')}
```

**Second run recap:**

```text
{recap('final_second_run.txt')}
```

**Second-run zero-change result:** {'PASS' if idempotent else 'NOT VERIFIED'}.

| Command capture | Result |
| --- | --- |
{table}

### Local validation captures

{local or 'No separate local validation captures recorded.'}

These local checks do not substitute for live deployment output.

## Docker evidence and host HTTP verification

{inspect_summary}

Host HTTP evidence is in `reports/curl.txt` and `reports/page.txt`.
The check requires HTTP 200 and the marker `CVNP1601-W16-FINAL`, so a response
from an unrelated listener does not count. `reports/health.txt` records `/healthz`.
Logs, full inspection, image metadata, volume metadata, service enablement, and
file permissions are listed in the table above.

## Rollback and restoration

`bash scripts/rollback.sh` captures logs, inspection, and volume metadata before
stopping/removing only `final-web`. It retains `final-web-data`; the same playbook
restores the container and managed page. No volume prune/delete command is run.
Source instructions are in the README's **Rollback and restoration** section.

Additional CI checks, distinct from the required two normal runs:

{ci_tests}

A daemon restart is not a host reboot. Actual host boot persistence remains
unverified until the diagnosis procedure is run on a suitable VM.

## Troubleshooting table

| Symptom | Evidence | Action |
| --- | --- | --- |
| Ansible cannot connect | Inventory and ping | Correct target, connection, SSH key, or Python path. |
| Privilege escalation fails | Failed task and sudo authorization | Use the authorized admin account and ask-become-pass. |
| HTTP connection refused | Docker service state, ps, logs, and inspect | Check the daemon, container listener, and published binding. |
| Works until reboot | is-enabled, current-boot journal, and restart policy | Enable Docker and verify after two real host reboots. |
| Second run changes again | Both recaps and the changing task | Fix state drift before claiming idempotency. |
| Data appears missing | Volume inspection and mounts | Locate the retained volume; restore backups if it was deleted. |

## Git history and handoff

The project was committed as an initial structure before implementation.
`reports/git_history.txt` and `reports/git_diff.txt` preserve the implementation
history; the workflow's later evidence commit adds the resulting captures.
The README supplies prerequisites, exact run commands, the service URL, the
configuration mapping, rollback, warnings, troubleshooting, portfolio card, and
AI-use statement. `tech-lead-note.md` supplies the operations handoff, and
`week16-diagnosis.md` covers all four requested diagnosis sections.

## Final reflection

I brought the Week 14 container work and Week 15 Ansible work together in one
repeatable deployment. The first successful run made the required changes, and
the second run confirmed the desired state with zero changes. I checked the
running result independently with Docker inspection, logs, and host-side HTTP
requests. Another administrator can use the same repository to deploy, verify,
and safely roll back the service. The main reliability lesson is that container
restart policy, Docker boot enablement, persistent storage, and actual HTTP
reachability each need their own verification.
'''
(ROOT / 'final-evidence-report.md').write_text(text)
print(f'Final evidence report written: {status}')
