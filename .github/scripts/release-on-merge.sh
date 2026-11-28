#!/usr/bin/env bash
# Choose the next v0.1.0-beta.N release for the current main tip.
#
# Pushes a pin commit (VERSION + compose default + .env.example) when main is
# not already tagged and is not itself a pin commit. Does not push the git tag:
# release.yml creates that tag only after the images are published, because a
# tag push made with GITHUB_TOKEN does not start other workflows.
#
# An untagged pin commit ([skip release]) is a retry of the same version, not
# a new one. A tip that already has a v* tag is left alone so the pin push
# cannot release twice.
#
#   .github/scripts/release-on-merge.sh --dry-run
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"

if [ "${1:-}" = "--dry-run" ]; then
  "$root/.github/scripts/next-version.sh"
  exit 0
fi

if [ -z "${GITHUB_OUTPUT:-}" ]; then
  echo "GITHUB_OUTPUT is required (or pass --dry-run)" >&2
  exit 1
fi

emit() {
  local created="$1" tag="${2:-}" sha="${3:-}"
  {
    echo "created=$created"
    echo "tag=$tag"
    echo "sha=$sha"
  } >> "$GITHUB_OUTPUT"
}

git fetch origin main --tags --force
git checkout -B release-tmp origin/main

if git tag --points-at HEAD | grep -Eq '^v[0-9]'; then
  echo "HEAD $(git rev-parse --short HEAD) already has a version tag; not releasing again."
  emit false
  exit 0
fi

if git log -1 --format=%B | grep -q '\[skip release\]'; then
  tag="$(tr -d '[:space:]' < VERSION)"
  case "$tag" in
    v*) ;;
    *) echo "VERSION is not a v* tag: $tag" >&2; exit 1 ;;
  esac
  if git rev-parse -q --verify "refs/tags/${tag}" >/dev/null; then
    echo "Tag $tag already exists on another commit; refusing to move it." >&2
    exit 1
  fi
  echo "Untagged pin commit; retrying publish of $tag at $(git rev-parse --short HEAD)."
  emit true "$tag" "$(git rev-parse HEAD)"
  exit 0
fi

tag="$("$root/.github/scripts/next-version.sh")"
if git rev-parse -q --verify "refs/tags/${tag}" >/dev/null; then
  echo "Tag $tag already exists; refusing to move it." >&2
  exit 1
fi

old="$(tr -d '[:space:]' < VERSION)"
"$root/.github/scripts/pin-version.sh" "$old" "$tag"

git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add VERSION docker-compose.yml .env.example
git commit -m "chore: pin image tag to ${tag} [skip release] [skip ci]"

for attempt in 1 2 3 4 5; do
  if git push origin HEAD:main; then
    break
  fi
  if [ "$attempt" -eq 5 ]; then
    echo "Failed to push the pin commit to main." >&2
    exit 1
  fi
  echo "Push rejected (attempt ${attempt}); rebasing onto origin/main."
  git fetch origin main --tags
  if ! git rebase origin/main; then
    git rebase --abort || true
    echo "Rebase onto origin/main failed." >&2
    exit 1
  fi
done

echo "Pinned $tag at $(git rev-parse --short HEAD). The git tag is created after images publish."
emit true "$tag" "$(git rev-parse HEAD)"
