#!/usr/bin/env bash
# Print the CHANGELOG.md section of the given version (without its heading); fail if there is none.
set -euo pipefail
version="$1"
notes=$(awk -v heading="## ${version}" '
  $0 == heading { found = 1; next }
  found && /^## / { exit }
  found { print }
' CHANGELOG.md | sed -e '/./,$!d')  # drop leading blank lines
if [ -z "$(echo "$notes" | tr -d '[:space:]')" ]; then
  echo "CHANGELOG.md has no section '## ${version}'" >&2
  exit 1
fi
printf '%s\n' "$notes"
