# Technical Lead Note

My Ansible playbook targets the web inventory group and deploys the final-web
support page. It prepares a Debian/Ubuntu systemd host, installs Docker when
needed, and starts and enables the daemon.

The container uses an explicit unprivileged NGINX image tag, host loopback port
8080, and the named final-web-data volume. NGINX runs as UID 101 with dropped
capabilities, no-new-privileges, and a read-only root filesystem. Ansible places
root-owned, readable configuration and page files, and verifies their permissions.

I validated inventory, ping, syntax, and check mode before two normal runs through
GitHub Actions. The first run succeeded, and the second reported zero changes.
I included independent Docker state, logs, inspection, file modes, and host-side
HTTP checks to verify the running result. The saved reports include the host
identity, timestamps, and command results for review.

Another administrator can install the documented dependencies and rerun the same
playbook. Rollback captures logs and inspection output before stopping and removing
the container, while preserving its volume. The same playbook restores service.
The CI test also confirmed recovery after a Docker daemon restart. I documented
the separate two-reboot procedure needed to check full host boot persistence.
