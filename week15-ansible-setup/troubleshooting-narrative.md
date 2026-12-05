# Troubleshooting Narrative

What went wrong or could have gone wrong was a privilege-escalation failure on the first task that needed root. The playbook itself was syntactically valid and the inventory and SSH connection were fine, so the failure only appeared when the apt module tried to become root.

The first evidence I checked was the exact task name that failed and the error string "Missing sudo password". Gathering Facts had already succeeded, which ruled out inventory scope and basic connectivity. I also confirmed that --syntax-check passed, so a YAML mistake was not the cause.

What I tried was re-reading the play for become settings and checking whether a become password had been supplied. The fix that works is configuring a limited sudoers rule for the ansible user on the target so passwordless elevation is available only for the commands this playbook needs.

I verified the result by running the playbook again and confirming failed=0 in the recap, then checking sudo -l on the target host to prove the granted rights matched the limited set and were not a blanket NOPASSWD: ALL.

The security and reliability impact is that an automation account with overly broad sudo can change systems far beyond the intended playbook scope. Keeping the sudoers rule narrow and proving the grant from the target side keeps the automation usable while limiting blast radius.
