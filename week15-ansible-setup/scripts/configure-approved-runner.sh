#!/usr/bin/env bash
# Administrator-only setup on a fresh lab VM; never grant sudo to editable code.
set -Eeuo pipefail
[[ $EUID == 0 && ${1:-} == --fresh-lab && $# == 1 ]] || {
    printf 'Usage: sudo bash scripts/configure-approved-runner.sh --fresh-lab\n' >&2
    exit 64
}
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
approved=/opt/cvnp1601-week15
wrapper=/usr/local/sbin/week15-approved-deploy
policy=/etc/sudoers.d/week15-approved
if id ansible-web >/dev/null 2>&1 || [[ -e $approved || -e $wrapper || -e $policy ]]; then
    printf 'Refusing to replace an existing account, approved project, wrapper, or policy.\n' >&2
    exit 1
fi
useradd --create-home --shell /bin/bash ansible-web
install -d -o root -g root -m 0755 "$approved" "$approved/files" "$approved/collections" "$approved/roles"
install -d -o root -g root -m 0700 /var/lib/cvnp1601-week15 /var/lib/cvnp1601-week15/tmp /var/lib/cvnp1601-week15/remote
install -o root -g root -m 0644 site.yml inventory.ini requirements-controller.txt "$approved/"
install -o root -g root -m 0644 files/index.html "$approved/files/index.html"
/usr/bin/python3 -m venv "$approved/venv"
"$approved/venv/bin/python" -m pip install -r "$approved/requirements-controller.txt"
cat > "$approved/ansible.cfg" <<'CFG'
[defaults]
inventory = /opt/cvnp1601-week15/inventory.ini
interpreter_python = /usr/bin/python3
host_key_checking = True
retry_files_enabled = False
local_tmp = /var/lib/cvnp1601-week15/tmp
remote_tmp = /var/lib/cvnp1601-week15/remote
collections_path = /opt/cvnp1601-week15/collections
roles_path = /opt/cvnp1601-week15/roles
CFG
cat > "$wrapper" <<'WRAPPER'
#!/bin/sh
# No caller-supplied inventory, variables, flags, environment, or project code.
set -eu
[ "$#" -eq 0 ] || exit 64
umask 077
cd /opt/cvnp1601-week15
exec /usr/bin/env -i \
    HOME=/var/lib/cvnp1601-week15 PATH=/usr/bin:/bin \
    PYTHONNOUSERSITE=1 ANSIBLE_NOCOLOR=1 \
    ANSIBLE_CONFIG=/opt/cvnp1601-week15/ansible.cfg \
    /opt/cvnp1601-week15/venv/bin/ansible-playbook \
    -i /opt/cvnp1601-week15/inventory.ini /opt/cvnp1601-week15/site.yml
WRAPPER
chown -R root:root "$approved"
chmod -R go-w "$approved"
chown root:root "$wrapper"
chmod 0755 "$wrapper"
policy_stage=$(mktemp)
trap 'rm -f "$policy_stage"' EXIT
printf 'ansible-web ALL=(root) NOPASSWD: NOSETENV: /usr/local/sbin/week15-approved-deploy ""\n' > "$policy_stage"
visudo -cf "$policy_stage"
install -o root -g root -m 0440 "$policy_stage" "$policy"
visudo -cf /etc/sudoers
printf 'Installed a root-owned fixed deployment entry point for ansible-web.\n'
