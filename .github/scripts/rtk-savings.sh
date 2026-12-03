#!/usr/bin/env bash
set -euo pipefail

# A run without RTK setup or recorded commands can still finish normally.
[[ -n "${RTK_DB_PATH:-}" && -f "$RTK_DB_PATH" ]] || exit 0

if saved="$(rtk gain --format json 2>/dev/null |
  jq -er '.summary.total_saved | numbers | select(. >= 0 and floor == .)' 2>/dev/null)"; then
  printf 'RTK estimated token savings: %s tokens.\n' "$saved"
fi
