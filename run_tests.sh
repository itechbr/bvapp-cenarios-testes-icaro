#!/usr/bin/env bash
set -euo pipefail

HEADLESS="${HEADLESS:-1}"
BROWSER="${SELENIUM_BROWSER:-chrome}"
TARGET="${1:-}"

export SELENIUM_BROWSER="$BROWSER"
export HEADLESS="$HEADLESS"
if [[ "$HEADLESS" == "0" ]]; then
    export SELENIUM_HEADLESS="false"
else
    export SELENIUM_HEADLESS="true"
fi

if command -v uv >/dev/null 2>&1; then
    RUNNER=(uv run python)
else
    RUNNER=(python3)
fi

if [[ -n "$TARGET" ]]; then
    "${RUNNER[@]}" manage.py test "$TARGET" -v 2
else
    "${RUNNER[@]}" manage.py test turbinas functional_tests -v 2
fi
