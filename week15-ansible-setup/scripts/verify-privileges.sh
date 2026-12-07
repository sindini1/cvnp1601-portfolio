#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
source scripts/capture.sh
capture reports/approved_run.txt sudo -u ansible-web -H bash -c 'cd "$HOME"; exec sudo -n /usr/sbin/week15-approved-deploy'
capture reports/privilege_scope.txt bash -c '
    set -euo pipefail
    id ansible-web
    sudo -l -U ansible-web
    sudo visudo -cf /etc/sudoers.d/week15-approved
    sudo stat -c "%U:%G %a %n" /var/lib/cvnp1601-week15/approved /var/lib/cvnp1601-week15/approved/site.yml /var/lib/cvnp1601-week15/approved/inventory.ini /var/lib/cvnp1601-week15/approved/venv /usr/sbin/week15-approved-deploy /etc/sudoers.d/week15-approved
    for path in /var /var/lib /usr /usr/sbin /etc /etc/sudoers.d /var/lib/cvnp1601-week15 /var/lib/cvnp1601-week15/approved /var/lib/cvnp1601-week15/approved/site.yml /var/lib/cvnp1601-week15/approved/inventory.ini /var/lib/cvnp1601-week15/approved/files/index.html /var/lib/cvnp1601-week15/approved/venv /var/lib/cvnp1601-week15/approved/venv/bin/ansible-playbook /usr/sbin/week15-approved-deploy; do
        if sudo -u ansible-web test -w "$path"; then printf "FAIL: writable %s\n" "$path"; exit 1; fi
    done
    printf "PASS: approved source, dependency environment, wrapper, and parent paths are not writable by ansible-web.\n"
    deny() {
        local code=0
        sudo -u ansible-web -H sudo -n "$@" >/dev/null 2>&1 || code=$?
        if [[ $code == 0 ]]; then printf "FAIL: unexpected sudo access\n"; exit 1; fi
        printf "DENIED as expected (exit %s):" "$code"
        printf " %q" "$@"
        printf "\n"
    }
    deny /usr/bin/true
    deny /bin/sh -c true
    deny /usr/bin/apt-get -s install nginx
    deny /usr/sbin/week15-approved-deploy --extra-vars anything=true
    deny /usr/bin/env
    printf "PASS: approved deployment succeeds; unrelated commands and extra arguments are denied.\n"
'
