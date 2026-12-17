#!/usr/bin/env bash
# Print crontab lines for every task file whose front matter has a schedule: line. Paste the output into crontab -e.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
tasks="${1:-$here/tasks}"
runner="${RUNNER:-$here/pi/run-task.sh}"
mkdir -p "$here/runs"
echo "PATH=$PATH"
echo "DRIVER=${DRIVER:-agent-desktop}"
for task in "$tasks"/*.md; do
  schedule="$(sed -n 's/^schedule: *"\{0,1\}\([^"]*\)"\{0,1\} *$/\1/p' "$task" | head -n 1)"
  if [ -n "$schedule" ]; then
    echo "$schedule $runner $task >> $here/runs/cron.log 2>&1"
  fi
done
