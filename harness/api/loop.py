#!/usr/bin/env python3
"""Minimal computer-use loop for any OpenAI-compatible chat API (OpenAI, DeepSeek, OpenRouter, vLLM, Ollama): the model drives the desktop through a driver CLI and stops by calling finish.

Usage: API_KEY=... MODEL=... [API_BASE=https://api.openai.com/v1] [DRIVER="ssh mypc agent-desktop"] python3 loop.py task.md
"""
import json
import os
import shlex
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

task_path = Path(sys.argv[1])
api_base = os.environ.get("API_BASE", "https://api.openai.com/v1").rstrip("/")
api_key = os.environ["API_KEY"]
model = os.environ["MODEL"]
driver = shlex.split(os.environ.get("DRIVER", "agent-desktop"))
max_steps = int(os.environ.get("MAX_STEPS", "40"))
log_dir = Path(os.environ.get("LOG_DIR", Path(__file__).resolve().parent.parent / "runs"))
log_dir.mkdir(parents=True, exist_ok=True)
log_path = log_dir / f"{time.strftime('%Y%m%d-%H%M%S')}-{task_path.stem}.jsonl"

guide = subprocess.run(driver + ["skills", "get", "desktop"], capture_output=True, text=True).stdout
system_prompt = "You operate a computer only through the desktop tool, which runs one command of the driver CLI and returns its JSON envelope. Take a snapshot before acting and another after, to verify. When the task is complete, or cannot be completed, call finish.\n\n" + guide

desktop_tool = {
    "type": "function",
    "function": {
        "name": "desktop",
        "description": "Run one driver command, e.g. 'snapshot --app Excel -i' or 'click @s1:e8'. Returns its JSON envelope.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                },
            },
            "required": ["command"],
        },
    },
}
finish_tool = {
    "type": "function",
    "function": {
        "name": "finish",
        "description": "End the task.",
        "parameters": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "enum": ["done", "failed"],
                },
                "summary": {
                    "type": "string",
                },
            },
            "required": ["status", "summary"],
        },
    },
}
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
}
messages = [
    {
        "role": "system",
        "content": system_prompt,
    },
    {
        "role": "user",
        "content": task_path.read_text(),
    },
]

status = "failed"
summary = "step limit reached"
finished = False
for step in range(max_steps):
    body = {
        "model": model,
        "messages": messages,
        "tools": [desktop_tool, finish_tool],
    }
    request = urllib.request.Request(api_base + "/chat/completions", data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(request, timeout=300) as response:
        reply = json.load(response)["choices"][0]["message"]
    reply.pop("reasoning_content", None)
    messages.append(reply)
    calls = reply.get("tool_calls") or []
    if not calls:
        nudge = {
            "role": "user",
            "content": "Continue with a tool call, or call finish.",
        }
        messages.append(nudge)
        continue
    for call in calls:
        name = call["function"]["name"]
        arguments = json.loads(call["function"]["arguments"] or "{}")
        if name == "finish":
            status = arguments.get("status", "failed")
            summary = arguments.get("summary", "")
            finished = True
            output = "ok"
        else:
            result = subprocess.run(driver + shlex.split(arguments.get("command", "")), capture_output=True, text=True, timeout=120)
            output = (result.stdout + result.stderr)[:30000]
        tool_message = {
            "role": "tool",
            "tool_call_id": call["id"],
            "content": output,
        }
        messages.append(tool_message)
        record = {
            "step": step,
            "tool": name,
            "arguments": arguments,
            "output": output[:2000],
        }
        with log_path.open("a") as log:
            log.write(json.dumps(record) + "\n")
    if finished:
        break

print(f"{status.upper()}: {summary}")
print(f"log: {log_path}")
sys.exit(0 if status == "done" else 1)
