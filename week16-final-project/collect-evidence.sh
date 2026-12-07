#!/usr/bin/env bash
# FOUND describes file presence. The final status also requires successful real captures.
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
required=(
    screenshots/manifest.json screenshots/vm-identity.png scripts/capture-vm-terminal.py
    inventory.ini site.yml vars.yml ansible.cfg requirements.yml requirements.txt
    files/index.html files/default.conf README.md final-evidence-report.md
    week16-diagnosis.md tech-lead-note.md troubleshooting-narrative.md
    collect-evidence.sh scripts/capture.sh scripts/run-project.sh
    scripts/verify-runtime.sh scripts/assert-runtime.py scripts/render-report.py scripts/rollback.sh
    reports/initial_structure.txt reports/initial_commit.txt reports/environment.txt reports/vm_identity.txt
    reports/inventory.txt reports/ping.txt reports/syntax_check.txt reports/check_mode.txt
    reports/final_first_run.txt reports/final_second_run.txt reports/docker_ps.txt
    reports/docker_logs.txt reports/docker_inspect.txt reports/docker_inspect.json reports/docker_image.txt
    reports/volume.txt reports/curl.txt reports/page.txt reports/health.txt
    reports/docker_service.txt reports/docker_enabled.txt reports/permissions.txt
    reports/network_before.txt reports/network_after.txt reports/runtime_assertions.txt
    reports/git_history.txt reports/git_diff.txt ../.github/workflows/week16-verify.yml
)
for visual in screenshots/task*.png; do required+=("$visual"); done
missing=0
{
    printf 'CVNP1601 Week 16 evidence report\nHostname: %s\nUTC: %s\n\n' "$(hostname)" "$(date -u +%FT%TZ)"
    for file in "${required[@]}"; do
        if [[ -s $file ]]; then
            printf 'FOUND    %s\n' "$file"
        else
            printf 'MISSING  %s\n' "$file"
            missing=$((missing + 1))
        fi
    done
    printf '\nMissing required files: %s\n' "$missing"
    python3 - <<'PY'
import hashlib, json
from pathlib import Path
m = json.loads(Path('screenshots/manifest.json').read_text())
assert isinstance(m, dict), 'Native VM terminal capture has not completed'
assert m.get('kind') == 'native-terminal-captures' and m.get('complete') is True
assert m['hostname'] == 'cvnp1601-lab' and m['user'] == 'sindini'
assert len(m['images']) == 23
for view in m['images']:
    assert view['exit_status'] == 0
    assert hashlib.sha256(Path(view['source']).read_bytes()).hexdigest() == view['source_sha256'], view['file']
    assert hashlib.sha256((Path('screenshots') / view['file']).read_bytes()).hexdigest() == view['image_sha256'], view['file']
print('Native VM terminal screenshots: PASS (23 real display captures, identity and hashes verified)')
PY
    if [[ $missing -eq 0 ]] && grep -Fq '**Deployment evidence status:** **PASS**' final-evidence-report.md; then
        printf 'Deployment verification: PASS\n'
    else
        printf 'Deployment verification: INCOMPLETE — file presence is not proof of a working deployment.\n'
        exit 1
    fi
} | tee evidence-report.txt
