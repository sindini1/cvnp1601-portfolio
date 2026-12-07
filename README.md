# CVNP1601 Linux Administration Portfolio

Coursework and evidence for CVNP1601. One folder per week.

## What I Can Do
Mapped a Linux lab VM over SSH, filtered /var/log/syslog with grep and safe redirection, and documented a break-fix for an overwritten evidence file.

Edited a server note in vim, wrote a short nano note, pulled active SSH settings with grep -v, and built an accepted-login access report with awk. Diagnosed an unsorted uniq IP count before it could reach security.

Provisioned a Linux user, added targeted group membership, and granted one sudo command without giving full root access.

I configured a shared Linux directory with sticky bit, SGID, and ACLs so team access is collaborative without giving unnecessary delete or write rights. I also documented why SUID on a backup script does not grant root.

This script automates nginx installation and service configuration on a new Ubuntu server so a junior sysadmin can produce a consistent, verified setup.

This script archives /etc, writes timestamped backup evidence, handles failures with a non-zero exit, and keeps an auditable Git history for a sysadmin team.

I hardened a Linux server by testing SSH key access, disabling password login, enabling a default-deny firewall, and verifying least-privilege permissions on scripts and SSH files.

I can identify a runaway Linux process, terminate it safely with SIGTERM before SIGKILL, diagnose a failed nginx service with journalctl, capture evidence before restart, and verify service recovery.

I can diagnose Linux network connectivity by capturing interface, route, and socket state, identifying a missing or wrong default route, restoring connectivity, and documenting before-and-after evidence.

I can analyze SSH authentication logs with grep, awk, sort, and uniq to rank failed-login source IPs and produce a security-focused incident summary.

I wrote a Linux health report script that records hostname, timestamp, disk, inode, memory, load, vmstat, and listening-port data, then runs from cron with logged evidence.

I can triage a Linux server with simultaneous service, disk, and permission failures, fix one issue at a time, preserve logs before restart, and write an evidence-backed post-incident report.

I deployed and verified a containerized Linux service using Docker with an explicit image tag, port mapping, logs, inspect output, restart policy, named volume, and handoff notes.

## AI use
I used AI when I got stuck on setup and writeup structure. I ran every lab command on my VM and the writeups match what I actually did. For Week 5 I can explain the server-setup.sh verification block (systemctl is-active --quiet and exit 1) without help. For Week 6 I can explain why the if must test tar directly and not a pipe into tee, and I can walk git init, add, commit, and log without help. For Week 7 I can explain why key login must be tested before password auth is disabled, why ufw allow ssh comes before ufw enable, and why a home directory mode can break an otherwise correct authorized_keys file. For Week 9 I can explain why SIGTERM comes before SIGKILL, why the journal has to be captured before a successful restart, and why Operation not permitted on kill means the process is owned by another user. For Week 10 I can explain why a raw IP ping and a hostname ping are different tests, why a lower metric wins when two default routes exist, and why ip route add does not survive a reboot. For Week 11 I can explain why sort must come before uniq -c so identical IPs are grouped, and I can verify the awk field that holds the source IP on Failed password lines without help. For Week 12 I can explain why the available column in free is more useful than free, why vmstat needs a sample count so it does not run forever, and why a report header must include hostname and timestamp. For Week 13 I can explain why a service manager failure is not proof the site is down, why truncate can be safer than rm on an open log, and why triage order is service-affecting first. For Week 14 I can explain why a process listening on 127.0.0.1 inside a container produces connection refused on the published host port, and what the Mounts and PortBindings fields in docker inspect prove.


## Week 16 — Docker with Ansible Final Project

[Deployment, diagnosis, and handoff](week16-final-project/README.md) combine the Week 14 container work with Week 15 Ansible automation. See the [final evidence report](week16-final-project/final-evidence-report.md) for actual validation status and execution environment.

For Week 16, I combined Docker and Ansible into a repeatable deployment with two-run verification, runtime inspection, and safe rollback. I used ChatGPT to help draft and review the project; the Week 16 README includes my AI tool use statement and the reports record the GitHub Actions test environment.
