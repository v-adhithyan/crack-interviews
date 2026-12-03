#!/usr/bin/env bash
set -euo pipefail

version=v1.3.0
asset=rtk-oss-x86_64-unknown-linux-musl.tar.gz
sha256=e24a74d05cc66fe7e4eaa31421198314bbb68ad434570141808c58ee2bf4035a

rtk_dir="$(mktemp -d "$RUNNER_TEMP/rtk.XXXXXX")"
curl --fail --silent --show-error --location --retry 3 \
  --output "$rtk_dir/$asset" \
  "https://github.com/rtk-ai/rtk/releases/download/$version/$asset"
printf '%s  %s\n' "$sha256" "$rtk_dir/$asset" | sha256sum --check --status
tar -xzf "$rtk_dir/$asset" -C "$rtk_dir" rtk
"$rtk_dir/rtk" --version

printf '%s\n' "$rtk_dir" >> "$GITHUB_PATH"
printf 'RTK_DB_PATH=%s\n' "$rtk_dir/tracking.db" >> "$GITHUB_ENV"
