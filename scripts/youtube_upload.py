"""Upload rendered episodes and Shorts to YouTube with the official YouTube Data API v3.

Run it yourself on your own machine after rendering. Nothing is uploaded unless you run `upload` and
type yes (or pass --yes). Setup, quota and scheduling are explained in docs/YOUTUBE-UPLOAD.md.

  python scripts/youtube_upload.py auth                                  sign in once (opens the browser)
  python scripts/youtube_upload.py plan   --course cpp --eps 1-5         what would upload, and when (no sign-in)
  python scripts/youtube_upload.py upload --course cpp --eps 1-5         upload, then add to playlist + thumbnail
  python scripts/youtube_upload.py rebuild-ledger --course cpp           rebuild the record from the channel

Metadata comes from the episode JSON (episodes*/epNNN.json). Renders come from out/<epId>/.
What is already uploaded is recorded in .youtube/ledger-<course>.json, so reruns skip it.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from yt import metadata as md
from yt.ledger import Ledger
from yt.schedule import Pattern, Scheduler, parse_iso, parse_local, parse_offset, to_rfc3339

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "youtube.json"
SECRETS_DIR = ROOT / ".youtube"
PUBLISH_MODES = ("scheduled", "private", "unlisted", "public")
YOUTUBE_UPLOADS_PER_DAY = 100
UNITS_PLAYLIST_ITEM = 50
UNITS_THUMBNAIL = 50


# ---------------------------------------------------------------- settings


def load_config(path: Path = CONFIG_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_eps(text: str | None, available: list[int]) -> list[int]:
    """'1-5,8' -> [1, 2, 3, 4, 5, 8]; None -> every episode of the course."""
    if not text:
        return available
    wanted: set[int] = set()
    for part in text.split(","):
        part = part.strip()
        if "-" in part:
            lo, hi = part.split("-", 1)
            wanted.update(range(int(lo), int(hi) + 1))
        elif part:
            wanted.add(int(part))
    return [ep for ep in available if ep in wanted]


# ---------------------------------------------------------------- planning


@dataclass
class Step:
    """What a run will do for one job."""

    job: md.Job
    action: str  # "upload", "finish" (uploaded, playlist or thumbnail missing), "done", "skip"
    note: str = ""
    publish_at: datetime | None = None


def needs_playlist(job: md.Job, course_cfg: dict) -> bool:
    if job.kind == "long":
        return bool(course_cfg.get("playlist"))
    return bool(course_cfg.get("shortsPlaylist"))


def missing_steps(job: md.Job, entry: dict, course_cfg: dict) -> list[str]:
    steps = []
    if needs_playlist(job, course_cfg) and not entry.get("playlistItemId"):
        steps.append("playlist")
    if job.thumbnail is not None and not entry.get("thumbnail") and not entry.get("thumbnailError"):
        steps.append("thumbnail")
    return steps


def plan(
    jobs: list[md.Job],
    ledger: Ledger,
    cfg: dict,
    course_cfg: dict,
    publish: str,
    limit: int,
    now: datetime,
    start_at: datetime | None,
    allow_shorts_before_long: bool = False,
) -> list[Step]:
    tz = parse_offset(cfg.get("utcOffset", "+05:30"))
    sched_cfg = cfg["schedule"]
    scheduler = Scheduler(
        patterns={
            "long": Pattern(sched_cfg["long"]["days"], [sched_cfg["long"]["time"]], tz),
            "short": Pattern(sched_cfg["short"]["days"], sched_cfg["short"]["times"], tz),
        },
        now=now,
        lead_minutes=int(sched_cfg.get("minLeadMinutes", 60)),
        start_at=start_at,
        last_scheduled={"long": ledger.last_scheduled("long"), "short": ledger.last_scheduled("short")},
    )
    steps: list[Step] = []
    new_uploads = 0
    # epId -> publish time of the episode's long video (None = live or unscheduled), from the record
    # first, then from long videos planned in this run.
    long_time: dict[str, datetime | None] = {}
    for job in jobs:
        long_entry = ledger.get(f"{job.ep_id}/long") or {}
        if long_entry.get("videoId"):
            long_time[job.ep_id] = parse_iso(long_entry["publishAt"]) if long_entry.get("publishAt") else None
    for job in jobs:
        entry = ledger.get(job.ledger_key) or {}
        if entry.get("videoId"):
            todo = missing_steps(job, entry, course_cfg)
            if todo:
                steps.append(Step(job, "finish", "add " + " + ".join(todo)))
            else:
                steps.append(Step(job, "done", entry["videoId"]))
            continue
        if job.problems:
            steps.append(Step(job, "skip", "; ".join(job.problems)))
            continue
        if job.kind == "short" and job.ep_id not in long_time and not allow_shorts_before_long:
            steps.append(Step(job, "skip", "waiting for its long video to be uploaded first"))
            continue
        if new_uploads >= limit:
            steps.append(Step(job, "skip", f"over this run's limit of {limit} uploads"))
            continue
        publish_at = None
        if publish == "scheduled":
            publish_at = scheduler.take(job.kind, long_time.get(job.ep_id) if job.kind == "short" else None)
        if job.kind == "long":
            long_time[job.ep_id] = publish_at
        steps.append(Step(job, "upload", "", publish_at))
        new_uploads += 1
    return steps


def quota_estimate(steps: list[Step], course_cfg: dict) -> tuple[int, int]:
    """(uploads, other units) for this run. Uploads have their own 100-per-day bucket."""
    uploads = sum(1 for s in steps if s.action == "upload")
    units = 3  # channel check + playlist lookup
    for s in steps:
        if s.action not in ("upload", "finish"):
            continue
        if needs_playlist(s.job, course_cfg):
            units += UNITS_PLAYLIST_ITEM
        if s.job.thumbnail is not None:
            units += UNITS_THUMBNAIL
    return uploads, units


def print_plan(steps: list[Step], tz_text: str, publish: str, course_cfg: dict) -> None:
    tz = parse_offset(tz_text)
    for s in steps:
        when = ""
        if s.action == "upload":
            when = s.publish_at.astimezone(tz).strftime("%a %d %b %Y %H:%M") if s.publish_at else publish
        file_name = s.job.file.name if s.job.file else "-"
        extra = f"  [{s.note}]" if s.note else ""
        print(f"{s.action:7} {s.job.label:10} {when:22} {file_name:28} {s.job.title}{extra}")
    uploads, units = quota_estimate(steps, course_cfg)
    counts = {a: sum(1 for s in steps if s.action == a) for a in ("upload", "finish", "done", "skip")}
    print(
        f"\n{counts['upload']} to upload, {counts['finish']} to finish, {counts['done']} already done, "
        f"{counts['skip']} skipped."
    )
    print(
        f"Quota for this run: {uploads} of {YOUTUBE_UPLOADS_PER_DAY} uploads per day, "
        f"about {units} of 10,000 other units per day."
    )


# ---------------------------------------------------------------- uploading


def video_body(job: md.Job, cfg: dict, publish: str, publish_at: datetime | None) -> dict:
    privacy = "private" if publish == "scheduled" else publish
    status: dict = {
        "privacyStatus": privacy,
        "selfDeclaredMadeForKids": bool(cfg.get("madeForKids", False)),
        "embeddable": True,
        "license": "youtube",
    }
    if publish_at is not None:
        status["publishAt"] = to_rfc3339(publish_at)
    if cfg.get("containsSyntheticMedia") is not None:
        status["containsSyntheticMedia"] = bool(cfg["containsSyntheticMedia"])
    lang = cfg.get("defaultLanguage", "en")
    return {
        "snippet": {
            "title": job.title,
            "description": job.description,
            "tags": job.tags,
            "categoryId": str(cfg.get("categoryId", "27")),
            "defaultLanguage": lang,
            "defaultAudioLanguage": lang,
        },
        "status": status,
    }


def ensure_playlist(api, ledger: Ledger, playlist_cfg: dict | None) -> str | None:
    if not playlist_cfg:
        return None
    title = playlist_cfg["title"]
    cached = ledger.playlist_id(title)
    if cached:
        return cached
    found = api.find_playlist(title)
    if not found:
        found = api.create_playlist(title, playlist_cfg.get("description", ""), playlist_cfg.get("privacy", "private"))
        print(f"Created playlist: {title}")
    ledger.set_playlist(title, found)
    return found


def run_steps(api, steps: list[Step], ledger: Ledger, cfg: dict, course_cfg: dict, publish: str) -> int:
    """Uploads and finishes jobs in order. Stops cleanly when quota or the channel's limit is reached."""
    from yt.api import ApiError, AuthError, QuotaExceeded, UploadLimit

    long_pl = ensure_playlist(api, ledger, course_cfg.get("playlist"))
    short_pl = ensure_playlist(api, ledger, course_cfg.get("shortsPlaylist"))
    done = failed = 0
    failed_longs: set[str] = set()
    for s in steps:
        if s.action not in ("upload", "finish"):
            continue
        job = s.job
        if s.action == "upload" and job.kind == "short" and job.ep_id in failed_longs:
            print(f"Skipping {job.label}: its long video failed to upload.")
            continue
        try:
            entry = ledger.get(job.ledger_key) or {}
            just_uploaded = False
            if s.action == "upload":
                if job.kind == "short":
                    long_entry = ledger.get(f"{job.ep_id}/long") or {}
                    if long_entry.get("videoId"):
                        job.description = md.with_long_link(
                            job.description, f"https://youtu.be/{long_entry['videoId']}"
                        )
                body = video_body(job, cfg, publish, s.publish_at)
                print(f"Uploading {job.label}: {job.file.name}")
                video_id = api.upload_video(
                    job.file,
                    body,
                    notify=bool(cfg.get("notifySubscribers", {}).get(job.kind, True)),
                    progress=lambda p: print(f"  {p * 100:5.1f}%", end="\r", flush=True),
                )
                print(f"  uploaded: https://youtu.be/{video_id}")
                entry = ledger.update(
                    job.ledger_key,
                    videoId=video_id,
                    title=job.title,
                    file=job.file.name,
                    bytes=job.file.stat().st_size,
                    uploadedAt=to_rfc3339(datetime.now(timezone.utc)),
                    privacy=body["status"]["privacyStatus"],
                    publishAt=body["status"].get("publishAt"),
                )
                just_uploaded = True
            playlist = long_pl if job.kind == "long" else short_pl
            if playlist and not entry.get("playlistItemId"):
                item = api.add_to_playlist(playlist, entry["videoId"])
                entry = ledger.update(job.ledger_key, playlistItemId=item, playlistId=playlist)
            if job.thumbnail is not None and not entry.get("thumbnail") and not entry.get("thumbnailError"):
                if job.kind == "short" and just_uploaded:
                    print("  Short thumbnail waits until YouTube finishes processing; the next run sets it.")
                else:
                    try:
                        api.set_thumbnail(entry["videoId"], job.thumbnail)
                        ledger.update(job.ledger_key, thumbnail=job.thumbnail.name)
                    except (QuotaExceeded, AuthError):
                        raise
                    except ApiError as err:
                        # Usually a channel that has not been phone-verified for custom thumbnails.
                        ledger.update(job.ledger_key, thumbnailError=f"{err.reason or err.status}: {err}")
                        print(f"  thumbnail not set ({err.reason or err.status}): {err}")
            done += 1
        except (QuotaExceeded, UploadLimit) as err:
            print(
                f"\nStopped: {err}\nThe daily limit resets at midnight Pacific time. Run the same command again then."
            )
            break
        except AuthError as err:
            print(f"\nStopped: {err}")
            return 2
        except ApiError as err:
            failed += 1
            if job.kind == "long" and s.action == "upload":
                failed_longs.add(job.ep_id)
            print(f"  failed: {err.reason or err.status} {err}")
    print(f"\n{done} finished, {failed} failed. Record: {ledger.path}")
    return 1 if failed else 0


# ---------------------------------------------------------------- rebuild


def rebuild_ledger(api, jobs: list[md.Job], ledger: Ledger) -> int:
    """Matches the channel's videos to jobs by exact title and records them."""
    by_title: dict[str, dict] = {}
    for video in api.list_uploads():
        by_title.setdefault(video["title"], video)
    found = 0
    for job in jobs:
        video = by_title.get(job.title)
        if not video or (ledger.get(job.ledger_key) or {}).get("videoId"):
            continue
        ledger.update(
            job.ledger_key,
            videoId=video["id"],
            title=job.title,
            privacy=video["privacyStatus"],
            publishAt=video.get("publishAt"),
            playlistItemId="assumed (rebuilt)",
            thumbnail="assumed (rebuilt)" if job.thumbnail else None,
            rebuilt=True,
        )
        found += 1
    print(f"Matched {found} videos by title. Check playlists in YouTube Studio for rebuilt entries.")
    return 0


# ---------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["auth", "plan", "upload", "rebuild-ledger"])
    ap.add_argument("--course", choices=sorted(md.COURSE_FOLDERS), default="c")
    ap.add_argument("--eps", help="episodes, e.g. 1-5,8 (default: all)")
    ap.add_argument("--kind", choices=["all", "long", "shorts"], default="all")
    ap.add_argument("--publish", choices=PUBLISH_MODES, help="default from config/youtube.json")
    ap.add_argument("--start", help='first publish slot in channel time, "YYYY-MM-DD HH:MM"')
    ap.add_argument("--limit", type=int, help="most new uploads this run (default from config)")
    ap.add_argument("--out", help="render folder (default from config, usually out/)")
    ap.add_argument("--allow-shorts-before-long", action="store_true")
    ap.add_argument("--yes", action="store_true", help="skip the typed confirmation")
    a = ap.parse_args(argv)

    cfg = load_config()
    if a.command == "auth":
        from yt.api import YouTube, authorize

        creds = authorize(SECRETS_DIR, interactive=True)
        print(f"Signed in. Channel: {YouTube(creds).channel_title() or '(no channel found)'}")
        return 0

    course_cfg = cfg["courses"][a.course]
    out_dir = Path(a.out) if a.out else ROOT / cfg.get("outDir", "out")
    ledger = Ledger(SECRETS_DIR / f"ledger-{a.course}.json")
    publish = a.publish or cfg.get("publish", "scheduled")
    limit = min(a.limit or int(cfg.get("maxUploadsPerRun", 20)), YOUTUBE_UPLOADS_PER_DAY)
    tz = parse_offset(cfg.get("utcOffset", "+05:30"))
    start_text = a.start or course_cfg.get("startAt")
    start_at = parse_local(start_text, tz) if start_text else None

    eps = parse_eps(a.eps, md.episode_numbers(ROOT, a.course))
    long_urls = {
        ep: f"https://youtu.be/{e['videoId']}"
        for ep in eps
        if (e := ledger.get(f"{md.ep_id(a.course, ep)}/long")) and e.get("videoId")
    }
    jobs: list[md.Job] = []
    for ep in eps:
        jobs += md.jobs_for_episode(
            ROOT,
            a.course,
            ep,
            out_dir,
            cfg.get("longFilePreference", ["4k", "1080"]),
            cfg.get("shortsFooter", ""),
            long_urls,
        )
    from_upload = sorted({j.ep for j in jobs if j.origin == "upload.json"})
    if from_upload:
        print(f"Using upload.json for {len(from_upload)} episode(s); episode JSON for the rest.\n")

    if a.command == "rebuild-ledger":
        from yt.api import YouTube, authorize

        return rebuild_ledger(YouTube(authorize(SECRETS_DIR, interactive=False)), jobs, ledger)

    if a.kind != "all":
        wanted = "long" if a.kind == "long" else "short"
        jobs = [j for j in jobs if j.kind == wanted]
    steps = plan(
        jobs,
        ledger,
        cfg,
        course_cfg,
        publish,
        limit,
        datetime.now(timezone.utc),
        start_at,
        a.allow_shorts_before_long,
    )
    print_plan(steps, cfg.get("utcOffset", "+05:30"), publish, course_cfg)
    if a.command == "plan":
        return 0

    work = [s for s in steps if s.action in ("upload", "finish")]
    if not work:
        print("Nothing to do.")
        return 0
    from yt.api import YouTube, authorize

    api = YouTube(authorize(SECRETS_DIR, interactive=False))
    channel = api.channel_title()
    if not a.yes:
        live = " They go PUBLIC straight away." if publish == "public" else ""
        answer = input(f"\nUpload/finish {len(work)} videos on the channel '{channel}'?{live} Type yes: ")
        if answer.strip().lower() != "yes":
            print("Nothing uploaded.")
            return 0
    return run_steps(api, steps, ledger, cfg, course_cfg, publish)


if __name__ == "__main__":
    raise SystemExit(main())
