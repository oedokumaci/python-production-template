#!/usr/bin/env bash
set -euo pipefail

. tests/helpers.sh
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
output="$work/project"
export GIT_AUTHOR_NAME="Template CI" GIT_COMMITTER_NAME="Template CI"
export GIT_AUTHOR_EMAIL="ci@example.invalid" GIT_COMMITTER_EMAIL="ci@example.invalid"
# git-changelog uses origin to format links. All test pushes stay in this temporary bare repository.
git init --bare --initial-branch=main "$work/origin.git"

echo
echo "///////////////////////////////////////////"
echo "             GENERATING PROJECT"
echo "///////////////////////////////////////////"
echo
generate "${PWD}" "${output}"
.venv/bin/python tests/check_dependency_cooldown.py "$output/uv.lock"
cd "${output}"
git remote add origin "$work/origin.git"

echo
echo "///////////////////////////////////////////"
echo "             TESTING PROJECT"
echo "///////////////////////////////////////////"
echo
echo ">>> Creating initial commit (feat)"
git add -A .
git commit -m "feat: Initial commit"
git tag -m "" -a 0.1.0
git push origin HEAD:refs/heads/main
test "$(git rev-parse HEAD)" = "$(git --git-dir="$work/origin.git" rev-parse refs/heads/main)"
echo
echo ">>> Listing available tasks"
uv run --locked task --list
echo
if [ -z "${SKIP_SETUP:-}" ]; then
    echo ">>> Setting up Python environment"
    uv run --locked task setup
    echo
    echo ">>> Listing tasks again"
    uv run --locked task --list
    echo
fi
echo ">>> Formatting/linting and asserting there are no changes"
uv run --locked task fix
diff="$(git status --porcelain=v1 2>/dev/null)"
if [ -n "${diff}" ]; then
    echo
    echo "Status:"
    echo "${diff}"
    echo "Diff:"
    git diff
    exit 1
fi
echo
echo ">>> Running CI checks"
uv run --locked task ci
echo
echo ">>> Building documentation"
uv run --locked task docs_build
echo
echo ">>> Running tests"
uv run --locked task test
echo
echo ">>> Creating second commit (fix)"
touch empty
git add empty
git commit -m "fix: Fix all bugs"
echo
echo ">>> Updating changelog"
uv run --locked task changelog
echo
echo ">>> Checking changelog's contents"
grep '0\.1\.0' CHANGELOG.md
grep 'Features' CHANGELOG.md
grep 'Bug Fixes' CHANGELOG.md
echo
echo ">>> Cleaning directory"
uv run --locked task clean
