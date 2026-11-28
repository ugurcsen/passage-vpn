#!/usr/bin/env bash
# Fixture test for the beta tag sequence and the compose pin rewrite.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$root/../.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

git -C "$tmp" init -q
git -C "$tmp" config user.email "test@example.com"
git -C "$tmp" config user.name "test"
echo pin > "$tmp/README"
git -C "$tmp" add README
git -C "$tmp" commit -qm init
for tag in v0.1.0-beta.2 v0.1.0-beta.9 v0.1.0-beta.30 v0.2.0 v0.1.0-beta.30-rc1; do
  git -C "$tmp" tag "$tag"
done

got="$(cd "$tmp" && "$root/next-version.sh")"
if [ "$got" != "v0.1.0-beta.31" ]; then
  echo "expected v0.1.0-beta.31, got $got" >&2
  exit 1
fi

empty="$(mktemp -d)"
git -C "$empty" init -q
git -C "$empty" config user.email "test@example.com"
git -C "$empty" config user.name "test"
echo x > "$empty/README"
git -C "$empty" add README
git -C "$empty" commit -qm init
if (cd "$empty" && "$root/next-version.sh") >/dev/null 2>&1; then
  echo "expected failure when no beta tags exist" >&2
  exit 1
fi
rm -rf "$empty"

cp "$repo/docker-compose.yml" "$repo/.env.example" "$repo/VERSION" "$tmp/"
(
  cd "$tmp"
  "$root/pin-version.sh" "$(tr -d '[:space:]' < VERSION)" v0.1.0-beta.31
)
if [ "$(tr -d '[:space:]' < "$tmp/VERSION")" != "v0.1.0-beta.31" ]; then
  echo "VERSION was not rewritten" >&2
  exit 1
fi
if grep -q 'v0.1.0-beta.30' "$tmp/docker-compose.yml" "$tmp/.env.example"; then
  echo "old pin still present after rewrite" >&2
  exit 1
fi
if [ "$(grep -c 'v0.1.0-beta.31' "$tmp/docker-compose.yml")" -lt 5 ]; then
  echo "expected the image pin in every published service" >&2
  exit 1
fi
echo "next-version and pin-version ok ($got)"
