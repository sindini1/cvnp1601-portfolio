# Troubleshooting Narrative

## 1. What went wrong or could have gone wrong?

My first fresh-VM run passed the nginx deployment and second-run idempotency
checks, but the additional privilege-boundary test stopped with `FAIL: writable
/opt`. The permissions test showed that the account could write that parent path.
A root-owned approved project inside a writable parent could still be replaced,
so successful deployment alone was not enough. The assignment's separate
`Missing sudo password` transcript remains analyzed in week15-diagnosis.md.

## 2. What evidence did I check first?

I compared both actual play recaps, the HTTP 200 response, and the failing
permissions report before changing anything. The failing workflow step identified
a writable parent directory, not a YAML error or failed nginx task. The failed
workflow preserves the original reports as an artifact, so the reason for the
change is reviewable.

## 3. What did I try?

I moved the approved source and controller into a root-owned private directory
under `/var/lib/cvnp1601-week15/approved/` and placed the fixed wrapper under
`/usr/sbin/`. I retained the no-argument sudoers rule, cleared environment, and
fixed localhost inventory. I checked the entire relevant parent path rather
than dropping the test or granting the account broader access.

## 4. What fixed it, or what would I try next?

The correction uses protected parent directories as well as protected files.
The account can request the reviewed deployment but cannot replace its code,
controller, or entry point. For the supplied missing-password scenario, an
existing authorized administrator can use `--ask-become-pass` interactively;
the separate approved entry point provides the unattended alternative.

## 5. How did I verify the result?

I reran the workflow on a fresh VM and required successful first and second
recaps, with `changed=0 unreachable=0 failed=0` on the second. Systemctl, HTTP,
returned page content, matching hashes, and file modes independently check nginx.
The target-side sudo listing, write tests, successful approved run, and five
rejected alternatives check the privilege boundary. The screenshot manifest
then verifies the actual source files and captured image hashes.

## 6. What was the security or reliability impact?

A root-owned file is insufficient protection if its caller can replace a parent
directory. Checking that boundary prevented the unsafe layout from being accepted
as complete. The final layout limits the dedicated account to the fixed reviewed
deployment, while root-owned web content prevents nginx from rewriting its page.
Saved reports and repeat runs make those claims independently reviewable.

Original failed validation: [Week 15 run 1](https://github.com/sindini1/cvnp1601-portfolio/actions/runs/47892337285).
