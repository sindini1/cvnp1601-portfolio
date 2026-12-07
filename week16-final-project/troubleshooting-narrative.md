# Troubleshooting Narrative

## 1. What went wrong or could have gone wrong?

The actual environment constraint was that no student lab VM was available and
the editing workspace did not run systemd or provide an administrative Docker
daemon. That environment could not honestly supply a successful live deployment
or full reboot evidence. A separate reliability problem in the supplied break/fix
transcript was Docker being disabled at boot even though the container restart
policy was correct.

## 2. What evidence was checked first?

The initial checks looked for Ansible, Docker, sudo, and the process running as
PID 1, then read the existing Week 14 and Week 15 projects. Inventory, ping, and
syntax output are captured separately from live runtime evidence. For the
assignment transcript, the strongest clues are `is-active` returning `inactive`,
`is-enabled` returning `disabled`, and a clean container exit code of zero.

## 3. What was tried?

The project was prepared for a real Debian/Ubuntu systemd host, and a GitHub
workflow was added to run it on an ephemeral Ubuntu runner when access permits.
The automation enables Docker, uses explicit container settings, captures two
Ansible runs, and checks the result through Docker inspection and host-side curl.
It does not replace missing deployment output with sample logs.

## 4. What fixed it, or what would be tried next?

The repository provides a runnable test route through GitHub Actions rather than
assuming the editing workspace is a VM. The final report records whether that
route has actually completed. If it has not, the next step is to grant repository
access, run the workflow, and inspect any failed task. The break/fix remediation
is `sudo systemctl enable --now docker`, followed by `docker start final-web` only
if the existing container stays stopped after evidence has been saved.

## 5. How was the result verified?

The final evidence report and individual command logs are the source of truth.
The run script requires a successful second recap with `changed=0`, then checks
HTTP 200, the page marker, container health, loopback publishing, the volume,
security options, file permissions, and Docker service enablement. A full host
reboot is not reported as tested by the hosted workflow; the diagnosis gives the
two-reboot procedure needed to verify that claim independently.

## 6. What was the security or reliability impact?

Separating real captures from pending checks avoids handing off unsupported
claims. Binding only to loopback limits exposure, read-only mounts and a non-root
web process reduce write access, and logs are saved before container removal.
Enabling Docker addresses the reboot reliability gap while the named volume
keeps persistent content independent of the container lifecycle.
