# Week 16 — Reboot Break/Fix Diagnosis

This diagnosis analyzes the assignment's supplied transcript. It is separate
from the live execution evidence for this repository.

## State

1. `curl -I http://localhost:8080` receives connection refused. The expected HTTP
   endpoint is not accepting connections; this does not identify the cause by itself.
2. `docker ps` displays no running containers in the supplied transcript. That
   tells me the service is not shown running in the queried Docker context.
3. The first `docker ps -a` also displays no entries. That does not prove Docker
   deleted the container. In fact, the same container becomes visible after the
   daemon starts, so I would not remove data or recreate anything based on this line.
4. `systemctl is-active docker` returns `inactive`. The system Docker service
   is not currently running, which blocks the usual rootful container service.
5. `sudo systemctl start docker` starts the daemon for the current boot. It does
   not enable the service for later boots.
6. The next `docker ps -a` shows `final-web`, its image, and `Exited (0)` from
   41 hours ago. Exit code zero is a successful exit, not evidence of a crash.
   The container still exists but is stopped. I would inspect the exit timestamps
   and logs before guessing why it stayed stopped after the daemon was started.
7. `systemctl is-enabled docker` returns `disabled`. Docker is not configured
   to start automatically through its normal systemd enablement at boot.

One transcript detail needs care: with the usual Docker CLI and an inactive
daemon, `docker ps` normally prints a connection error, not just an empty table.
I would check `docker context show` and `DOCKER_HOST` if reproducing that inconsistency.
The explicit `inactive`/`disabled` service results and the later visible container
still support the intended diagnosis; the earlier empty output is not proof of deletion.

## Root cause

The most likely boot-time failure is that **the Docker daemon was disabled**.
The container's correctly configured `unless-stopped` restart policy is managed
by Docker; it cannot start a Docker daemon that never starts at boot. The clean
exit does not support the teammate's crash theory, and rerunning everything would
hide the actual boot configuration problem unless the playbook also enables Docker.

The later stopped state does not establish a second root cause. An intentionally
stopped container can remain stopped under `unless-stopped`, so that is a reason
to inspect and explicitly start it if needed after fixing daemon enablement.
The implementation in `site.yml` addresses both layers explicitly.

## Remediation

Fix the daemon first without deleting the container or its volume:

```bash
sudo systemctl enable --now docker
systemctl is-enabled docker
systemctl is-active docker
sudo docker inspect final-web --format '{{json .HostConfig.RestartPolicy}}'
sudo docker ps -a --filter name=final-web
```

If `final-web` is still stopped, preserve evidence and start that same container:

```bash
umask 077
mkdir -p reports/reboot-repair
date -u +%FT%TZ > reports/reboot-repair/timestamp.txt
hostname > reports/reboot-repair/hostname.txt
sudo journalctl -u docker -b --no-pager > reports/reboot-repair/docker-journal.txt
sudo docker logs --timestamps --tail 100 final-web > reports/reboot-repair/container.log 2>&1
sudo docker inspect final-web > reports/reboot-repair/inspect.json
sudo docker start final-web
curl --fail -I http://localhost:8080
```

The assignment says the restart policy is already correct, so I would not change
it blindly. `docker start` preserves the existing name, ports, image, and volume.
If startup fails, inspect the saved logs and the new exit state before deciding
whether a configuration change or image rollback is needed.

## Verification

I need both **boot/service evidence** and **independent application evidence**.
An `active` service by itself does not prove HTTP works; a successful curl before
a reboot does not prove the enablement fix persists.

Before the first controlled lab reboot, save the boot ID and configuration:

```bash
mkdir -p reports
cat /proc/sys/kernel/random/boot_id > reports/before_reboot_boot_id.txt
systemctl is-enabled docker
sudo docker inspect final-web --format '{{.HostConfig.RestartPolicy.Name}}'
sudo docker ps --filter name=final-web
# Once the maintenance window is ready:
sudo reboot
```

After reconnecting, do not rerun Ansible or manually start Docker/the container:

```bash
cat /proc/sys/kernel/random/boot_id > reports/after_reboot1_boot_id.txt
if cmp -s reports/before_reboot_boot_id.txt reports/after_reboot1_boot_id.txt; then
    echo 'FAIL: boot ID did not change'
else
    echo 'New boot confirmed'
fi
systemctl is-enabled docker
systemctl is-active docker
sudo journalctl -u docker -b --no-pager
sudo docker ps --filter name=final-web
sudo docker inspect final-web --format '{{.State.Running}} {{.HostConfig.RestartPolicy.Name}}'
curl --fail -I http://localhost:8080
```

The boot ID must differ, Docker must be `enabled` and `active`, the existing
container must be running with `unless-stopped`, and curl must return HTTP 200.
Save those outputs with timestamps. This covers systemd boot persistence and
the actual network response independently.

Perform a **second controlled reboot**, then repeat these checks without a
manual start or playbook run. Compare the new boot ID to `after_reboot1_boot_id.txt`
and save it as `after_reboot2_boot_id.txt`. Only then can I claim that the repair
survived a second full host reboot. A daemon restart in CI is useful additional
evidence, but it does not replace either host reboot.
