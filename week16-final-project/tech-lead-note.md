# Technical Lead Note

I built this repository to deploy a small internal support page in the final-web
container. My Ansible playbook targets only the web inventory group. On a fresh
Debian or Ubuntu systemd host, it installs Docker and its Python HTTP dependency,
starts Docker, and enables the daemon at boot. It preserves an existing Docker installation.

The container uses an explicit unprivileged NGINX image tag, host loopback port
8080, and the named final-web-data volume. NGINX runs as UID 101 with dropped
capabilities, no-new-privileges, and a read-only root filesystem. Ansible places
root-owned, readable configuration and page files, and verifies their permissions.

I validated inventory, ping, syntax, and check mode before two normal runs through
GitHub Actions. The first run succeeded, and the second reported zero changes.
I included independent Docker state, logs, inspection, file modes, and host-side
HTTP checks to verify the running result. The report records the actual cloud
VM, cvnp1601-lab. Native terminal captures use its ordinary sindini account.

Another administrator can install the documented dependencies and rerun the same
playbook. Rollback captures logs and inspection output before stopping and removing
the container, while preserving its volume. The same playbook restores service.
The CI test also confirmed recovery after a Docker daemon restart. I documented
the separate two-reboot procedure needed to check full host boot persistence.
