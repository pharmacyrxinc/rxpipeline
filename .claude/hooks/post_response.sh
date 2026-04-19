#!/bin/bash
# Runs after every Claude response. If files changed: run tests, commit to develop on pass.

cd "$(git rev-parse --show-toplevel)" || exit 0

# Check for any changes (staged, unstaged, or untracked files that are tracked)
CHANGED=$(git status --porcelain)
if [ -z "$CHANGED" ]; then
  exit 0
fi

# Enforce develop branch — never auto-commit to main
BRANCH=$(git symbolic-ref --short HEAD 2>/dev/null)
if [ "$BRANCH" = "main" ]; then
  echo '{"systemMessage": "⛔ Auto-commit skipped: currently on main branch. Switch to develop first."}'
  exit 0
fi

if [ "$BRANCH" != "develop" ]; then
  echo "{\"systemMessage\": \"⚠️ Auto-commit skipped: on branch '$BRANCH', not develop. Commit manually if intended.\"}"
  exit 0
fi

# Run tests
echo "Running tests..." >&2
TEST_OUTPUT=$(uv run pytest tests/ -v 2>&1)
TEST_EXIT=$?

if [ $TEST_EXIT -ne 0 ]; then
  # Tests failed — report but do NOT commit
  ESCAPED=$(echo "$TEST_OUTPUT" | tail -20 | python3 -c "import sys,json; print(json.dumps(sys.stdin.read()))")
  echo "{\"systemMessage\": \"❌ Tests FAILED — changes not committed. Fix before next session.\\n$ESCAPED\"}"
  exit 0
fi

# Tests passed — stage and commit
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')
git add -A
git commit -m "auto: claude session changes [$TIMESTAMP]" --quiet

COMMIT_SHA=$(git rev-parse --short HEAD)
echo "{\"systemMessage\": \"✅ Tests passed. Changes committed to develop ($COMMIT_SHA) at $TIMESTAMP.\"}"
