# Week 15 Break/Fix Diagnosis

## State

The teammate's `ansible web -i inventory.ini -m ping` returned `SUCCESS`,
`changed: false`, and `pong` from `web01`. That proves the selected host was
reachable and could execute the Python ping module; it does not test sudo.
`Gathering Facts` also succeeded. The later `Install nginx` task failed with
`Missing sudo password`. The recap means one task succeeded (`ok=1`), nothing
changed (`changed=0`), the host was reachable (`unreachable=0`), and one task
failed (`failed=1`). This is a task/privilege failure, not a connection failure.

## Root cause

The task needs elevated privileges, but sudo requires a password that was not
supplied. A successful unprivileged operation does not prove a later become
operation has usable credentials. The error names missing sudo authentication,
not invalid YAML. This teammate's transcript is a separate diagnostic scenario;
it is not a failed run of my saved cloud deployment. In a play with unconditional
play-level become, uncached fact gathering would normally need the same privilege
path too, so I would inspect the actual become settings rather than infer them
only from the successful fact line.

## Remediation

For an authorized account that already has the necessary sudo rights, the first
interactive repair is:

```bash
ansible-playbook -i inventory.ini site.yml --ask-become-pass
```

The password is entered at the prompt, not embedded in inventory or committed.
On the target, `sudo -l` confirms what the account is authorized to do.

For an unattended run with a narrow grant, I use a fixed, administrator-owned
entry point instead of giving a user arbitrary Ansible/Python elevation. Ansible
runs temporary Python modules: a sudoers list containing only `apt-get` and
`systemctl` will not match those module invocations. Granting arbitrary Python,
a root shell, or `NOPASSWD: ALL` would be broader than the requested deployment.

On a fresh lab target, an administrator reviews and runs:

```bash
sudo bash scripts/configure-approved-runner.sh --fresh-lab
```

That installs an approved playbook, fixed localhost inventory, copied page,
config, and controller under root-owned `/var/lib/cvnp1601-week15/approved/`. It creates a
separate, password-locked `ansible-web` account with no administrator-group
membership and validates this root-owned mode-0440 sudoers drop-in:

```sudoers
ansible-web ALL=(root) NOPASSWD: NOSETENV: /usr/sbin/week15-approved-deploy ""
```

The final `""` permits no command arguments. The wrapper also rejects arguments,
clears the environment, changes to the protected project directory, and selects
fixed inventory/config/playbook paths. The caller cannot supply extra variables,
choose another host, edit the approved code, or replace the Python environment.
An administrator must review and reinstall an approved revision before it changes.
The installer refuses to overwrite an existing account or protected installation.

## Verification

I verify the fix through automation results and independent target-host checks.
`bash scripts/verify-privileges.sh` first invokes the approved wrapper as
`ansible-web` without a password and saves its real recap in
`reports/approved_run.txt`. It must report `changed=0 unreachable=0 failed=0`
on the already configured host. The ordinary two deployment runs remain saved
separately, with the second run also proving idempotency.

From the target host, I inspect `sudo -l -U ansible-web`, validate the drop-in with
`sudo visudo -cf /etc/sudoers.d/week15-approved`, check root ownership/modes,
and test that the account cannot write the approved sources, controller, wrapper,
or parent directories. I also attempt five harmless alternatives as that account:
`sudo -n /usr/bin/true`, a shell running `true`, an apt simulation, the wrapper
with extra arguments, and `/usr/bin/env`. Every alternative must be denied.
A failed `sudo -n true` is expected under this policy; claiming it should succeed
would contradict the narrow grant.

`reports/privilege_scope.txt` retains those target-side checks. Independently,
`systemctl is-active nginx`, `systemctl is-enabled nginx`, HTTP 200, the returned
page marker, and matching file hashes prove the service actually works. A clean
recap alone would prove neither service availability nor a restricted sudo grant.

Reference: [Ansible's documented privilege-escalation limitation](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_privilege_escalation.html#privilege-escalation-must-be-general).
