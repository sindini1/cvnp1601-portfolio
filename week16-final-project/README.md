# Week 16 — Docker with Ansible

**Sincere Harvey · CVNP1601-W16-FINAL · Linux Administration**

Ansible prepares a Debian/Ubuntu host and deploys a small internal support page
in an unprivileged NGINX container. The deployment includes persistent storage,
host-side verification, evidence collection, and a rollback that retains data.
See [final-evidence-report.md](final-evidence-report.md) for actual execution status;
file presence alone does not prove a successful deployment. My [terminal screenshots](#evidence-images) collect the saved test output and source excerpts in one place.

## What I Can Do Now

I combined Docker container management with a scoped, idempotent Ansible playbook that prepares a Linux host, deploys a persistent web service with explicit image, port, volume, and restart settings, verifies the result with Docker and curl, and documents rollback for another administrator.

## AI Tool Use Statement

AI (ChatGPT) helped draft the playbook structure, container tasks, diagnosis sections,
tech-lead note, troubleshooting narrative, and evidence-collection scripts. I used
syntax checks, check mode, two deployment runs, Docker inspection, and host-side curl
to validate the project through GitHub Actions. The saved reports document the actual
Ubuntu test host and show a second-run result of `changed=0`. I can explain why
`state: started` and `enabled: true` are both needed for Docker, why an explicit
container restart policy still depends on a running daemon, and why rollback saves
logs before removing the container while preserving the named volume.

## Prerequisites and scope

- A disposable **Ubuntu 24.04 or Debian 12/13 VM with systemd**, Python 3, and sudo
  access for package, file, and service administration.
- The Ansible control machine needs Python 3.11+; Python 3.12 is used in CI.
- Internet access to PyPI, Ansible Galaxy, the distribution package mirrors,
  and Docker Hub. Approximately 1 GB free disk space is sufficient for this small lab.
- This example uses rootful Docker with the **local volume driver**. It does not
  grant Docker-group membership or make the Docker socket world-writable.
- Port **8080** must be available on host loopback. Inspect it before deployment.
  No firewall rules are changed and no external interface is published.

From the repository root:

```bash
cd week16-final-project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
ansible-galaxy collection install -r requirements.yml
sudo -v
```

On a minimal Ubuntu/Debian control machine, install `python3-venv` and `git` with
the distribution package manager first. Ansible installs `docker.io` on the target
when Docker is absent and preserves an already-installed Docker implementation.
It installs `python3-requests`, places the files, and starts **and enables** Docker.
Ansible is privileged for those host tasks; the web process runs as UID/GID 101.

## Inventory

The cloud lab VM is named `cvnp1601-lab`, and the ordinary Linux account used for terminal captures is `sindini`. The workflow creates that actual account and sets the actual VM hostname before deployment.

`inventory.ini` targets just the `[web]` group and defaults to `localhost` using
a local connection and `/usr/bin/python3` on the managed host. Run it **inside the
VM you intend to configure**, not directly on a Windows workstation.

For a remote VM, create an ignored `inventory.local.ini`:

```ini
[web]
web01 ansible_host=192.0.2.10 ansible_user=student ansible_python_interpreter=/usr/bin/python3
```

Replace the documentation address with the real VM address, validate its SSH host
key, and use `-i inventory.local.ini` in the Ansible commands. Keep passwords and
private keys out of Git. Run Docker/curl evidence commands **on that target VM**.
The bundled evidence scripts and CI use the default local inventory.

## Service settings

The visible settings are in `vars.yml`; the `docker_container` tasks in `site.yml`
are the container configuration, so a separate Compose file is unnecessary.

| Setting | Value |
| --- | --- |
| Container | `final-web` |
| Image | `nginxinc/nginx-unprivileged:1.28.0-alpine` |
| Host binding → container port | `127.0.0.1:8080` → `8080/tcp` |
| Service URL, from the target | `http://127.0.0.1:8080/` |
| Health endpoint | `http://127.0.0.1:8080/healthz` |
| Named volume | `final-web-data` → `/usr/share/nginx/html:ro` |
| Host configuration | `/opt/cvnp1601-final/default.conf` → `/etc/nginx/conf.d/default.conf:ro` |
| Restart policy | `unless-stopped`; Docker service enabled at boot |
| Web process | UID/GID `101:101`; all Linux capabilities dropped |
| Writable scratch space | `/tmp`, a 16 MB tmpfs; root filesystem read-only |
| Limits | 128 MB RAM, 0.5 CPU; logs rotate at 10 MB × 3 |

The NGINX image uses an explicit version tag rather than `latest`. Tags are not
immutable; `reports/docker_image.txt` records the actual pulled image and digest.
Review image updates before production use. This is a lab service without TLS
or authentication and is deliberately bound to the host's loopback interface.
To view a remote VM from your workstation, use an SSH tunnel:

```bash
ssh -L 8080:127.0.0.1:8080 student@YOUR_VM
```

Then open `http://127.0.0.1:8080/` on your workstation. Inside the container NGINX
listens on all interfaces on port 8080; the host-side loopback restriction is separate.

## Exact validation and deployment commands

Run these from this directory on the intended lab host:

```bash
set -o pipefail
mkdir -p reports
ss -ltn | tee reports/network_before.txt
ansible-inventory -i inventory.ini --list | tee reports/inventory.txt
ansible web -i inventory.ini -m ping | tee reports/ping.txt
ansible-playbook -i inventory.ini site.yml --syntax-check | tee reports/syntax_check.txt
ansible-playbook -i inventory.ini site.yml --check | tee reports/check_mode.txt
ansible-playbook -i inventory.ini site.yml | tee reports/final_first_run.txt
ansible-playbook -i inventory.ini site.yml | tee reports/final_second_run.txt
bash scripts/verify-runtime.sh
python3 scripts/render-report.py
bash collect-evidence.sh
```

If sudo needs a password, add `--ask-become-pass` to the playbook commands.
For the timestamped capture of this entire sequence use:

```bash
bash scripts/run-project.sh
# Or, with interactive privilege escalation:
bash scripts/run-project.sh --ask-become-pass
```

Check mode predicts host preparation and explicitly skips Docker/volume/HTTP
tasks. A fresh host does not yet have the daemon, image, or volume those tasks
need. It does **not** prove the service exists. The two real runs and independent
runtime checks provide that evidence. The first run should have some changes and
`failed=0`; the second must have **`changed=0 unreachable=0 failed=0`**. Task counts
vary with existing host state, so no fabricated example recap is supplied.

## Independent verification

```bash
sudo docker ps
sudo docker logs --timestamps --tail 50 final-web
sudo docker inspect final-web
sudo docker volume inspect final-web-data
systemctl is-active docker
systemctl is-enabled docker
curl --fail -I http://127.0.0.1:8080/
curl --fail http://127.0.0.1:8080/healthz
```

Expect a running, healthy container, `active`, `enabled`, HTTP 200, and `ok` from
the health endpoint. `scripts/assert-runtime.py` checks captured inspection JSON
for the binding, named volume, non-root user, restart policy, and security settings.
File modes are independently recorded in `reports/permissions.txt`.

## Rollback and restoration

Before any manual restart or removal, preserve evidence. The rollback script stops
if any evidence capture fails. It saves logs, inspect JSON, volume metadata, hostname,
and UTC timestamp into a private `reports/rollback-*` directory before changing state.

```bash
bash scripts/rollback.sh
sudo docker ps -a --filter name=final-web
sudo docker volume inspect final-web-data
```

The container is removed; `final-web-data` remains. Restore the same configuration:

```bash
ansible-playbook -i inventory.ini site.yml
bash scripts/verify-runtime.sh
```

Ansible recopies the managed `index.html`; other volume files remain. For an image
rollback, select a **previously verified, available tag/digest** in `vars.yml`,
commit that change, and rerun the same playbook. Do not guess an image version.
The playbook saves existing container logs and configuration under
`/opt/cvnp1601-final/evidence/` before a predicted container replacement.

**Cleanup warning:** do not run `docker volume rm final-web-data`, `docker volume
prune`, or `docker system prune --volumes` during rollback. Those can destroy data.
There is no volume deletion in the automation. Copy any private production logs
to restricted storage instead of publishing them in this public coursework repo.

## Reboot verification

Starting a container and enabling the daemon are separate requirements. See
[week16-diagnosis.md](week16-diagnosis.md) for the exact repair and two-reboot
verification procedure. A Docker daemon restart test is useful but is **not** a
full host reboot test. The hosted workflow does not reboot its runner.

## Troubleshooting table

| Symptom | Evidence to preserve first | Next action |
| --- | --- | --- |
| Inventory or connection fails | `ansible-inventory -i inventory.ini --list`; ping output | Confirm `[web]`, the target address, SSH keys, and Python path. |
| Missing sudo password | Failed task and `sudo -l` | Supply `--ask-become-pass` or use an authorized admin account; do not embed a password. |
| Port already allocated | `ss -ltn`; `sudo docker ps -a` | Identify the owner before changing anything; do not kill an unrelated service. |
| Image pull fails | Ansible error; `sudo docker info` | Check DNS, registry reachability, rate limits, and the exact tag. |
| Container exits or fails health check | Timestamped logs and `docker inspect` | Check NGINX config, read permissions, writable `/tmp`, and in-container listener. |
| Container is up but curl fails | Logs, port bindings, host `curl` | Confirm host loopback port and NGINX's container listener; check from the host. |
| Works until reboot | Docker journal, `is-enabled`, inspect restart policy | Enable/start Docker; start an intentionally stopped container; verify through another reboot. |
| Second run changes state again | Both play recaps; `git diff`; inspect | Identify the changing task and fix drift; do not relabel the run as idempotent. |
| Named volume content is missing | Volume inspect and container mounts | Confirm the named volume still exists; restore from backup if it was deleted. |

## GitHub workflow and submission

`.github/workflows/week16-verify.yml` runs the default local inventory on an
ephemeral Ubuntu runner. It captures two runs and independent runtime evidence,
tests volume-preserving rollback/restoration, and tests a Docker daemon restart.
It uploads an artifact even after a failed run and commits the generated reports
back to the same branch after a successful run. It does not alter Weeks 1–15. Documentation, screenshots, and report-only uploads do not trigger another deployment, so adding VM evidence later will preserve that evidence.

The screenshots and logs are **cloud VM evidence**. A full host reboot is a separate verification step. If the instructor requires the personal lab VM or their own VM screenshots, rerun
there and add those captures. A passed workflow alone does not fulfill that extra
environment requirement. Check the report before submitting.

Commit `evidence-report.txt` with all required files present and a **PASS** deployment
status. Submit the repository URL in Brightspace:
`https://github.com/sindini1/cvnp1601-portfolio`. The repository is already public.
Brightspace submission is a separate student action.

## References

- [Ansible Docker container module](https://docs.ansible.com/projects/ansible/latest/collections/community/docker/docker_container_module.html)
- [Ansible systemd service module](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/systemd_service_module.html)
- [Docker restart policies](https://docs.docker.com/engine/containers/start-containers-automatically/)
- [Unprivileged NGINX image source](https://github.com/nginx/docker-nginx-unprivileged)

## Evidence images

The workflow captures these screenshots from a real terminal on a fresh
GitHub-hosted Ubuntu 24.04 VM. Its actual hostname is `cvnp1601-lab`, and the
ordinary terminal account is `sindini`. Bash expands the real username and
hostname in the green prompt. The screenshots are captured directly from the
terminal display, with no text drawn onto the image.

The authorized CI administrator runs the privileged deployment and Docker checks.
The ordinary account gets no new sudo rights or Docker-group membership. Its
terminal independently runs inventory, ping, syntax, identity, and HTTP checks,
and displays the other saved command reports. The commands visible in each
screenshot and `screenshots/manifest.json` identify exactly what was run.

All capture software runs in the cloud VM. Nothing needs to be installed on the
Windows work computer to view the workflow, reports, or screenshots in a browser.
The VM is temporary; the evidence remains committed in this repository.

| Task | Terminal screenshot | Original evidence |
| --- | --- | --- |
| VM | [Actual account and VM identity](screenshots/vm-identity.png) | [VM identity](reports/vm_identity.txt) |
| 1 | [Task 1 | Initial repository structure](screenshots/task01-structure.png) | [reports/initial_structure.txt](reports/initial_structure.txt) |
| 1 | [Task 1 | Initial Git commit](screenshots/task01-first-commit.png) | [reports/initial_commit.txt](reports/initial_commit.txt) |
| 2 | [Task 2 | Scoped Ansible inventory](screenshots/task02-inventory.png) | [reports/inventory.txt](reports/inventory.txt) |
| 2 | [Task 2 | Ansible ping](screenshots/task02-ping.png) | [reports/ping.txt](reports/ping.txt) |
| 2 | [Task 2 | Playbook: prepare the host](screenshots/task02-playbook.png) | [site.yml](site.yml) |
| 2 | [Task 2 | Playbook: container settings](screenshots/task02-container-tasks.png) | [site.yml](site.yml) |
| 2 | [Task 2 | Explicit deployment values](screenshots/task02-settings.png) | [vars.yml](vars.yml) |
| 2 | [Task 2 | Syntax check passed](screenshots/task02-syntax-check.png) | [reports/syntax_check.txt](reports/syntax_check.txt) |
| 2 | [Task 2 | Check mode and its boundaries](screenshots/task02-check-mode.png) | [reports/check_mode.txt](reports/check_mode.txt) |
| 3 | [Task 3 | First deployment run](screenshots/task03-first-run.png) | [reports/final_first_run.txt](reports/final_first_run.txt) |
| 3 | [Task 3 | Second run: changed=0](screenshots/task03-second-run.png) | [reports/final_second_run.txt](reports/final_second_run.txt) |
| 3 | [Task 3 | Running container and published port](screenshots/task03-container.png) | [reports/docker_ps.txt](reports/docker_ps.txt) |
| 3 | [Task 3 | Timestamped container logs](screenshots/task03-logs.png) | [reports/docker_logs.txt](reports/docker_logs.txt) |
| 3 | [Task 3 | Docker inspection](screenshots/task03-inspect.png) | [reports/docker_inspect.json](reports/docker_inspect.json) |
| 3 | [Task 3 | Named persistent volume](screenshots/task03-volume.png) | [reports/volume.txt](reports/volume.txt) |
| 3 | [Task 3 | Host HTTP verification: 200 OK](screenshots/task03-curl.png) | [reports/curl.txt](reports/curl.txt) |
| 3 | [Task 3 | File permission verification](screenshots/task03-permissions.png) | [reports/permissions.txt](reports/permissions.txt) |
| 4 | [Task 4 | README and AI tool use statement](screenshots/task04-readme.png) | [README.md](README.md) |
| 4 | [Task 4 | Evidence before rollback; retain the volume](screenshots/task04-rollback.png) | [README.md](README.md) |
| 5 | [Task 5 | Meaningful Git history](screenshots/task05-git-history.png) | [reports/git_history.txt](reports/git_history.txt) |
| 5 | [Task 5 | Report header and production standards](screenshots/task05-final-report.png) | [final-evidence-report.md](final-evidence-report.md) |
| 6 | [Additional test | Recovery after Docker restart](screenshots/task06-daemon-restart.png) | [reports/daemon_restart.txt](reports/daemon_restart.txt) |

To recreate the native screenshots, run **Week 16 - Deploy and collect evidence**
from the repository's Actions tab. The pipeline checks all screenshot hashes and
exit codes before committing the evidence. The capture implementation is in
`scripts/capture-vm-terminal.py`.
