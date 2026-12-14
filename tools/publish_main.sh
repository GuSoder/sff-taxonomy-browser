#!/usr/bin/env bash
# Publish only the committed, validated tree. Do not bypass this with raw git push.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 || $(git symbolic-ref --quiet --short HEAD) != main ]]; then
    echo 'Usage: tools/publish_main.sh (from a clean main checkout)' >&2
    exit 2
fi
if [[ -n $(git status --porcelain) ]]; then
    echo 'FAIL: publish requires a clean worktree; verify and commit the intended changes first' >&2
    exit 1
fi
base=$(git ls-remote --exit-code origin refs/heads/main | cut -f1)
target=$(git rev-parse HEAD)
if ! git merge-base --is-ancestor "$base" "$target"; then
    echo 'FAIL: origin/main is not an ancestor of this checkout; fetch and reconcile before publishing' >&2
    exit 1
fi
./verify_local.sh --covers-only "$base" "$target" --every-commit
./verify_local.sh "$base"
# Explicit checked commit prevents a moving local branch from swapping the validated payload.
git push origin "$target:refs/heads/main"
