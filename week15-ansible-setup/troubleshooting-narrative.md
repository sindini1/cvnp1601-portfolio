# Troubleshooting Narrative

## 1. What went wrong or could have gone wrong?

The failure I analyzed was the assignment's supplied `Missing sudo password`
transcript. Ping and fact gathering succeeded, but the later package task lacked
sudo authentication. I kept that supplied scenario separate from my successful
cloud deployment evidence. I also found that a simple apt/service sudoers command
list would not authorize Ansible's temporary Python modules.

## 2. What evidence did I check first?

I read the exact failing task, error, and recap before accepting the teammate's
YAML theory. `unreachable=0` showed the host was reachable, while `failed=1`
identified a task failure. I compared this with the scoped inventory, successful
syntax check, and actual command reports instead of assuming ping tested sudo.

## 3. What did I try?

I checked the become settings and documented `--ask-become-pass` for an authorized
interactive run. For unattended execution, I replaced the ineffective direct
command allowlist with a protected approved-project wrapper. I also made check
mode explain its fresh-host limits and gave apt a cache-validity window before
collecting the real first and second runs.

## 4. What fixed it, or what would I try next?

Providing the existing administrator's become password addresses the supplied
authentication error without expanding that account's rights. The unattended
alternative runs only a reviewed root-owned playbook with fixed local inventory
and no caller arguments or inherited environment. If a run still failed, I would
preserve its exact error and inspect target-side sudo policy before editing tasks.

## 5. How did I verify the result?

I compared both saved recaps and required the second to report `changed=0`,
`unreachable=0`, and `failed=0`. Systemctl, HTTP 200, returned page content, and
matching source/deployed hashes independently verify nginx. The approved-runner
report and target-side policy, permission, and five denial tests verify that
unattended access works while unrelated commands remain blocked.

## 6. What was the security or reliability impact?

A scoped inventory reduces accidental target selection, but it does not restrict
an account that can edit root-executed code. Protecting the approved project and
its dependencies closes that gap. Root-owned readable web content also prevents
the web process from rewriting its page. Preserved command output and repeated
runs make the handoff explainable and verifiable.
