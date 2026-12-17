#!/usr/bin/env bash
# Run one task file with pi driving the desktop through a driver CLI.
# DRIVER: the driver command, run locally or over ssh, e.g. DRIVER="ssh mypc agent-desktop". Default: agent-desktop.
# PI_ARGS: extra pi options, e.g. PI_ARGS="--model deepseek/deepseek-chat".
set -euo pipefail
task="$1"
driver="${DRIVER:-agent-desktop}"
here="$(cd "$(dirname "$0")" && pwd)"
log_dir="${LOG_DIR:-$here/../runs}"
mkdir -p "$log_dir"
log="$log_dir/$(date +%Y%m%d-%H%M%S)-$(basename "$task" .md).log"
guide="$($driver skills get desktop)"
rules="Operate the computer only by running the shell command: $driver <command>. Each call prints one JSON envelope. Take a snapshot before acting and another after, to verify. End your answer with one line: DONE: <what was done> or FAILED: <why>."
# shellcheck disable=SC2086
pi -p --no-session --tools bash ${PI_ARGS:-} --append-system-prompt "$guide" --append-system-prompt "$rules" @"$task" "Carry out this task." 2>&1 | tee "$log"
if grep -q '^DONE:' "$log"; then
  exit 0
fi
echo "task did not report DONE; log: $log" >&2
exit 1
