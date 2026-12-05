# Week 15 Break/Fix Diagnosis

## State

The ping module returned SUCCESS and "pong" against web01. Gathering Facts also returned ok. The Install nginx task then failed with the exact message "Missing sudo password". The PLAY RECAP shows ok=1 changed=0 unreachable=0 failed=1. Unreachable is zero, so SSH and inventory scope are working. Only one task failed, and it is the first task that requires privilege escalation.

## Root cause

The Install nginx task uses become (or the play has become: true). Ansible connected and gathered facts without elevated rights, but the apt module needs root. The ansible user on the target has no passwordless sudo configured for this account, and no become password was supplied at runtime. The teammate's theory that the apt task has a YAML syntax error is wrong. A syntax problem would have been caught by ansible-playbook --syntax-check before any host was contacted, and Gathering Facts would never have run if the playbook itself was unparseable.

## Remediation

On the target host, grant the ansible user limited passwordless sudo for the package and service actions this playbook actually needs. Create a drop-in under /etc/sudoers.d/ (do not edit the main sudoers file by hand):

```bash
sudo visudo -f /etc/sudoers.d/ansible-web
```

Add a line that matches only what the playbook requires, for example:

```
ansible ALL=(ALL) NOPASSWD: /usr/bin/apt-get, /usr/bin/apt, /bin/systemctl, /usr/sbin/service
```

Save and exit. Confirm the file is mode 0440. This keeps the privilege grant narrower than a full NOPASSWD: ALL rule. After the change, the playbook can run unattended without embedding a password.

## Verification

Confirm the fix from two independent angles:

1. From the control node: re-run the same playbook. The Install nginx task must complete without the "Missing sudo password" error and the recap must show failed=0.
2. From the target host itself: run `sudo -l -U ansible` (or the actual ansible username) and confirm the listed commands match the limited set you granted. Also run `sudo -n true` as that user; a zero exit status proves passwordless sudo is active for at least the basic test. A successful playbook recap alone is not enough — the target-side sudoers listing proves the access granted is no broader than intended.
