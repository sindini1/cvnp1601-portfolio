#!/usr/bin/env bash
# End-to-end evidence on a Debian/Ubuntu systemd lab VM or a GitHub Ubuntu runner.
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
source scripts/capture.sh
mkdir -p reports
export ANSIBLE_NOCOLOR=1
capture reports/environment.txt bash -c 'id; hostname; date -u +%FT%TZ; cat /etc/os-release; cat /proc/sys/kernel/random/boot_id; ansible --version'
capture reports/initial_structure.txt git ls-tree -r --name-only bcd2f216bfba5cf463b32c827789881f01ee1678 -- .
capture reports/initial_commit.txt git show --stat --oneline bcd2f216bfba5cf463b32c827789881f01ee1678 -- .
capture reports/network_before.txt ss -ltn
capture reports/inventory.txt ansible-inventory -i inventory.ini --list
capture reports/ping.txt ansible web -i inventory.ini -m ping
capture reports/syntax_check.txt ansible-playbook -i inventory.ini site.yml --syntax-check
capture reports/check_mode.txt ansible-playbook -i inventory.ini site.yml --check "$@"
capture reports/final_first_run.txt ansible-playbook -i inventory.ini site.yml "$@"
capture reports/final_second_run.txt ansible-playbook -i inventory.ini site.yml "$@"
python3 - <<'PY'
import re
from pathlib import Path
text = Path('reports/final_second_run.txt').read_text()
assert re.search(r'localhost\s+:.*changed=0\s+unreachable=0\s+failed=0', text), 'Second run is not idempotent'
print('PASS: second run changed=0, unreachable=0, failed=0')
PY
bash scripts/verify-runtime.sh
capture reports/git_history.txt git log -8 --oneline
capture reports/git_diff.txt git diff --stat HEAD~1..HEAD
# CI finishes the handoff after recording the real terminal screenshots.
if [[ ${DEFER_HANDOFF:-0} != 1 ]]; then
    python3 scripts/render-report.py
    bash collect-evidence.sh
fi
