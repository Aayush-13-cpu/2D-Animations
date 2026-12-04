#!/usr/bin/env python3
"""One command: make the next 2D videos for all three channels, entirely on GitHub's runners (nothing renders here).

For each channel (Jesus, Osho, Lore legends) it picks the next long video and the next Short not made yet: first any custom
script written in this repo (videos/<id>/source.json with "custom": true and that channel), then library order as in
the content repos, starts one "3 - Make Video" run per pick (fetch script -> Kokoro narration -> render), waits,
publishes the finished MP4s as the GitHub release videos-<date> (nothing is downloaded), and records them in
generated.txt.

  ./generate.py                    1 long + 1 Short per channel (3 long videos, 3 Shorts)
  ./generate.py --long 2 --shorts 3
  ./generate.py --status           what has been made and what is next
  ./generate.py --dry-run          show the picks, start nothing
  ./generate.py --no-wait          start the runs and exit (release later with workflow 4)

Needs git and the GitHub CLI (gh) logged in with push access to this repo. Python standard library only.
A failed run is not recorded, so running the command again retries the same pick.
"""
import argparse
import datetime
import glob
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "engine"))
from fetch_source import library  # noqa: E402

CHANNELS = {"jesus": "Aayush-13-cpu/life-of-jesus-video", "osho": "Aayush-13-cpu/osho-video",
            "lore": "Aayush-13-cpu/lore-engine"}  # lore: only its legend (Flow-drawn) videos; comics stay in lore-engine
STATE = os.path.join(ROOT, "generated.txt")  # "<channel> <long|short> <id> <date>"
WORKFLOW = "3_make_video.yml"
RELEASE = "4_release_videos.yml"  # publishes the finished videos as the GitHub release videos-<date>


def sh(*cmd, out=False):
    r = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd)}\n{(r.stderr or r.stdout).strip()}")
    return r.stdout.strip() if out else ""


def made():
    if not os.path.exists(STATE):
        return set()
    return {tuple(line.split()[:3]) for line in open(STATE, encoding="utf-8") if line.strip() and not line.startswith("#")}


def folder(kind, vid):
    return vid if kind == "long" else f"short-{vid}"


def custom(channel):
    """Long videos scripted here rather than in the content repo (rendered with source=local), in "order"."""
    found = []
    for path in glob.glob(os.path.join(ROOT, "videos", "*", "source.json")):
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        if d.get("custom") and d.get("channel") == CHANNELS[channel]:
            found.append((d.get("order", 0), d["id"]))
    return [vid for _, vid in sorted(found)]


def queue(channel, repo):
    lib = library(repo)
    return {"long": [("local", v) for v in custom(channel)] + [(repo, v) for v in lib["long"]], "short": [(repo, v) for v in lib["short"]]}


def picks(n_long, n_short):
    done, out = made(), []
    for channel, repo in CHANNELS.items():
        q = queue(channel, repo)
        for kind, n in (("long", n_long), ("short", n_short)):
            out += [(channel, src, kind, vid) for src, vid in [e for e in q[kind] if (channel, kind, e[1]) not in done][:n]]
    return out


def status():
    done = made()
    for channel, repo in CHANNELS.items():
        q = queue(channel, repo)
        for kind in ("long", "short"):
            left = [v for _, v in q[kind] if (channel, kind, v) not in done]
            print(f"{channel} {kind}: {len(q[kind]) - len(left)} made, {len(left)} left" + (f"; next: {', '.join(left[:3])}" if left else ""))


def start(pick, since):
    channel, repo, kind, vid = pick
    name = folder(kind, vid)
    sh("gh", "workflow", "run", WORKFLOW, "--ref", "main", "-f", f"video={name}", "-f", f"source={repo}", "-f", f"kind={kind}")
    title = f"make {kind} {name}"
    for _ in range(40):  # the run appears a few seconds after dispatch
        time.sleep(3)
        runs = json.loads(sh("gh", "run", "list", "--workflow", WORKFLOW, "--limit", "30",
                             "--json", "databaseId,displayTitle,createdAt", out=True))
        hit = [r for r in runs if r["displayTitle"] == title and r["createdAt"] >= since]
        if hit:
            return hit[0]["databaseId"]
    sys.exit(f"started {title} but could not find its run")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--long", type=int, default=1, help="long videos per channel (default 1)")
    ap.add_argument("--shorts", type=int, default=1, help="Shorts per channel (default 1)")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-wait", action="store_true")
    a = ap.parse_args()
    if a.status:
        return status()
    chosen = picks(a.long, a.shorts)
    if not chosen:
        return print("Everything in both libraries has been made.")
    for channel, _, kind, vid in chosen:
        print(f"  {channel:5} {kind:5} {vid}")
    if a.dry_run:
        return
    since = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    runs = {start(p, since): p for p in chosen}
    repo = sh("gh", "repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner", out=True)
    print(f"Started {len(runs)} runs: https://github.com/{repo}/actions/workflows/{WORKFLOW}")
    if a.no_wait:
        return
    pending, results, retried = dict(runs), {}, set()
    while pending:
        time.sleep(30)
        for rid in list(pending):
            r = json.loads(sh("gh", "run", "view", str(rid), "--json", "status,conclusion", out=True))
            if r["status"] == "completed" and r["conclusion"] != "success" and rid not in retried:
                retried.add(rid)  # runner flakes (a stuck chunk, a network blip): re-run the failed jobs once
                print(f"  {r['conclusion']:9} {pending[rid][0]} {pending[rid][2]} {pending[rid][3]}: re-running failed jobs")
                sh("gh", "run", "rerun", str(rid), "--failed")
                continue
            if r["status"] == "completed":
                results[rid] = r["conclusion"]
                ch, _, kind, vid = pending.pop(rid)
                print(f"  {r['conclusion']:9} {ch} {kind} {vid}")
        if pending:
            print(f"  ... {len(pending)} still running ({datetime.datetime.now():%H:%M})")
    day = datetime.date.today().isoformat()
    done = [(rid, p) for rid, p in runs.items() if results[rid] == "success"]
    finished = [f"{channel} {kind} {vid} {day}" for _, (channel, _, kind, vid) in done]
    if done:  # publish on GitHub (a release keeps them; artifacts expire in a day): nothing is downloaded here
        tag = f"videos-{day}"
        since = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        sh("gh", "workflow", "run", RELEASE, "--ref", "main", "-f", f"tag={tag}", "-f", "videos=" + " ".join(
            f"{rid}:{folder(kind, vid)}:{channel}-{kind}-{vid}" for rid, (channel, _, kind, vid) in done))
        rid = None
        for _ in range(40):
            time.sleep(3)
            hit = json.loads(sh("gh", "run", "list", "--workflow", RELEASE, "--limit", "5", "--json", "databaseId,createdAt", out=True))
            if (rid := next((r["databaseId"] for r in hit if r["createdAt"] >= since), None)):
                break
        ok = rid and subprocess.run(["gh", "run", "watch", str(rid), "--exit-status"], cwd=ROOT, capture_output=True).returncode == 0
        print(f"  {'released' if ok else 'RELEASE FAILED (re-run workflow 4)'}: https://github.com/{repo}/releases/tag/{tag}")
    if finished:
        with open(STATE, "a", encoding="utf-8") as f:
            f.write("".join(line + "\n" for line in finished))
        sh("git", "add", "generated.txt")
        sh("git", "commit", "-q", "-m", f"Made {len(finished)} 2D videos")
        sh("git", "pull", "-q", "--rebase", "--autostash")
        sh("git", "push", "-q")
    failed = [runs[r] for r in runs if results[r] != "success"]
    for channel, _, kind, vid in failed:
        print(f"  FAILED {channel} {kind} {vid}: run ./generate.py again to retry")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main() or 0)
