# remote-control-harness-review

```text
Use the skill at https://github.com/pakaLFZ/remote-control-harness-review to ask me what I need, pick the best way for my AI agent to remotely control my computer, and set up its harness.
```

## What the prompt does

| Step | Your agent will |
|---|---|
| 1. Interview | Ask you nine short questions, one at a time: what to control (your PC, a sandbox, a phone), the OS, how your agent connects (MCP, shell, REST, chat app), text-only or vision model, phone access, schedules or replay, task files, approvals, self-hosted or cloud |
| 2. Screen | Filter a database of 33 projects and hosted APIs by your answers and show the top three by GitHub stars, each with its limits |
| 3. Set up | Install a driver and a minimal harness for your agent (pi, any OpenAI-compatible API, or an MCP client) |
| 4. First run | Write your first `task.md` (goal, done-when, never), run it once, then chain tasks into a pipeline or put them on a schedule |

## Results in brief (GitHub stars, 2026-12-18)

| If you need | Best candidates | Main limit |
|---|---|---|
| Your agent drives your own PC through an API | vercel-labs/agent-desktop (29k, any OS, text-only models work), CursorTouch/Windows-MCP (13k, Windows, remote mode), trycua/cua Driver (36k) | Only apps that expose an accessibility tree; Windows-MCP is Windows only |
| An isolated desktop driven through an API | trycua/cua (36k), agent-infra/sandbox (6.5k), e2b-dev/desktop (1.6k, paid cloud) | Not your own PC; cua's macOS VMs need Apple silicon |
| Send tasks from your phone | n8n-io/nod (7.7k: app, Telegram, WhatsApp), Anil-matcha/suparagent (7.4k: Android app, Telegram), techgniouss/pdagent (Telegram, Windows) | nod is a research preview; suparagent is experimental |
| Scheduled or replayable pipelines | nod and suparagent schedules, OpenMausBot routines (33k), OpenAdapt replay with no model calls (1.9k), microsoft/UFO task graphs (10k) | Schedules run only while the host is on |
| Tasks written as files | OpenMausBot (team in one `.md`), TuriX-CUA (SKILL.md playbooks), OpenAdapt (`task.yaml`) | TuriX's main build is macOS only |
| Control a phone itself | minitap-ai/mobile-use (3.5k, Android and iOS), CursorTouch/Android-MCP (1k), pockebot/openpocket (0.9k) | Most are Android only |

Avoid: bytedance/UI-TARS-desktop (40k) and bytebot (11k) are archived. Every full-computer tool can be hijacked by text on a web page or in an image (prompt injection), so keep a "never" list in each task.

Full table: [projects.md](projects.md).

## Install

`git clone https://github.com/pakaLFZ/remote-control-harness-review ~/.claude/skills/remote-control-harness-review`
