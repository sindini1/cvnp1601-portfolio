# Week 16 — Dark Evidence Views

I included these dark transcript views so the deployment evidence is easy to read.
They are rendered from the saved reports and source files. Each image identifies
its source and labels any excerpt or
selected JSON fields. The original text reports retain the complete command output.
These are transcript images; original terminal screenshots are a separate capture type.

The deployment reports were captured on the GitHub Actions Ubuntu host
`runnervmdxvd2`. My lab VM is `cvnp1601-lab`; these images keep the actual test-host
identity. Original VM terminal screenshots can be added after running the project there.

| Task | Evidence image | Original source | View |
| --- | --- | --- | --- |
| 1 | [Task 1 | Initial repository structure](task01-structure.png) | [reports/initial_structure.txt](../reports/initial_structure.txt) | Complete source file |
| 1 | [Task 1 | Initial Git commit](task01-first-commit.png) | [reports/initial_commit.txt](../reports/initial_commit.txt) | Complete source file |
| 2 | [Task 2 | Scoped Ansible inventory](task02-inventory.png) | [reports/inventory.txt](../reports/inventory.txt) | Complete source file |
| 2 | [Task 2 | Ansible ping](task02-ping.png) | [reports/ping.txt](../reports/ping.txt) | Complete source file |
| 2 | [Task 2 | Playbook: prepare the host](task02-playbook.png) | [site.yml](../site.yml) | Source lines 1-75 |
| 2 | [Task 2 | Playbook: container settings](task02-container-tasks.png) | [site.yml](../site.yml) | Source lines 130-172 |
| 2 | [Task 2 | Explicit deployment values](task02-settings.png) | [vars.yml](../vars.yml) | Complete source file |
| 2 | [Task 2 | Syntax check passed](task02-syntax-check.png) | [reports/syntax_check.txt](../reports/syntax_check.txt) | Complete source file |
| 2 | [Task 2 | Check mode and its boundaries](task02-check-mode.png) | [reports/check_mode.txt](../reports/check_mode.txt) | Complete source file |
| 3 | [Task 3 | First deployment run](task03-first-run.png) | [reports/final_first_run.txt](../reports/final_first_run.txt) | Recorded header, final tasks, and recap excerpt |
| 3 | [Task 3 | Second run: changed=0](task03-second-run.png) | [reports/final_second_run.txt](../reports/final_second_run.txt) | Recorded header, final tasks, and recap excerpt |
| 3 | [Task 3 | Running container and published port](task03-container.png) | [reports/docker_ps.txt](../reports/docker_ps.txt) | Complete source file |
| 3 | [Task 3 | Timestamped container logs](task03-logs.png) | [reports/docker_logs.txt](../reports/docker_logs.txt) | Complete source file |
| 3 | [Task 3 | Docker inspection](task03-inspect.png) | [reports/docker_inspect.json](../reports/docker_inspect.json) | Selected fields from the recorded inspection JSON |
| 3 | [Task 3 | Named persistent volume](task03-volume.png) | [reports/volume.txt](../reports/volume.txt) | Complete source file |
| 3 | [Task 3 | Host HTTP verification: 200 OK](task03-curl.png) | [reports/curl.txt](../reports/curl.txt) | Complete source file |
| 3 | [Task 3 | File permission verification](task03-permissions.png) | [reports/permissions.txt](../reports/permissions.txt) | Complete source file |
| 4 | [Task 4 | README and AI tool use statement](task04-readme.png) | [README.md](../README.md) | README opening sections |
| 4 | [Task 4 | Evidence before rollback; retain the volume](task04-rollback.png) | [README.md](../README.md) | Rollback and restoration section |
| 5 | [Task 5 | Meaningful Git history](task05-git-history.png) | [reports/git_history.txt](../reports/git_history.txt) | Complete source file |
| 5 | [Task 5 | Report header and production standards](task05-final-report.png) | [final-evidence-report.md](../final-evidence-report.md) | Header, execution scope, and all-six standards checklist |
| 6 | [Additional test | Recovery after Docker restart](task06-daemon-restart.png) | [reports/daemon_restart.txt](../reports/daemon_restart.txt) | Complete source file |

## Regenerate from a new real run

After collecting fresh reports on the deployment host, install the optional
image-rendering dependency and recreate these views:

```bash
python -m pip install Pillow
python3 scripts/render-evidence-images.py
```

This does not execute a deployment or change the saved logs. The view for Task 6
shows the additional daemon restart test; the required four-part reboot diagnosis
is in [week16-diagnosis.md](../week16-diagnosis.md).
