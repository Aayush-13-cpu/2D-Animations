#!/usr/bin/env python3
"""One command: make the next 2D videos, entirely on GitHub's runners (nothing renders here).

Every video is a script in this repo, <genre>/videos/<id>/script.json (format: schemas/script_schema.py), one folder per
genre: gospel/ (channel jesus), zen/ (osho), lore/ (lore), each with reference/ (the video it aims at). For each channel it picks the next scripts not made yet, in their "order", validates them, starts one
"3 - Make Video" run per pick (Kokoro narration -> render), waits, publishes the finished MP4s as the GitHub release
videos-<date> (nothing is downloaded) and records them in generated.txt.

  ./generate.py                    the next video of each channel (3 videos)
  ./generate.py --per-channel 5    up to 5 per channel
  ./generate.py --genre zen        only one genre (gospel, zen or lore)
  ./generate.py --status           what has been made and what is next
  ./generate.py --dry-run          show the picks, start nothing
  ./generate.py --no-wait          start the runs and exit (release later with workflow 4)

Needs git and the GitHub CLI (gh) logged in with push access to this repo. Python standard library (pydantic, if
installed, checks the scripts first). A failed run is not recorded, so running the command again retries the same pick.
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
sys.path.insert(0, os.path.join(ROOT, "schemas"))
GENRE = {"jesus": "gospel", "osho": "zen", "lore": "lore"}  # channel -> its genre folder
CHANNELS = tuple(GENRE)
STATE = os.path.join(ROOT, "generated.txt")  # "<channel> long <id> <date>"
WORKFLOW = "3_make_video.yml"
RELEASE = "4_release_videos.yml"  # publishes the finished videos as the GitHub release videos-<date>


def sh(*cmd, out=False):
    r = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd)}\n{(r.stderr or r.stdout).strip()}")
    return r.stdout.strip() if out else ""


def branch():  # the runs use this checkout's branch: the engine and scripts they render are the ones here
    return sh("git", "rev-parse", "--abbrev-ref", "HEAD", out=True)


def made():
    if not os.path.exists(STATE):
        return set()
    return {line.split()[2] for line in open(STATE, encoding="utf-8") if line.strip() and not line.startswith("#")}


def queue(channel):
    """The channel's scripts, in order."""
    found = []
    for path in glob.glob(os.path.join(ROOT, GENRE[channel], "videos", "*", "script.json")):
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        if d.get("channel") == channel:
            found.append((d.get("order", 0), d["id"]))
    return [vid for _, vid in sorted(found)]


def picks(n, channels=CHANNELS):
    done = made()
    return [(ch, vid) for ch in channels for vid in [v for v in queue(ch) if v not in done][:n]]


def status():
    done = made()
    for ch in CHANNELS:
        q = queue(ch)
        left = [v for v in q if v not in done]
        print(f"{ch}: {len(q) - len(left)} made, {len(left)} left" + (f"; next: {', '.join(left[:5])}" if left else ""))


def start(pick, since):
    _, vid = pick
    sh("gh", "workflow", "run", WORKFLOW, "--ref", branch(), "-f", f"video={vid}")
    title = f"make {vid}"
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
    ap.add_argument("--per-channel", type=int, default=1, help="videos per channel (default 1)")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-wait", action="store_true")
    ap.add_argument("--genre", choices=sorted(set(GENRE.values())), help="only this genre's channel")
    a = ap.parse_args()
    if a.status:
        return status()
    chosen = picks(a.per_channel, [c for c in CHANNELS if a.genre in (None, GENRE[c])])
    if not chosen:
        return print("Every script has been made.")
    for channel, vid in chosen:
        print(f"  {channel:5} {vid}")
    try:  # validate before spending runner minutes (workflow 1 validates again on the runner)
        import script_schema
        bad = [v for _, v in chosen if script_schema.main([v])]
        if bad:
            return print(f"fix these scripts first: {', '.join(bad)}") or 1
    except ImportError:
        print("  (pydantic not installed here: the scripts are validated on the runner)")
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
                print(f"  {r['conclusion']:9} {pending[rid][0]} {pending[rid][1]}: re-running failed jobs")
                sh("gh", "run", "rerun", str(rid), "--failed")
                continue
            if r["status"] == "completed":
                results[rid] = r["conclusion"]
                ch, vid = pending.pop(rid)
                print(f"  {r['conclusion']:9} {ch} {vid}")
        if pending:
            print(f"  ... {len(pending)} still running ({datetime.datetime.now():%H:%M})")
    day = datetime.date.today().isoformat()
    done = [(rid, p) for rid, p in runs.items() if results[rid] == "success"]
    finished = [f"{channel} long {vid} {day}" for _, (channel, vid) in done]
    if done:  # publish on GitHub (a release keeps them; artifacts expire in a day): nothing is downloaded here
        tag = f"videos-{day}"
        since = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        sh("gh", "workflow", "run", RELEASE, "--ref", branch(), "-f", f"tag={tag}", "-f", "videos=" + " ".join(
            f"{rid}:{vid}:{channel}-{vid}" for rid, (channel, vid) in done))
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
    for channel, vid in failed:
        print(f"  FAILED {channel} {vid}: run ./generate.py again to retry")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main() or 0)
