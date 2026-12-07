# Troubleshooting Narrative

## 1. What went wrong or could have gone wrong?

The main reliability risk was a deployment that worked once but did not return
after a reboot. In the supplied break/fix transcript, Docker was disabled at boot
even though the container's restart policy was correct. Other possible failures
included a wrong port binding, unreadable content, or tasks that kept reporting
changes on every run. My live deployment test completed successfully, so I treated
the reboot failure as the separate diagnostic scenario from the assignment.

## 2. What evidence was checked first?

I checked the inventory scope, Ansible ping, syntax-check output, and check-mode
explanation before the normal deployment runs. I then compared the two recaps and
included Docker state, logs, inspect output, permissions, and curl evidence. For
the supplied reboot transcript, the strongest clues were `inactive`, `disabled`,
and the container's clean exit code of zero.

## 3. What was tried?

I combined the Week 14 container requirements with the Week 15 Ansible approach.
I used state-aware modules to prepare the host, enable Docker, place the files,
create persistent storage, and start the container. I validated the project
through an Ubuntu GitHub Actions run and captured the command output in reports.

## 4. What fixed it, or what would be tried next?

The playbook explicitly starts Docker and enables it for future boots, which
addresses the missing boot configuration in the diagnostic scenario. The exact
repair is `sudo systemctl enable --now docker`. If the existing container remains
stopped afterward, I would preserve its logs and inspect output before running
`sudo docker start final-web`. I would investigate any new error before recreating
the container or changing its data volume.

## 5. How was the result verified?

I used the recorded first and second recaps to verify that deployment succeeded
and the second run reported `changed=0`. Independent checks returned HTTP 200,
confirmed the page marker and container health, and verified the named volume,
loopback binding, security settings, file permissions, and Docker boot enablement.
The CI tests also passed rollback, restoration, and daemon restart recovery. I
documented full host reboot verification separately because that test was not
performed by the hosted workflow.

## 6. What was the security or reliability impact?

I limited service exposure with a loopback host binding and reduced write access
with read-only mounts and a non-root web process. I preserved logs before
container removal so troubleshooting evidence would survive rollback. Enabling
Docker addresses the boot reliability gap, while retaining the named volume
keeps persistent content independent of the container lifecycle.
