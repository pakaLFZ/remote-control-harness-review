#!/usr/bin/env bash
# Run every task file in a folder in name order (01-*.md, 02-*.md, ...); stop at the first that does not report DONE.
# RUNNER: the harness to use. Default: the pi runner next to this file.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
tasks="${1:-$here/tasks}"
runner="${RUNNER:-$here/pi/run-task.sh}"
for task in "$tasks"/*.md; do
  echo "== $task"
  if ! "$runner" "$task"; then
    echo "pipeline stopped at $task" >&2
    exit 1
  fi
done
echo "pipeline done: $tasks"
