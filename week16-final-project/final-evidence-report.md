# Final Evidence Report — CVNP1601 Week 16

**Author:** Sincere Harvey  
**Hostname:** `cvnp1601-lab`  
**UTC timestamp:** 2026-12-07T18:00:32+00:00  
**Execution environment:** GitHub-hosted Ubuntu 24.04 VM  
**Source commit:** `d4c25053c5d4130a883b32ddcfdc9b9c77fd3f93`  
**Deployment evidence status:** **PASS**

**Workflow run:** https://github.com/sindini1/cvnp1601-portfolio/actions/runs/47885048943

## Execution scope and limitations

The required live deployment captures passed, including a second run with zero changes.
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

- [x] **Comments and clear task names:** `site.yml`, `vars.yml`, and named capture/rollback steps.
- [x] **Least-privilege permissions verified:** `reports/permissions.txt`; UID 101, read-only storage, dropped capabilities in `reports/runtime_assertions.txt`.
- [x] **Timestamped logs / saved reports:** Each capture includes hostname, UTC timestamp, command, and exit status; Docker logs use timestamps.
- [x] **Evidence before restart/removal:** `scripts/rollback.sh` and the pre-replacement snapshot block in `site.yml`; CI test status shown separately below.
- [x] **Network state documented before exposure:** `reports/network_before.txt`, `reports/network_after.txt`, and inspect confirm loopback publishing.
- [x] **Hostname and timestamp in report header:** Recorded below; execution environment is explicitly identified.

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
README.md
ansible.cfg
collect-evidence.sh
evidence-report.txt
files/default.conf
files/index.html
final-evidence-report.md
inventory.ini
reports/check_mode.txt
reports/curl.txt
reports/daemon_restart.txt
reports/docker_enabled.txt
reports/docker_image.txt
reports/docker_inspect.json
reports/docker_inspect.txt
reports/docker_logs.txt
reports/docker_ps.txt
reports/docker_service.txt
reports/environment.txt
reports/final_first_run.txt
reports/final_second_run.txt
reports/git_diff.txt
reports/git_history.txt
reports/health.txt
reports/initial_commit.txt
reports/initial_structure.txt
reports/inventory.txt
reports/local_environment.txt
reports/local_inventory.txt
reports/local_ping.txt
reports/local_syntax_check.txt
reports/network_after.txt
reports/network_before.txt
reports/page.txt
reports/permissions.txt
reports/ping.txt
reports/restore_run.txt
reports/restore_verify.txt
reports/rollback-20261207T162806-6050/container.log
reports/rollback-20261207T162806-6050/context.txt
reports/rollback-20261207T162806-6050/inspect.json
reports/rollback-20261207T162806-6050/volume-after.json
reports/rollback-20261207T162806-6050/volume-before.json
reports/rollback-20261207T174119-6479/container.log
reports/rollback-20261207T174119-6479/context.txt
reports/rollback-20261207T174119-6479/inspect.json
reports/rollback-20261207T174119-6479/volume-after.json
reports/rollback-20261207T174119-6479/volume-before.json
reports/rollback-20261207T175952-6287/container.log
reports/rollback-20261207T175952-6287/context.txt
reports/rollback-20261207T175952-6287/inspect.json
reports/rollback-20261207T175952-6287/volume-after.json
reports/rollback-20261207T175952-6287/volume-before.json
reports/rollback_test.txt
reports/runtime_assertions.txt
reports/syntax_check.txt
reports/vm_identity.txt
reports/volume.txt
requirements.txt
requirements.yml
screenshots/manifest.json
screenshots/task01-first-commit.png
screenshots/task01-structure.png
screenshots/task02-check-mode.png
screenshots/task02-container-tasks.png
screenshots/task02-inventory.png
screenshots/task02-ping.png
screenshots/task02-playbook.png
screenshots/task02-settings.png
screenshots/task02-syntax-check.png
screenshots/task03-container.png
screenshots/task03-curl.png
screenshots/task03-first-run.png
screenshots/task03-inspect.png
screenshots/task03-logs.png
screenshots/task03-permissions.png
screenshots/task03-second-run.png
screenshots/task03-volume.png
screenshots/task04-readme.png
screenshots/task04-rollback.png
screenshots/task05-final-report.png
screenshots/task05-git-history.png
screenshots/task06-daemon-restart.png
screenshots/vm-identity.png
scripts/assert-runtime.py
scripts/capture-vm-terminal.py
scripts/capture.sh
scripts/render-report.py
scripts/rollback.sh
scripts/run-project.sh
scripts/verify-runtime.sh
site.yml
tech-lead-note.md
troubleshooting-narrative.md
vars.yml
week16-diagnosis.md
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
localhost                  : ok=19   changed=6    unreachable=0    failed=0    skipped=6    rescued=0    ignored=0   
```

**Second run recap:**

```text
localhost                  : ok=19   changed=0    unreachable=0    failed=0    skipped=6    rescued=0    ignored=0   
```

**Second-run zero-change result:** PASS.

| Command capture | Result |
| --- | --- |
| [inventory.txt](reports/inventory.txt) | PASS |
| [ping.txt](reports/ping.txt) | PASS |
| [syntax_check.txt](reports/syntax_check.txt) | PASS |
| [check_mode.txt](reports/check_mode.txt) | PASS |
| [final_first_run.txt](reports/final_first_run.txt) | PASS |
| [final_second_run.txt](reports/final_second_run.txt) | PASS |
| [docker_ps.txt](reports/docker_ps.txt) | PASS |
| [docker_logs.txt](reports/docker_logs.txt) | PASS |
| [docker_inspect.txt](reports/docker_inspect.txt) | PASS |
| [docker_image.txt](reports/docker_image.txt) | PASS |
| [volume.txt](reports/volume.txt) | PASS |
| [curl.txt](reports/curl.txt) | PASS |
| [page.txt](reports/page.txt) | PASS |
| [health.txt](reports/health.txt) | PASS |
| [docker_service.txt](reports/docker_service.txt) | PASS |
| [docker_enabled.txt](reports/docker_enabled.txt) | PASS |
| [permissions.txt](reports/permissions.txt) | PASS |
| [network_before.txt](reports/network_before.txt) | PASS |
| [network_after.txt](reports/network_after.txt) | PASS |
| [runtime_assertions.txt](reports/runtime_assertions.txt) | PASS |

### Local validation captures

- [local_environment.txt](reports/local_environment.txt)
- [local_inventory.txt](reports/local_inventory.txt)
- [local_ping.txt](reports/local_ping.txt)
- [local_syntax_check.txt](reports/local_syntax_check.txt)

These local checks do not substitute for live deployment output.

## Docker evidence and host HTTP verification

- Container: `/final-web`; image reference: `nginxinc/nginx-unprivileged:1.28.0-alpine`.
- Image ID: `sha256:4a0915357175dbe21d4a8a05fd0438580f6dbb950011b8f3e6495551ab22408f`.
- Running: `True`; health: `healthy`.
- Restart policy: `unless-stopped`.
- Ports: `{"8080/tcp": [{"HostIp": "127.0.0.1", "HostPort": "8080"}]}`.
- Complete mount and security settings: [Docker inspection](reports/docker_inspect.json).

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

- `rollback_test.txt`: PASS
- `restore_run.txt`: PASS
- `restore_verify.txt`: PASS
- `daemon_restart.txt`: PASS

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
