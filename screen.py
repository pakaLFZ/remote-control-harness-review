"""Screen the remote computer-use database by demand and rank the matches by GitHub stars."""
import argparse
import json
from pathlib import Path

DB = Path(__file__).resolve().parent / "db" / "projects.json"

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--target", choices=["own-pc", "sandbox", "phone", "apps"])
parser.add_argument("--os", choices=["windows", "macos", "linux", "android", "ios"])
parser.add_argument("--interface", action="append", default=[], help="accept any of these (repeat): mcp cli sdk rest api app web-ui telegram whatsapp discord slack ssh")
parser.add_argument("--sees", choices=["accessibility", "screenshot"])
parser.add_argument("--phone", action="store_true", help="tasks can be sent or watched from a phone")
parser.add_argument("--pipeline", choices=["any", "schedule", "routine", "replay", "dag", "eval"])
parser.add_argument("--task-file", choices=["any", "markdown", "skill_md", "yaml"])
parser.add_argument("--approvals", action="store_true", help="asks before risky actions")
parser.add_argument("--self-hosted", action="store_true", help="drop paid cloud services")
parser.add_argument("--include-archived", action="store_true")
parser.add_argument("--markdown", action="store_true", help="print a Markdown table")
parser.add_argument("--json", action="store_true")
args = parser.parse_args()

projects = json.loads(DB.read_text())["projects"]
matched = []
unstated = []
for project in projects:
    if project["archived"] and not args.include_archived:
        continue
    if args.target and args.target not in project["target"]:
        continue
    if args.os and args.os not in project["os"]:
        continue
    if args.self_hosted and project["hosted"]:
        continue
    if args.interface:
        accepted = False
        for interface in args.interface:
            if interface in project["interface"]:
                accepted = True
        if not accepted:
            continue
    if args.pipeline == "any" and not project["pipeline"]:
        continue
    if args.pipeline and args.pipeline != "any" and args.pipeline not in project["pipeline"]:
        continue
    if args.task_file == "any" and not project["task_file"]:
        continue
    if args.task_file and args.task_file != "any" and args.task_file not in project["task_file"]:
        continue
    unknown = []
    if args.sees:
        if project["sees"] is None:
            unknown.append("sees")
        elif project["sees"] not in (args.sees, "both"):
            continue
    if args.phone:
        if project["phone_control"] is None:
            unknown.append("phone")
        elif not project["phone_control"]:
            continue
    if args.approvals:
        if project["approvals"] is None:
            unknown.append("approvals")
        elif not project["approvals"]:
            continue
    if unknown:
        project["unstated"] = unknown
        unstated.append(project)
    else:
        matched.append(project)

matched.sort(key=lambda project: project["stars"] or -1, reverse=True)
unstated.sort(key=lambda project: project["stars"] or -1, reverse=True)

if args.json:
    result = {
        "matched": matched,
        "unstated": unstated,
    }
    print(json.dumps(result, indent=2))
    raise SystemExit

if args.markdown:
    print("| Product | Stars | Target | OS | Interface | Sees | Phone | Pipeline | Task file | Approvals | Capability limit |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
for group, rows in (("matched", matched), ("README does not say", unstated)):
    if not rows:
        continue
    if not args.markdown:
        print(f"== {group} ({len(rows)})")
    for project in rows:
        stars = "hosted" if project["stars"] is None else (str(project["stars"]) if project["stars"] < 1000 else f"{project['stars'] / 1000:.1f}k")
        phone = {True: "yes: " + ", ".join(project["phone_channels"]), False: "no", None: "not stated"}[project["phone_control"]]
        approvals = {True: "yes", False: "no", None: "not stated"}[project["approvals"]]
        name = project["id"] + (" (archived)" if project["archived"] else "")
        if args.markdown:
            print(f"| [{name}]({project['url']}) | {stars} | {', '.join(project['target'])} | {', '.join(project['os'])} | {', '.join(project['interface'])} | {project['sees'] or 'not stated'} | {phone} | {', '.join(project['pipeline']) or 'no'} | {', '.join(project['task_file']) or 'no'} | {approvals} | {project['limits']} |")
        else:
            missing = ("  [not stated: " + ", ".join(project["unstated"]) + "]") if project.get("unstated") else ""
            print(f"{stars:>7}  {name}{missing}")
            print(f"         {project['summary']}")
            print(f"         os: {', '.join(project['os'])} | via: {', '.join(project['interface'])} | phone: {phone} | pipeline: {', '.join(project['pipeline']) or 'no'} | task file: {', '.join(project['task_file']) or 'no'}")
            print(f"         limit: {project['limits']}")
