#!/usr/bin/env bash
# Source this helper. pipefail retains failures even when tee successfully writes a log.
set -Eeuo pipefail

capture() {
    local output=$1
    shift
    {
        printf 'Hostname: %s\nUTC: %s\nCommand: ' "$(hostname)" "$(date -u +%FT%TZ)"
        printf '%q ' "$@"
        printf '\n\n'
        local result=0
        "$@" || result=$?
        printf '\nExit status: %s\n' "$result"
        return "$result"
    } 2>&1 | tee "$output"
}
