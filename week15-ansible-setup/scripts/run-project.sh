#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
source scripts/capture.sh
mkdir -p reports
export ANSIBLE_NOCOLOR=1
export ANSIBLE_CONFIG="$PWD/ansible.cfg"
capture reports/environment.txt bash -c 'id; hostname; date -u +%FT%TZ; cat /etc/os-release; systemd-detect-virt --vm; ansible --version'
capture reports/project-tree.txt tree -L 2 --noreport -I 'screenshots|__pycache__' .
capture reports/network_before.txt ss -ltn
if [[ -n $(ss -H -ltn 'sport = :80') ]]; then
    printf 'Port 80 is occupied. Use a fresh lab VM; do not replace another service.\n' >&2
    exit 1
fi
capture reports/inventory.txt ansible-inventory -i inventory.ini --list
capture reports/ping.txt ansible web -i inventory.ini -m ping
capture reports/syntax_check.txt ansible-playbook -i inventory.ini site.yml --syntax-check
capture reports/check_mode.txt ansible-playbook -i inventory.ini site.yml --check "$@"
capture reports/first_run.txt ansible-playbook -i inventory.ini site.yml "$@"
capture reports/second_run.txt ansible-playbook -i inventory.ini site.yml "$@"
python3 - <<'PY'
import re
from pathlib import Path
rows = []
for name in ('first_run', 'second_run'):
    text = Path(f'reports/{name}.txt').read_text()
    match = re.search(r'localhost\s+:\s+ok=(\d+)\s+changed=(\d+)\s+unreachable=(\d+)\s+failed=(\d+)', text)
    assert match, f'Missing recap in {name}'
    ok, changed, unreachable, failed = map(int, match.groups())
    assert unreachable == 0 and failed == 0, name
    assert (changed > 0 if name == 'first_run' else changed == 0), name
    rows.append(f'localhost: ok={ok} changed={changed} unreachable={unreachable} failed={failed}')
Path('reports/recap-comparison.txt').write_text(
    f'{"FIRST RUN":<58}SECOND RUN\n{rows[0]:<58}{rows[1]}\n')
print('PASS: first run made changes; second run changed=0; both failed=0.')
PY
bash scripts/verify-runtime.sh
capture reports/git_history.txt git log -8 --oneline -- .
capture reports/git_diff.txt git diff --stat HEAD~1..HEAD -- .
