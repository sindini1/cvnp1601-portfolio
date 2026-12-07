#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
result=0
{
    printf 'CVNP1601 Week 15 evidence report\nHostname: %s\nUTC: %s\n\n' "$(hostname)" "$(date -u +%FT%TZ)"
    missing=0
    required=(inventory.ini ansible.cfg site.yml files/index.html README.md
        week15-diagnosis.md tech-lead-note.md troubleshooting-narrative.md
        requirements.txt requirements-controller.txt collect-evidence.sh
        scripts/capture.sh scripts/run-project.sh scripts/verify-runtime.sh
        scripts/configure-approved-runner.sh scripts/verify-privileges.sh
        scripts/verify-evidence.py scripts/capture-vm-terminal.py
        reports/environment.txt reports/project-tree.txt reports/inventory.txt
        reports/ping.txt reports/syntax_check.txt reports/check_mode.txt
        reports/first_run.txt reports/second_run.txt reports/recap-comparison.txt
        reports/service.txt reports/package.txt reports/curl.txt reports/page.txt
        reports/network_before.txt reports/network_after.txt reports/permissions.txt
        reports/nginx_journal.txt reports/runtime_assertions.txt reports/git_history.txt
        reports/git_diff.txt reports/vm_identity.txt reports/approved_run.txt
        reports/privilege_scope.txt screenshots/manifest.json
        ../.github/workflows/week15-verify.yml)
    for file in "${required[@]}"; do
        if [[ -s $file ]]; then printf 'FOUND    %s\n' "$file";
        else printf 'MISSING  %s\n' "$file"; missing=$((missing+1)); fi
    done
    printf '\nMissing required files: %s\n' "$missing"
    [[ $missing == 0 ]] || result=1
    python3 scripts/verify-evidence.py || result=1
    exit "$result"
} 2>&1 | tee evidence-report.txt
