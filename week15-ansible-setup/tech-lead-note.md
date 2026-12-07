# Technical Lead Note

I converted the nginx setup into a playbook scoped to the `[web]` inventory group.
The recorded cloud run targets localhost explicitly, so it does not silently
include other hosts or claim a separate SSH connection. The apt module requests
nginx with `state: present`; file and copy modules create readable, root-owned
web content; and the service module starts nginx and enables it for boot.

I saved the inventory, ping, syntax check, and check-mode output before applying.
Check mode explains why content and service operations wait for a real apply on
a fresh host. The first real run makes the required changes, while the second
must show `changed=0` with no failures. Independent systemctl, curl, file-hash,
and permission checks verify the deployed result rather than trusting the recap.

The README preserves journal and page evidence before stopping nginx and gives
the exact playbook command to restore it. My diagnosis also separates ordinary
sudo authentication from unattended access: a dedicated account can run only a
root-owned approved deployment, and target-side tests reject unrelated commands.
