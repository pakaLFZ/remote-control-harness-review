"""Refresh stars, last push, licence and archived flag of every GitHub project in db/projects.json (needs an authenticated gh)."""
import json
import subprocess
import time
from pathlib import Path

DB = Path(__file__).resolve().parent / "db" / "projects.json"
QUERY = '{stars: .stargazers_count, pushed: .pushed_at[0:10], license: (.license.spdx_id // "none"), archived: .archived}'

database = json.loads(DB.read_text())
for project in database["projects"]:
    if project["id"].startswith("api:"):
        continue
    reply = subprocess.run(["gh", "api", f"repos/{project['id']}", "--jq", QUERY], capture_output=True, text=True)
    if reply.returncode != 0:
        print(f"FAILED {project['id']}: {reply.stderr.strip()}")
        continue
    fresh = json.loads(reply.stdout)
    if fresh["stars"] != project["stars"] or fresh["archived"] != project["archived"]:
        print(f"{project['id']}: {project['stars']} -> {fresh['stars']} stars, archived {fresh['archived']}")
    project.update(fresh)
database["surveyed"] = time.strftime("%Y-%m-%d")
DB.write_text(json.dumps(database, indent=2) + "\n")
print(f"updated {DB}")
