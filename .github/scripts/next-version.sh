#!/usr/bin/env bash
# Print the next tag on the v0.1.0-beta.N line.
# The highest existing numeric suffix wins; this does not read commit messages.
#
# RELEASE_NOTES.md describes an untagged v0.2.0 milestone. To leave the beta
# line, change this script in a pull request before the merge that should
# publish the new version. A manually pushed v0.2.0 tag does not switch the
# sequence by itself.
set -euo pipefail

latest="$(git tag -l 'v0.1.0-beta.*' | sed -nE 's/^v0\.1\.0-beta\.([0-9]+)$/\1/p' | sort -n | tail -1)"
if [ -z "$latest" ]; then
  echo "error: no v0.1.0-beta.N tag found" >&2
  exit 1
fi
echo "v0.1.0-beta.$((latest + 1))"
