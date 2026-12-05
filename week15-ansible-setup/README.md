# Week 15 — Repeatable Server Setup with Ansible

## What I Can Do Now

I converted manual Linux setup into an idempotent Ansible playbook with a scoped [web] inventory, apt/file/copy/service modules, syntax-check output, first-run evidence, and second-run changed=0 proof.

## AI Tool Use Statement

AI (Grok) helped draft the playbook structure, diagnosis sections, tech-lead note, troubleshooting narrative, and collect-evidence script. All module choices (apt state present, service enabled true), the second-run changed=0 interpretation, and the root-cause analysis of the "Missing sudo password" error were verified against the assignment transcript and Ansible behavior. I can explain without AI help why Gathering Facts can succeed while a later become task fails, and why state: present is required for idempotency instead of state: latest.

## Prerequisites

- Ansible control node with ansible-core installed
- Target host (or localhost) reachable over SSH or local connection
- Target has Python available (required by Ansible modules)
- Privilege escalation configured for the ansible user (passwordless sudo or become password)

## Inventory Target

The inventory defines a single group named [web]. In this packet the group contains localhost with ansible_connection=local. If you are targeting a remote lab host, replace the localhost line with the real host entry and keep the group name [web] so the playbook scope stays the same.

## Exact Run Commands

```bash
cd ~/ansible-web   # or the path that contains inventory.ini and site.yml
ansible-inventory -i inventory.ini --list
ansible web -i inventory.ini -m ping
ansible-playbook -i inventory.ini site.yml --syntax-check
ansible-playbook -i inventory.ini site.yml --check
ansible-playbook -i inventory.ini site.yml | tee reports/first_run.txt
ansible-playbook -i inventory.ini site.yml | tee reports/second_run.txt
```

## Expected Recap

First run (example):
```
localhost                  : ok=5    changed=3    unreachable=0    failed=0
```

Second run (idempotency proof):
```
localhost                  : ok=5    changed=0    unreachable=0    failed=0
```

## Independent Verification

```bash
systemctl is-active nginx
curl -I http://localhost
curl http://localhost | head
```

## Files Changed by the Playbook

- Package: nginx installed (if not already present)
- Directory: /var/www/html (owner/group www-data, mode 0755)
- File: /var/www/html/index.html (copied from files/index.html)
- Service: nginx started and enabled

## Rollback / Cleanup Notes

```bash
sudo systemctl stop nginx
sudo systemctl disable nginx
sudo apt remove --purge nginx   # only if you want the package gone
sudo rm -f /var/www/html/index.html
```

Do not remove /var/www/html itself unless you are sure nothing else depends on it. The inventory and playbook can be left in place for future reruns.

## Why Second-Run Evidence Matters

A first run that finishes with failed=0 only proves the playbook could make the desired changes once. A second run that reports changed=0 proves every module inspected the live state, found it already correct, and performed no unnecessary writes. That is the definition of idempotency and the evidence an operator needs before trusting the playbook in a scheduled or multi-host context.

## Troubleshooting Table

| Symptom | First diagnostic command |
|---------|--------------------------|
| Unreachable host | ansible web -i inventory.ini -m ping |
| Privilege-escalation failure ("Missing sudo password") | sudo -l -U <ansible_user> on the target |
| YAML syntax error | ansible-playbook -i inventory.ini site.yml --syntax-check |
| Missing copy source | ls -l files/index.html (path relative to the playbook) |
| Service failed to start | systemctl status nginx ; journalctl -u nginx -n 30 |

## Project Layout

```
week15-ansible-setup/
├── inventory.ini
├── site.yml
├── files/
│   └── index.html
├── reports/
│   ├── first_run.txt
│   └── second_run.txt
├── week15-diagnosis.md
├── tech-lead-note.md
├── troubleshooting-narrative.md
├── README.md
├── collect-evidence.sh
└── evidence-report.txt
```
