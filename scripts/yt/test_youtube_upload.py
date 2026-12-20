"""Quick checks for the YouTube uploader. No network, no Google libraries, no renders.

Run:  python -m unittest discover -s scripts/yt -t scripts
"""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import youtube_upload as yu

from yt import metadata as md
from yt.api import ApiError, QuotaExceeded
from yt.ledger import Ledger
from yt.schedule import Pattern, parse_iso, parse_offset

ROOT = Path(__file__).resolve().parents[2]
IST = parse_offset("+05:30")
NOW = datetime(2027, 1, 4, 9, 0, tzinfo=IST)  # a Monday morning


def fake_out(tmp: Path, course: str, ep: int, shorts: int = 5, thumb: bool = True) -> Path:
    eid = md.ep_id(course, ep)
    folder = tmp / eid
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{eid}-4k.mp4").write_bytes(b"x")
    for i in range(1, shorts + 1):
        (folder / f"{eid}-S{i}.mp4").write_bytes(b"x")
    if thumb:
        (folder / f"{eid}-thumb.png").write_bytes(b"x")
    return tmp


class FakeApi:
    def __init__(self, quota_after: int | None = None, thumb_error: bool = False) -> None:
        self.uploads: list[dict] = []
        self.playlist_items: list[tuple[str, str]] = []
        self.thumbs: list[str] = []
        self.quota_after = quota_after
        self.thumb_error = thumb_error

    def channel_title(self) -> str:
        return "Koding Konkani"

    def upload_video(self, path, body, notify, progress=None):
        if self.quota_after is not None and len(self.uploads) >= self.quota_after:
            raise QuotaExceeded("quota", "quotaExceeded", 403)
        self.uploads.append({"file": path.name, "body": body, "notify": notify})
        return f"vid{len(self.uploads)}"

    def find_playlist(self, title):
        return None

    def create_playlist(self, title, description, privacy):
        return "PL1"

    def add_to_playlist(self, playlist_id, video_id):
        self.playlist_items.append((playlist_id, video_id))
        return f"item-{video_id}"

    def set_thumbnail(self, video_id, path):
        if self.thumb_error:
            raise ApiError("channel not verified", "forbidden", 403)
        self.thumbs.append(video_id)

    def list_uploads(self):
        return [{"id": "old1", "title": t, "privacyStatus": "public", "publishAt": None} for t in self.titles]


class MetadataTests(unittest.TestCase):
    def test_long_description_has_chapters_on_own_lines(self) -> None:
        ep = md.load_episode(ROOT, "cpp", 1)
        assert ep is not None
        text = md.long_description(ep["youtube"])
        lines = text.splitlines()
        self.assertFalse(lines[0].startswith("0:00"))
        self.assertIn("0:00 Intro", lines)
        self.assertTrue(text.endswith(md.SIGN))
        self.assertNotIn(" · ", text)

    def test_description_that_already_has_line_breaks(self) -> None:
        yt = {"description": "Intro here.\n\n0:00 Intro\n0:15 Next", "chapters": [{"t": "0:00", "label": "Intro"}]}
        self.assertEqual(md.long_description(yt), f"Intro here.\n\n0:00 Intro\n\n{md.SIGN}")

    def test_tags_fit_and_dedupe(self) -> None:
        tags = md.fit_tags(["C++", "c++", "#cpp", "a,b"] + [f"tag number {i}" for i in range(80)])
        self.assertEqual(tags[:3], ["C++", "cpp", "a b"])
        self.assertLessEqual(md.tags_length(tags), md.TAGS_MAX_CHARS)

    def test_short_title_pattern(self) -> None:
        title = md.short_title({"title": "A crab will teach you C"}, "A Crab Will Teach You C | C Programming EP 01")
        self.assertEqual(title, "A crab will teach you C | C Programming EP 01 #Shorts")
        long = md.short_title({"title": "x" * 120}, "T | C Programming EP 01")
        self.assertLessEqual(len(long), md.TITLE_MAX)

    def test_every_real_episode_passes_youtube_limits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for course in md.COURSE_FOLDERS:
                for ep in md.episode_numbers(ROOT, course):
                    episode = md.load_episode(ROOT, course, ep)
                    for job in md.build_jobs(episode, course, Path(tmp), ["4k"], "footer"):
                        problems = [p for p in job.problems if p != "render not found"]
                        self.assertEqual(problems, [], f"{course} {job.label}")
                        self.assertLessEqual(len(job.title), md.TITLE_MAX)
                        self.assertLessEqual(md.tags_length(job.tags), md.TAGS_MAX_CHARS)
                        self.assertNotIn("<", job.title + job.description)


class ScheduleTests(unittest.TestCase):
    def test_next_slot(self) -> None:
        p = Pattern(["Mon", "Wed", "Fri"], ["18:00"], IST)
        first = p.next_after(NOW)
        self.assertEqual((first.weekday(), first.hour), (0, 18))
        self.assertEqual(p.next_after(first).weekday(), 2)
        with self.assertRaises(ValueError):
            Pattern(["Funday"], ["18:00"], IST)


class _Workspace(unittest.TestCase):
    """Temp folder, the real config and an empty ledger."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.cfg = yu.load_config()
        self.course_cfg = self.cfg["courses"]["cpp"]
        self.ledger = Ledger(self.dir / "ledger-cpp.json")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def jobs(self, eps: list[int]) -> list[md.Job]:
        out = self.dir / "out"
        for ep in eps:
            fake_out(out, "cpp", ep)
        urls = {
            ep: f"https://youtu.be/{e['videoId']}"
            for ep in eps
            if (e := self.ledger.get(f"{md.ep_id('cpp', ep)}/long"))
        }
        result = []
        for ep in eps:
            result += md.build_jobs(md.load_episode(ROOT, "cpp", ep), "cpp", out, ["4k", "1080"], "footer", urls)
        return result

    def plan(self, eps: list[int], limit: int = 20, now: datetime = NOW, publish: str = "scheduled"):
        return yu.plan(self.jobs(eps), self.ledger, self.cfg, self.course_cfg, publish, limit, now, None)


class PlanAndRunTests(_Workspace):
    def test_schedule_puts_shorts_after_their_long(self) -> None:
        steps = self.plan([1, 2])
        uploads = [s for s in steps if s.action == "upload"]
        self.assertEqual(len(uploads), 12)
        long1, long2 = uploads[0], uploads[6]
        self.assertEqual(long1.publish_at, datetime(2027, 1, 4, 18, 0, tzinfo=IST))
        self.assertEqual(long2.publish_at, datetime(2027, 1, 6, 18, 0, tzinfo=IST))
        for s in uploads[1:6]:
            self.assertGreater(s.publish_at, long1.publish_at)
        self.assertEqual(uploads[1].publish_at, datetime(2027, 1, 4, 20, 0, tzinfo=IST))
        for s in uploads[7:]:
            self.assertGreater(s.publish_at, long2.publish_at)

    def test_limit_holds_back_shorts_of_a_long_not_uploaded(self) -> None:
        steps = self.plan([1, 2], limit=6)
        self.assertEqual(sum(s.action == "upload" for s in steps), 6)
        held = [s for s in steps if s.job.ep == 2]
        self.assertEqual(held[0].note, "over this run's limit of 6 uploads")
        self.assertTrue(all("waiting" in s.note for s in held[1:]))

    def test_run_records_and_rerun_skips(self) -> None:
        api = FakeApi()
        steps = self.plan([1])
        self.assertEqual(yu.run_steps(api, steps, self.ledger, self.cfg, self.course_cfg, "scheduled"), 0)
        self.assertEqual(len(api.uploads), 6)
        first = api.uploads[0]["body"]
        self.assertEqual(first["status"]["privacyStatus"], "private")
        self.assertEqual(first["status"]["publishAt"], "2027-01-04T12:30:00Z")
        self.assertFalse(first["status"]["selfDeclaredMadeForKids"])
        self.assertNotIn("containsSyntheticMedia", first["status"])
        self.assertIn("https://youtu.be/vid1", api.uploads[1]["body"]["snippet"]["description"])
        self.assertFalse(api.uploads[1]["notify"])
        self.assertEqual(api.playlist_items, [("PL1", "vid1")])  # Shorts playlist is off by default
        self.assertEqual(api.thumbs, ["vid1"])
        again = self.plan([1])
        self.assertTrue(all(s.action == "done" for s in again))
        # The next batch continues after the last scheduled slot.
        nxt = [s for s in self.plan([1, 2]) if s.action == "upload"]
        self.assertEqual(nxt[0].publish_at, datetime(2027, 1, 6, 18, 0, tzinfo=IST))
        self.assertGreater(nxt[1].publish_at, parse_iso(self.ledger.get("cpp-ep001/S5")["publishAt"]))

    def test_quota_stop_then_resume(self) -> None:
        api = FakeApi(quota_after=3)
        yu.run_steps(api, self.plan([1]), self.ledger, self.cfg, self.course_cfg, "scheduled")
        self.assertEqual(len(api.uploads), 3)
        steps = self.plan([1], now=NOW + timedelta(days=1))
        self.assertEqual([s.action for s in steps], ["done", "done", "done", "upload", "upload", "upload"])

    def test_thumbnail_error_is_recorded_not_fatal(self) -> None:
        api = FakeApi(thumb_error=True)
        code = yu.run_steps(api, self.plan([1], limit=1), self.ledger, self.cfg, self.course_cfg, "scheduled")
        self.assertEqual(code, 0)
        self.assertIn("thumbnailError", self.ledger.get("cpp-ep001/long"))
        self.assertEqual(self.plan([1])[0].action, "done")

    def test_unlisted_has_no_publish_time(self) -> None:
        steps = self.plan([1], publish="unlisted")
        body = yu.video_body(steps[0].job, self.cfg, "unlisted", steps[0].publish_at)
        self.assertEqual(body["status"]["privacyStatus"], "unlisted")
        self.assertNotIn("publishAt", body["status"])

    def test_missing_render_is_skipped(self) -> None:
        out = self.dir / "empty"
        jobs = md.build_jobs(md.load_episode(ROOT, "cpp", 3), "cpp", out, ["4k"], "")
        steps = yu.plan(jobs, self.ledger, self.cfg, self.course_cfg, "scheduled", 20, NOW, None)
        self.assertEqual(steps[0].action, "skip")
        self.assertIn("render not found", steps[0].note)

    def test_rebuild_ledger_matches_titles(self) -> None:
        jobs = self.jobs([1])
        api = FakeApi()
        api.titles = [jobs[0].title]
        yu.rebuild_ledger(api, jobs, self.ledger)
        self.assertEqual(self.ledger.get("cpp-ep001/long")["videoId"], "old1")
        self.assertIsNone(self.ledger.get("cpp-ep001/S1"))

    def test_ledger_survives_reload(self) -> None:
        self.ledger.update("cpp-ep001/long", videoId="v", publishAt="2027-01-04T12:30:00Z")
        again = Ledger(self.ledger.path)
        self.assertEqual(again.last_scheduled("long"), datetime(2027, 1, 4, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(json.loads(self.ledger.path.read_text())["version"], 1)


def write_upload_json(out: Path, ep: int, status: str = "ready", **extra: object) -> dict:
    """An upload.json in the publish kit's format (docs/cpp-bible/PUBLISH.md, schemaVersion 1)."""
    eid = md.ep_id("cpp", ep)
    fake_out(out, "cpp", ep)
    title = f"Kit title with ‹‹ EP {ep:02d} | C++ Programming EP {ep:02d}"
    upload = {
        "schemaVersion": 1,
        "course": "cpp",
        "ep": ep,
        "episodeId": eid,
        "status": status,
        "problems": [],
        "missing": [] if status == "ready" else ["real narration (chapter times are still the planned ones)"],
        "notes": [],
        "chaptersFinal": status == "ready",
        "long": {
            "file": f"out/{eid}/{eid}-1080.mp4",
            "thumbnail": f"out/{eid}/{eid}-thumb.png",
            "title": title,
            "description": "Intro.\n\n0:00 Intro\n0:21 Real chapter\n\nKeep coding, says Xecxec!\n\n#cpp #kodingkonkani",
            "tags": ["c++", "koding konkani"],
            "chapters": [{"t": "0:00", "seconds": 0, "label": "Intro"}],
            "durationSec": 452.4,
        },
        "shorts": [
            {
                "id": f"S{i}",
                "file": f"out/{eid}/{eid}-S{i}.mp4",
                "exists": True,
                "title": f"Pun and challenge: Kit {i} | C++ EP {ep:02d}",
                "description": f"Caption.\n\nFull video: EP {ep:02d}, {title}\n\nKeep coding, says Xecxec!\n\n#cpp #shorts",
                "tags": ["cpp", "shorts"],
                "lengthSec": 30,
                "linksToLongVideo": True,
            }
            for i in range(1, 6)
        ],
    }
    upload.update(extra)
    # The kit names the 1080 file; fake_out made a 4k one, so add the 1080 file too.
    (out / eid / f"{eid}-1080.mp4").write_bytes(b"x")
    (out / eid / "upload.json").write_text(json.dumps(upload), encoding="utf-8")
    return upload


class UploadFileTests(_Workspace):
    def test_upload_json_wins_over_episode_json(self) -> None:
        out = self.dir / "out"
        write_upload_json(out, 1)
        jobs = md.jobs_for_episode(ROOT, "cpp", 1, out, ["4k"], "footer")
        self.assertTrue(all(j.origin == "upload.json" for j in jobs))
        self.assertEqual(jobs[0].title, "Kit title with ‹‹ EP 01 | C++ Programming EP 01")
        self.assertEqual(jobs[0].file.name, "cpp-ep001-1080.mp4")  # the file the kit named
        self.assertIn("0:21 Real chapter", jobs[0].description)
        self.assertEqual(jobs[1].title, "Pun and challenge: Kit 1 | C++ EP 01")
        self.assertEqual([j.problems for j in jobs], [[]] * 6)

    def test_not_ready_upload_json_blocks_the_episode(self) -> None:
        out = self.dir / "out"
        write_upload_json(out, 2, status="incomplete")
        jobs = md.jobs_for_episode(ROOT, "cpp", 2, out, ["4k"], "")
        steps = yu.plan(jobs, self.ledger, self.cfg, self.course_cfg, "scheduled", 20, NOW, None)
        self.assertTrue(all(s.action == "skip" for s in steps))
        self.assertIn("upload.json says incomplete: missing real narration", steps[0].note)

    def test_wrong_schema_blocks(self) -> None:
        out = self.dir / "out"
        write_upload_json(out, 3, schemaVersion=2)
        jobs = md.jobs_for_episode(ROOT, "cpp", 3, out, ["4k"], "")
        self.assertIn("schemaVersion 2", jobs[0].problems[0])

    def test_short_links_to_uploaded_long(self) -> None:
        out = self.dir / "out"
        write_upload_json(out, 1)
        jobs = md.jobs_for_episode(ROOT, "cpp", 1, out, ["4k"], "")
        steps = yu.plan(jobs, self.ledger, self.cfg, self.course_cfg, "scheduled", 20, NOW, None)
        api = FakeApi()
        yu.run_steps(api, steps, self.ledger, self.cfg, self.course_cfg, "scheduled")
        short_desc = api.uploads[1]["body"]["snippet"]["description"]
        self.assertIn("Full video: https://youtu.be/vid1", short_desc)
        self.assertNotIn("Full video: EP 01", short_desc)
        self.assertEqual(api.uploads[0]["body"]["snippet"]["title"], jobs[0].title)

    def test_falls_back_to_episode_json(self) -> None:
        jobs = md.jobs_for_episode(ROOT, "cpp", 4, self.dir / "none", ["4k"], "")
        self.assertTrue(jobs and all(j.origin == "episode JSON" for j in jobs))


class ParseTests(unittest.TestCase):
    def test_parse_eps(self) -> None:
        self.assertEqual(yu.parse_eps("1-3,5,9", list(range(1, 8))), [1, 2, 3, 5])
        self.assertEqual(yu.parse_eps(None, [1, 2]), [1, 2])


if __name__ == "__main__":
    unittest.main()
