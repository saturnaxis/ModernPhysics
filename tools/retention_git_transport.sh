#!/usr/bin/env bash
# Transfer checkout authentication to the isolated Git process only.
set -euo pipefail
set +x
if (( $# == 0 )); then exit 2; fi
if [[ -v GIT_CONFIG_COUNT ]]; then
  echo "Unexpected inherited Git configuration; refusing retention" >&2
  exit 1
fi
key=http.https://github.com/.extraheader
if ! auth_header="$(git config --local --get "$key")" || [[ -z "${auth_header//[[:space:]]/}" ]]; then
  echo "Missing checkout authentication; refusing retention" >&2
  exit 1
fi
export GIT_CONFIG_COUNT=1
export GIT_CONFIG_KEY_0="$key"
export GIT_CONFIG_VALUE_0="$auth_header"
unset auth_header
exec "$@"
