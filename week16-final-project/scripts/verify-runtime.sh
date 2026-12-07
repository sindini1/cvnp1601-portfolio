#!/usr/bin/env bash
# Run on the deployed host. No Docker-group membership or socket permission changes.
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
source scripts/capture.sh
mkdir -p reports
if (( EUID == 0 )); then docker_cmd=(docker); else docker_cmd=(sudo -n docker); fi

capture reports/docker_ps.txt "${docker_cmd[@]}" ps --no-trunc
capture reports/curl.txt curl --fail --show-error --silent --head http://127.0.0.1:8080/
capture reports/page.txt curl --fail --show-error --silent http://127.0.0.1:8080/
capture reports/health.txt curl --fail --show-error --silent http://127.0.0.1:8080/healthz
capture reports/docker_logs.txt "${docker_cmd[@]}" logs --timestamps --tail 50 final-web
capture reports/docker_inspect.txt "${docker_cmd[@]}" inspect final-web
"${docker_cmd[@]}" inspect final-web > reports/docker_inspect.json
capture reports/volume.txt "${docker_cmd[@]}" volume inspect final-web-data
capture reports/docker_image.txt "${docker_cmd[@]}" image inspect nginxinc/nginx-unprivileged:1.28.0-alpine
capture reports/docker_service.txt systemctl is-active docker
capture reports/docker_enabled.txt systemctl is-enabled docker
capture reports/network_after.txt ss -ltn
if (( EUID == 0 )); then stat_cmd=(stat); else stat_cmd=(sudo -n stat); fi
mountpoint=$("${docker_cmd[@]}" volume inspect --format '{{.Mountpoint}}' final-web-data)
capture reports/permissions.txt "${stat_cmd[@]}" -c '%a %U:%G %n' \
    /opt/cvnp1601-final /opt/cvnp1601-final/default.conf "$mountpoint" "$mountpoint/index.html"
capture reports/runtime_assertions.txt python3 scripts/assert-runtime.py
