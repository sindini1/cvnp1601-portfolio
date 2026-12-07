#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
source scripts/capture.sh
capture reports/approved_run.txt sudo -u ansible-web -H bash -c 'cd "$HOME"; exec sudo -n /usr/local/sbin/week15-approved-deploy'
capture reports/privilege_scope.txt bash -c '
    set -euo pipefail
    id ansible-web
    sudo -l -U ansible-web
    sudo visudo -cf /etc/sudoers.d/week15-approved
    sudo stat -c "%U:%G %a %n" /opt/cvnp1601-week15 /opt/cvnp1601-week15/site.yml /opt/cvnp1601-week15/inventory.ini /opt/cvnp1601-week15/venv /usr/local/sbin/week15-approved-deploy /etc/sudoers.d/week15-approved
    for path in /opt /usr/local /usr/local/sbin /etc/sudoers.d /opt/cvnp1601-week15 /opt/cvnp1601-week15/site.yml /opt/cvnp1601-week15/inventory.ini /opt/cvnp1601-week15/files/index.html /opt/cvnp1601-week15/venv /usr/local/sbin/week15-approved-deploy; do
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
    deny /usr/local/sbin/week15-approved-deploy --extra-vars anything=true
    deny /usr/bin/env
    printf "PASS: approved deployment succeeds; unrelated commands and extra arguments are denied.\n"
'
