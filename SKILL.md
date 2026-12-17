---
name: remote-control-harness-review
description: Help a user pick and set up a way for their AI agent to remotely control a PC (or phone) by computer use. Interviews the user step by step about the features they need, screens a database of 33 projects and hosted APIs (stars, OS, interface, phone access, pipelines, task files, limits), then sets up a minimal harness (pi, any OpenAI-compatible API, or an MCP client) that runs task.md files once, as a pipeline, or on a schedule. Use when the user wants an agent to drive a computer through an API, control a PC from their phone, automate desktop work, or compare computer-use projects.
---

# Remote control harness review

Files next to this one:

| Path | What it is |
|---|---|
| `db/projects.json` | The database: one record per project or hosted API, with the field meanings at the top |
| `screen.py` | Filters the database by demand and ranks matches by stars; `--markdown` prints a table |
| `refresh.py` | Updates stars, last push, licence and archived flag from GitHub (needs `gh`) |
| `harness/pi/run-task.sh` | Runs one task file with pi driving the desktop |
| `harness/api/loop.py` | The same loop for any OpenAI-compatible API, Python standard library only |
| `harness/pipeline.sh` | Runs every task file in a folder in order, stops at the first failure |
| `harness/cron-lines.sh` | Prints crontab lines for task files that carry a `schedule:` |
| `harness/tasks/` | Task files (`01-name.md`, `02-name.md`, ...) |

## Step 1: interview the user, one question at a time

Ask each question with options, using the harness's question tool if it has one. Move to the next only after an answer. Each answer becomes one `screen.py` flag.

| # | Question | Options | Flag |
|---|---|---|---|
| 1 | What should the agent operate? | My own PC / an isolated sandbox desktop / a phone / only apps and web through connectors | `--target own-pc\|sandbox\|phone\|apps` |
| 2 | Which operating system is it? | Windows / macOS / Linux / Android / iOS | `--os ...` |
| 3 | How will your agent connect to it? | MCP client (Claude Code, Cursor, Codex) / shell commands (pi or any CLI agent) / REST or SDK from my own code / a chat app | `--interface mcp`, `cli`, `rest` or `sdk`, `telegram` (repeatable) |
| 4 | Which model will drive it? | Text-only model (DeepSeek, most local models) / vision model (Claude, GPT, Gemini, Qwen-VL) | text-only: `--sees accessibility` |
| 5 | Do you need to send tasks or watch from your phone? | Yes / no | `--phone` |
| 6 | Should tasks run on a schedule or replay without the model? | No / schedule / replay with no model calls / a task graph | `--pipeline schedule\|replay\|dag\|any` |
| 7 | Do you want to write tasks as files? | No / Markdown / SKILL.md playbooks / YAML | `--task-file markdown\|skill_md\|yaml\|any` |
| 8 | Must it ask before risky actions? | Yes / no | `--approvals` |
| 9 | Self-hosted only, or is a paid cloud service fine? | Self-hosted only / cloud is fine | `--self-hosted` |

## Step 2: screen and present

Run `python3 screen.py <flags>` from this folder. It prints two groups: projects that match every answer, and projects whose README does not say for one of them.

Show the top three matches in a table with stars, how they connect, phone access, pipeline, task file and capability limit. If nothing matches, drop the last flag the user called least important and say which one was dropped. Before recommending a project, check that its last push is recent and it is not archived (`refresh.py` updates both). Open the project's docs before saying it cannot do something marked "not stated". The user chooses.

## Step 3: set up the harness

The harnesses here drive the desktop through a driver CLI. The default is `agent-desktop` (`npm install -g agent-desktop`, macOS, Windows, Linux). It reads the accessibility tree as text, so a text-only model can drive it. It carries its own guide, which the harnesses load with `agent-desktop skills get desktop`. For a remote PC, install the driver there and set `DRIVER="ssh <host> agent-desktop"`. Any CLI with the same `skills get desktop` command and JSON output works as `DRIVER`.

| The user's agent | Setup | Run one task |
|---|---|---|
| pi | pi installed and logged in to a model | `DRIVER=... harness/pi/run-task.sh harness/tasks/01-x.md`; `PI_ARGS="--model ..."` picks the model |
| Any OpenAI-compatible API | `API_KEY`, `MODEL`, and `API_BASE` for anything but OpenAI | `DRIVER=... python3 harness/api/loop.py harness/tasks/01-x.md` |
| An MCP client | `claude mcp add agent-desktop -- agent-desktop mcp`, or the chosen project's MCP server (e.g. `uvx windows-mcp`) | Ask the client in chat; for unattended runs use one of the two rows above |
| A chosen product with its own app (nod, suparagent, pdagent, OpenMausBot) | Follow its install guide | Its own scheduler and phone channel replace this harness |

Then, with the user:

1. Check the driver works: `$DRIVER status` (on macOS, `$DRIVER permissions --guide` first).
2. Write the first task file from the example in `harness/tasks/`: a goal, a "Done when" the agent can see in a snapshot, and a "Never" list.
3. Run it once and read the log in `harness/runs/`. A run passes only when it ends with `DONE:` (pi) or `DONE` status (API loop).
4. For a chain of steps, number the task files and run `harness/pipeline.sh harness/tasks`. Set `RUNNER=harness/api/loop.py` if the user does not use pi.
5. For a schedule, add `schedule: "<cron>"` to the task's front matter, run `harness/cron-lines.sh`, and paste its output into `crontab -e` on the machine that runs the agent.

## Safety

- Every full-computer tool is open to prompt injection from page and image text. Keep the "Never" list in every task and prefer a sandbox or a project with approvals for anything that sends, pays or deletes.
- The pi harness gives pi only the bash tool. Snapshots can hold private screen content; keep `harness/runs/` out of public places.

## Keep the database current

Run `python3 refresh.py` when `surveyed` in `db/projects.json` is over a month old, then regenerate `projects.md` with `python3 screen.py --include-archived --markdown`. To add a project, copy a record in `db/projects.json`, fill every field from its README (null where it does not say), and run `refresh.py`.
