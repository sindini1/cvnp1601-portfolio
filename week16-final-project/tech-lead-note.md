# Technical Lead Note

This repository deploys a small internal support page in the final-web container.
Ansible targets only the web inventory group. On a fresh Debian or Ubuntu systemd
host, it installs Docker and its Python HTTP dependency, starts Docker, and enables
the daemon at boot. An existing Docker installation is kept rather than replaced.

The container uses an explicit unprivileged NGINX image tag, host loopback port
8080, and the named final-web-data volume. NGINX runs as UID 101 with dropped
capabilities, no-new-privileges, and a read-only root filesystem. Ansible places
root-owned, readable configuration and page files, and verifies their permissions.

The evidence sequence checks inventory, ping, syntax, and check mode before two
normal runs. The second recap must show zero changes. Independent Docker state,
logs, inspection, file modes, and host-side HTTP checks test the actual result.
The final evidence report states which checks ran and which remain outstanding;
CI execution is identified separately from a personal lab VM.

Another administrator can install the documented dependencies and rerun the same
playbook. Rollback captures logs and inspection output before stopping and removing
the container, while preserving its volume. The same playbook restores service.
Full host reboot verification remains separate from a Docker daemon restart and
must not be claimed without the required boot IDs and post-boot checks.
