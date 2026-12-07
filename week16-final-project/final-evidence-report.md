# Final Evidence Report — CVNP1601 Week 16

**Author:** Sincere Harvey  
**Hostname:** `949be5bab2b5`  
**UTC timestamp:** 2026-12-07T16:24:54+00:00  
**Execution environment:** Editing/validation workspace  
**Source commit:** `2c585a4a8bbda3f1cb2eaae2c6f6b3bc01759f1d`  
**Deployment evidence status:** **INCOMPLETE**



## Execution scope and limitations

The required live deployment captures are missing or failed. This report does not claim a working or idempotent deployment.
No student-owned VM was supplied. GitHub runner output, when present, is CI
evidence. No full host reboot was performed by this workflow. The two-reboot
procedure in `week16-diagnosis.md` is a verification plan, not a completed test.
If the instructor requires the personal VM or screenshots, that evidence must be
added before submission. The student should review the AI disclosure and writing.

## All-six production standards

Checked items cite source artifacts or actual captures. Unchecked items still
need successful runtime evidence; source code alone cannot establish them.

- [x] **Comments and clear task names:** `site.yml`, `vars.yml`, and named capture/rollback steps.
- [ ] **Least-privilege permissions verified:** `reports/permissions.txt`; UID 101, read-only storage, dropped capabilities in `reports/runtime_assertions.txt`.
- [ ] **Timestamped logs / saved reports:** Each capture includes hostname, UTC timestamp, command, and exit status; Docker logs use timestamps.
- [x] **Evidence before restart/removal:** `scripts/rollback.sh` and the pre-replacement snapshot block in `site.yml`; CI test status shown separately below.
- [ ] **Network state documented before exposure:** `reports/network_before.txt`, `reports/network_after.txt`, and inspect confirm loopback publishing.
- [x] **Hostname and timestamp in report header:** Recorded below; execution environment is explicitly identified.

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
reports/README.md
reports/git_diff.txt
reports/git_history.txt
reports/initial_commit.txt
reports/initial_structure.txt
reports/local_environment.txt
reports/local_inventory.txt
reports/local_ping.txt
reports/local_syntax_check.txt
requirements.txt
requirements.yml
scripts/assert-runtime.py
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
NOT CAPTURED
```

**Second run recap:**

```text
NOT CAPTURED
```

**Second-run zero-change result:** NOT VERIFIED.

| Command capture | Result |
| --- | --- |
| [inventory.txt](reports/inventory.txt) | MISSING / FAILED |
| [ping.txt](reports/ping.txt) | MISSING / FAILED |
| [syntax_check.txt](reports/syntax_check.txt) | MISSING / FAILED |
| [check_mode.txt](reports/check_mode.txt) | MISSING / FAILED |
| [final_first_run.txt](reports/final_first_run.txt) | MISSING / FAILED |
| [final_second_run.txt](reports/final_second_run.txt) | MISSING / FAILED |
| [docker_ps.txt](reports/docker_ps.txt) | MISSING / FAILED |
| [docker_logs.txt](reports/docker_logs.txt) | MISSING / FAILED |
| [docker_inspect.txt](reports/docker_inspect.txt) | MISSING / FAILED |
| [docker_image.txt](reports/docker_image.txt) | MISSING / FAILED |
| [volume.txt](reports/volume.txt) | MISSING / FAILED |
| [curl.txt](reports/curl.txt) | MISSING / FAILED |
| [page.txt](reports/page.txt) | MISSING / FAILED |
| [health.txt](reports/health.txt) | MISSING / FAILED |
| [docker_service.txt](reports/docker_service.txt) | MISSING / FAILED |
| [docker_enabled.txt](reports/docker_enabled.txt) | MISSING / FAILED |
| [permissions.txt](reports/permissions.txt) | MISSING / FAILED |
| [network_before.txt](reports/network_before.txt) | MISSING / FAILED |
| [network_after.txt](reports/network_after.txt) | MISSING / FAILED |
| [runtime_assertions.txt](reports/runtime_assertions.txt) | MISSING / FAILED |

### Local validation captures

- [local_environment.txt](reports/local_environment.txt)
- [local_inventory.txt](reports/local_inventory.txt)
- [local_ping.txt](reports/local_ping.txt)
- [local_syntax_check.txt](reports/local_syntax_check.txt)

These local checks do not substitute for live deployment output.

## Docker evidence and host HTTP verification

Live Docker inspection has not been captured.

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

- `rollback_test.txt`: NOT VERIFIED
- `restore_run.txt`: NOT VERIFIED
- `restore_verify.txt`: NOT VERIFIED
- `daemon_restart.txt`: NOT VERIFIED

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

Another administrator can recreate the defined service from the repository,
run the same verification sequence, and compare the second recap with the first.
That is a claim this evidence must demonstrate, not something file presence proves.
The handoff separates container policy, daemon boot configuration, persistent
storage, and HTTP reachability so each can be investigated independently.
AI assisted the implementation and documentation; the student still needs to
review the work and be able to explain the commands before submitting it.
