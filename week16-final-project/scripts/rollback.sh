#!/usr/bin/env bash
# Stop/remove only this project's container. The named data volume is preserved.
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
if (( EUID == 0 )); then docker_cmd=(docker); else docker_cmd=(sudo -n docker); fi
umask 077
evidence_dir="reports/rollback-$(date -u +%Y%m%dT%H%M%S)-$$"
mkdir -p "$evidence_dir"
printf 'Hostname: %s\nUTC: %s\n' "$(hostname)" "$(date -u +%FT%TZ)" > "$evidence_dir/context.txt"
# Any capture failure stops the script before removal, preserving the original state.
"${docker_cmd[@]}" logs --timestamps --tail 100 final-web > "$evidence_dir/container.log" 2>&1
"${docker_cmd[@]}" inspect final-web > "$evidence_dir/inspect.json"
"${docker_cmd[@]}" volume inspect final-web-data > "$evidence_dir/volume-before.json"
"${docker_cmd[@]}" stop final-web
"${docker_cmd[@]}" rm final-web
"${docker_cmd[@]}" volume inspect final-web-data > "$evidence_dir/volume-after.json"
printf 'Preserved logs, configuration, and final-web-data. Evidence: %s\n' "$evidence_dir"
printf 'Restore: ansible-playbook -i inventory.ini site.yml\n'
