#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
source scripts/capture.sh
mkdir -p reports
capture reports/service.txt bash -c 'set -e; systemctl is-active nginx; systemctl is-enabled nginx'
capture reports/package.txt dpkg-query -W '-f=${Package} ${Version} ${Status}\n' nginx
capture reports/curl.txt curl --fail --silent --show-error --head http://127.0.0.1/
capture reports/page.txt curl --fail --silent --show-error http://127.0.0.1/
capture reports/network_after.txt ss -ltn
capture reports/permissions.txt bash -c '
    set -euo pipefail
    stat -c "%U:%G %a %n" /var/www/html /var/www/html/index.html
    sha256sum files/index.html /var/www/html/index.html
    cmp files/index.html /var/www/html/index.html
    sudo -u www-data test -r /var/www/html/index.html
    if sudo -u www-data test -w /var/www/html/index.html; then exit 1; fi
    printf "PASS: nginx can read the managed page and cannot rewrite it.\n"
'
capture reports/nginx_journal.txt sudo journalctl -u nginx --no-pager -n 20
capture reports/runtime_assertions.txt python3 scripts/verify-evidence.py --runtime-only
