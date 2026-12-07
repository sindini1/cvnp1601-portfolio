# Week 15 — Repeatable Server Setup with Ansible

## What I Can Do Now

I converted manual Linux setup into an idempotent Ansible playbook with a scoped
[web] inventory, apt/file/copy/service modules, syntax-check output, first-run
evidence, and second-run changed=0 proof.

## AI Tool Use Statement

AI (Grok and ChatGPT) helped draft and review the playbook, diagnosis, technical
note, troubleshooting narrative, evidence scripts, and cloud VM screenshots.
I checked the module choices and recap interpretation against the assignment,
Ansible documentation, and the saved command output. I can explain why ping and
Gathering Facts can succeed while a later become task fails, why `state: present`
avoids unintended upgrades, and why the second-run `changed=0` matters.
The screenshots and reports identify which commands were run and where.

## Prerequisites

The tested target is a fresh Ubuntu 24.04 VM with systemd and Python 3.12.
Ansible needs an authorized administrator account for the package, file, and
service tasks. The default inventory uses the same machine as controller and
target. Use a dedicated lab host with port 80 available and review existing web
content before applying the playbook. The workflow does not change SSH or firewall
configuration. Nginx's default site listens on port 80; network state is recorded
before and after deployment.

To prepare an Ansible controller on your Linux lab machine:

```bash
python3 -m venv "$HOME/.venvs/week15-ansible"
source "$HOME/.venvs/week15-ansible/bin/activate"
python -m pip install -r requirements-controller.txt
```

The cloud workflow installs its own tools. Viewing the evidence from a Windows
work computer requires only a browser.

## Inventory target

`inventory.ini` contains only `[web]` with `localhost ansible_connection=local`
and an explicit `/usr/bin/python3` interpreter. `hosts: web` limits the playbook
to that group. This run proves local Ansible connectivity and module execution;
it does not claim an SSH connection to a separate server. For a remote lab host,
replace the localhost line with its real SSH address and authorized account,
then inspect the parsed inventory and ping again before applying anything.

## Exact run commands

From `week15-ansible-setup/` on the intended Linux target/controller:

```bash
set -o pipefail
mkdir -p reports
ansible-inventory -i inventory.ini --list | tee reports/inventory.txt
ansible web -i inventory.ini -m ping | tee reports/ping.txt
ansible-playbook -i inventory.ini site.yml --syntax-check | tee reports/syntax_check.txt
ansible-playbook -i inventory.ini site.yml --check | tee reports/check_mode.txt
ansible-playbook -i inventory.ini site.yml | tee reports/first_run.txt
ansible-playbook -i inventory.ini site.yml | tee reports/second_run.txt
bash scripts/verify-runtime.sh
```

If the administrator's sudo account needs a password, append
`--ask-become-pass` to each playbook command. Do not put a password in inventory,
source control, command arguments, or logs. For timestamped captures of the whole
sequence on a fresh lab VM, use `bash scripts/run-project.sh` (or append
`--ask-become-pass`). Run the GitHub workflow for the complete screenshot packet,
then `bash collect-evidence.sh` checks the committed evidence.

## Check mode and expected recap

Check mode predicts package and directory work. It explicitly defers content
copy and service startup because a predicted package installation does not create
the missing directory or service on a fresh host. A debug message explains this
boundary in `reports/check_mode.txt`. A successful dry run is not runtime proof.

The first real run must have changes and `unreachable=0 failed=0`. The second
must have **`changed=0 unreachable=0 failed=0`**. Actual recaps are saved in
`reports/first_run.txt`, `reports/second_run.txt`, and a side-by-side comparison
in `reports/recap-comparison.txt`. Counts depend on existing host state; no example
recap is presented as measured output. `cache_valid_time: 3600` avoids refreshing
the apt cache unnecessarily on the immediate repeat run.

## Independent verification

```bash
systemctl is-active nginx
systemctl is-enabled nginx
curl --fail -I http://127.0.0.1/
curl --fail http://127.0.0.1/
stat -c '%U:%G %a %n' /var/www/html /var/www/html/index.html
sha256sum files/index.html /var/www/html/index.html
```

Expect `active`, `enabled`, HTTP 200, and the **Ansible-managed web server** page.
The two file hashes must match. The directory is `root:root 0755` and the page is
`root:root 0644`: nginx can read the page without being allowed to rewrite it.
`bash scripts/verify-runtime.sh` records these checks, the installed package,
network state, and nginx journal output independently of Ansible's recap.

## Files changed

| Resource | Desired state |
| --- | --- |
| Package | nginx present; no automatic version upgrade requested |
| `/var/www/html` | Directory, root:root, mode 0755 |
| `/var/www/html/index.html` | Copied from `files/index.html`, root:root, mode 0644 |
| nginx service | Started now and enabled for subsequent boots |

## Rollback and cleanup

Preserve evidence before stopping or removing anything:

```bash
rollback_dir="reports/rollback-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$rollback_dir"
sudo journalctl -u nginx --no-pager > "$rollback_dir/nginx-journal.txt"
sudo cp /var/www/html/index.html "$rollback_dir/index.html"
sudo systemctl disable --now nginx
```

Restore the managed service with `ansible-playbook -i inventory.ini site.yml`,
then rerun `bash scripts/verify-runtime.sh`. On a disposable lab host only, an
administrator may also run `sudo apt-get remove nginx` and remove the managed
`/var/www/html/index.html` after preserving it and checking that no other service
needs it. Do not delete the web-root directory or unrelated content.

The separate approved-runner demonstration can be revoked by deleting only
`/etc/sudoers.d/week15-approved` as an administrator. Confirm the dedicated
`ansible-web` account can no longer run the wrapper. Removing that policy does
not remove nginx or its page.

## Why second-run evidence matters

The first successful apply proves the desired changes can be made once.
The second `changed=0` recap proves the modules found the desired state already
satisfied on that immediate rerun. Both runs must also have `failed=0` and
`unreachable=0`; a failed second run cannot establish idempotency. Independent
service and HTTP checks confirm the actual result rather than trusting the recap.

## Troubleshooting

| Symptom | First diagnostic command | Next action |
| --- | --- | --- |
| Unreachable host | `ansible web -i inventory.ini -m ping` | Inspect inventory, SSH address, key, and Python. |
| Missing sudo password | `sudo -l` on the target | Use `--ask-become-pass` for authorized interactive runs. |
| YAML syntax error | `ansible-playbook -i inventory.ini site.yml --syntax-check` | Fix indentation or task syntax before applying. |
| Missing copy source | `ls -l files/index.html` | Restore the file relative to the playbook directory. |
| Service failed to start | `systemctl status nginx` | Save `sudo journalctl -u nginx -n 30`; check `sudo nginx -t`. |
| Second run still changes | Compare both run reports | Identify the changing task and investigate drift. |

## Project layout

The project contains the inventory, playbook, `ansible.cfg`, web page under
`files/`, one README, the three required writing artifacts, and
`collect-evidence.sh`. `scripts/` holds the reproducible capture and verification
commands, `reports/` holds actual command output, and `screenshots/` holds native
terminal images plus a command/hash manifest. `reports/project-tree.txt` records
the project tree. There are no extra READMEs in the subfolders.

## Break/fix and unattended access

[week15-diagnosis.md](week15-diagnosis.md) answers all four required sections.
Allowing only `apt-get` and `systemctl` in sudoers does not authorize Ansible's
temporary Python modules. Allowing arbitrary Python or an editable playbook as
root would also grant much broader access than this assignment needs.

For the unattended demonstration, the administrator installs a reviewed copy of
this exact playbook, localhost inventory, page, config, and controller into
root-owned `/var/lib/cvnp1601-week15/approved/`. A no-argument wrapper clears the environment
and runs only that fixed copy. A dedicated `ansible-web` account may invoke only
that wrapper, without extra variables, alternate inventory, or a root shell.

On a fresh authorized lab VM, after reviewing the source:

```bash
sudo bash scripts/configure-approved-runner.sh --fresh-lab
bash scripts/verify-privileges.sh
```

The installer refuses to replace existing accounts or approved-runner paths.
The workflow tests a successful approved deployment and five denied alternatives,
plus target-side policy and write permissions. See `reports/approved_run.txt`
and `reports/privilege_scope.txt`. The CI administrator's existing privileges
are separate from this dedicated account's restricted grant.

## GitHub workflow and submission

[Week 15 workflow](../.github/workflows/week15-verify.yml) runs the project on a
fresh GitHub-hosted Ubuntu VM. Its real hostname is `cvnp1601-lab`, and its
ordinary screenshot account is `sindini`. The green prompt expands the actual
username and hostname. Screenshots come directly from a real terminal display;
no text is drawn onto them. This is cloud VM evidence, not a claim that the
original personal VM or Windows Terminal application was used.

The CI administrator runs the privileged deployment. The ordinary `sindini`
account receives no sudo rights and independently runs inventory, ping, syntax,
service, and HTTP checks while viewing the other saved reports. The separate
`ansible-web` account demonstrates the approved unattended entry point.
All capture tools run in the cloud; nothing is installed on the work computer.

Source changes rerun the workflow and refresh its matching evidence. Reports and
screenshots are committed automatically after verification succeeds. The VM is
temporary; the committed evidence remains available. A full host reboot is not
performed. The actual enabled service state is recorded independently.

Run `bash collect-evidence.sh` and confirm **Missing required files: 0** and all
verification results **PASS**. The repository is public. Submit
`https://github.com/sindini1/cvnp1601-portfolio` in Brightspace as a URL entry;
GitHub upload does not submit the Brightspace assignment.

## Evidence images

The commands, timestamps, source hashes, and image hashes are recorded in
`screenshots/manifest.json`. Every screenshot retains the real green shell prompt.

| Task | Screenshot | Original source |
| --- | --- | --- |
| VM | [Actual VM and account identity](screenshots/vm-identity.png) | [reports/vm_identity.txt](reports/vm_identity.txt) |
| 1 | [Project tree](screenshots/task01-structure.png) | [reports/project-tree.txt](reports/project-tree.txt) |
| 1 | [Scoped inventory file](screenshots/task01-inventory-file.png) | [inventory.ini](inventory.ini) |
| 1 | [Parsed inventory](screenshots/task01-inventory.png) | [reports/inventory.txt](reports/inventory.txt) |
| 1 | [Live Ansible ping](screenshots/task01-ping.png) | [reports/ping.txt](reports/ping.txt) |
| 2 | [Host scope and package/file modules](screenshots/task02-playbook.png) | [site.yml](site.yml) |
| 2 | [Copy/service modules and check-mode explanation](screenshots/task02-modules.png) | [site.yml](site.yml) |
| 2 | [Live syntax check](screenshots/task02-syntax.png) | [reports/syntax_check.txt](reports/syntax_check.txt) |
| 3 | [Saved check-mode prediction](screenshots/task03-check-mode.png) | [reports/check_mode.txt](reports/check_mode.txt) |
| 3 | [First real deployment](screenshots/task03-first-run.png) | [reports/first_run.txt](reports/first_run.txt) |
| 3 | [Live active and enabled service](screenshots/task03-service.png) | [reports/service.txt](reports/service.txt) |
| 3 | [Live HTTP 200 verification](screenshots/task03-http.png) | [reports/curl.txt](reports/curl.txt) |
| 3 | [Live copied web content](screenshots/task03-content.png) | [reports/page.txt](reports/page.txt) |
| 3 | [Saved ownership, modes, and matching hashes](screenshots/task03-permissions.png) | [reports/permissions.txt](reports/permissions.txt) |
| 4 | [Second real run with changed=0](screenshots/task04-second-run.png) | [reports/second_run.txt](reports/second_run.txt) |
| 4 | [First and second recaps side by side](screenshots/task04-recaps.png) | [reports/recap-comparison.txt](reports/recap-comparison.txt) |
| 5 | [Portfolio card and AI tool use statement](screenshots/task05-readme.png) | [README.md](README.md) |
| 5 | [Troubleshooting table](screenshots/task05-troubleshooting.png) | [README.md](README.md) |
| 5 | [Evidence-preserving rollback](screenshots/task05-rollback.png) | [README.md](README.md) |
| 5 | [Meaningful Git commits](screenshots/task05-git-history.png) | [reports/git_history.txt](reports/git_history.txt) |
| 6 | [Missing sudo password diagnosis](screenshots/task06-diagnosis.png) | [week15-diagnosis.md](week15-diagnosis.md) |
| 6 | [Successful approved unattended deployment](screenshots/task06-approved-run.png) | [reports/approved_run.txt](reports/approved_run.txt) |
| 6 | [Target-side privilege boundary and denied commands](screenshots/task06-privilege-scope.png) | [reports/privilege_scope.txt](reports/privilege_scope.txt) |

## References

- [Ansible privilege escalation and command restrictions](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_privilege_escalation.html#privilege-escalation-must-be-general)
- [Ansible apt module](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/apt_module.html)
- [sudoers command arguments](https://www.sudo.ws/docs/man/1.9.14/sudoers.man.pdf)
