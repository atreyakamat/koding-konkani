"""Turns an episode's metadata into YouTube upload jobs. Nothing here talks to the network.

Two sources, in this order:
1. out/<epId>/upload.json, written by the course's publish kit (scripts/publish_kit.mts for C++,
   format in docs/cpp-bible/PUBLISH.md). It has YouTube-safe titles, unique Short titles and chapter
   times from the real narration, so when it exists it is used as is, and its status must be "ready".
2. Otherwise the episode JSON (episodes*/epNNN.json): its `youtube` block for the long video and its
   `shorts` list for the Shorts. The long description is built like scripts/publish_pack.py: intro,
   chapters on their own lines, sign-off. Chapter times there are the planned ones.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

SIGN = "Keep coding, says Xecxec!"

# Same folders as scripts/lib/course.mts (only courses that have episodes today are listed).
COURSE_FOLDERS = {"c": "episodes", "cpp": "episodes-cpp", "python": "episodes-python"}

TITLE_MAX = 100
DESCRIPTION_MAX_BYTES = 5000
TAGS_MAX_CHARS = 500
SHORT_MAX_SEC = 180

_FIRST_CHAPTER = re.compile(r"\s+0:00\s")


@dataclass
class Job:
    """One video to upload: an episode's long video (key "long") or one Short (key "S1".."S5")."""

    course: str
    ep: int
    ep_id: str
    key: str
    title: str
    description: str
    tags: list[str]
    file: Path | None
    thumbnail: Path | None = None
    length_sec: int = 0
    problems: list[str] = field(default_factory=list)
    # Where the metadata came from: "upload.json" or "episode JSON".
    origin: str = "episode JSON"

    @property
    def kind(self) -> str:
        return "long" if self.key == "long" else "short"

    @property
    def ledger_key(self) -> str:
        return f"{self.ep_id}/{self.key}"

    @property
    def label(self) -> str:
        return f"EP {self.ep:02d} {'long' if self.key == 'long' else self.key}"


def ep_id(course: str, ep: int) -> str:
    """Folder name used for narration and renders: ep005 for C, cpp-ep005, python-ep005 (src/lib/episode.ts)."""
    return f"{'' if course == 'c' else course + '-'}ep{ep:03d}"


def clean_text(text: str) -> str:
    """YouTube rejects < and > in titles and descriptions."""
    return text.replace("<", "‹").replace(">", "›").strip()


def tags_length(tags: list[str]) -> int:
    """YouTube's count: commas between tags, and a tag with a space counts its two quote marks too."""
    return sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)


def fit_tags(tags: list[str]) -> list[str]:
    """Drops duplicates and bad characters, then keeps tags in order until the 500-character limit."""
    out: list[str] = []
    seen: set[str] = set()
    for raw in tags:
        tag = raw.replace("<", "").replace(">", "").replace(",", " ").strip().lstrip("#")
        if not tag or tag.lower() in seen:
            continue
        if tags_length(out + [tag]) > TAGS_MAX_CHARS:
            break
        out.append(tag)
        seen.add(tag.lower())
    return out


def fit_title(title: str) -> str:
    title = clean_text(title)
    return title if len(title) <= TITLE_MAX else title[: TITLE_MAX - 1].rstrip() + "…"


def long_description(yt: dict, footer: str = "") -> str:
    """Intro sentence(s), one chapter per line, sign-off. Mirrors publish_pack.long_description."""
    intro = _FIRST_CHAPTER.split(" " + yt["description"], maxsplit=1)[0].strip()
    chapters = "\n".join(f"{c['t']} {c['label']}" for c in yt.get("chapters", []))
    parts = [intro, chapters, SIGN]
    if footer:
        parts.append(footer)
    return clean_text("\n\n".join(p for p in parts if p))


def series_label(long_title: str) -> str:
    """'Your First C++ Program | C++ Programming EP 01' -> 'C++ Programming EP 01'."""
    return long_title.rsplit("|", 1)[-1].strip()


def short_title(short: dict, long_title: str) -> str:
    """Same pattern as docs/shorts-reels.md: '<Short title> | C Programming EP 01', plus #Shorts if it fits."""
    base = f"{short['title']} | {series_label(long_title)}"
    with_tag = f"{base} #Shorts"
    return fit_title(with_tag if len(clean_text(with_tag)) <= TITLE_MAX else base)


def short_description(short: dict, ep: int, long_title: str, footer: str, long_url: str | None) -> str:
    hashtags = " ".join(f"#{h.lstrip('#')}" for h in short.get("hashtags", []))
    full = f"Full video: {long_url}" if long_url else f"Full video: EP {ep:02d}, {long_title}"
    lines = [short.get("caption", "").strip(), full, footer, SIGN, f"{hashtags} #shorts".strip()]
    return clean_text("\n\n".join(line for line in lines if line))


_FULL_VIDEO_LINE = re.compile(r"^Full video: .*$", re.MULTILINE)


def with_long_link(description: str, url: str) -> str:
    """Points a Short's 'Full video: ...' line at the uploaded long video."""
    return _FULL_VIDEO_LINE.sub(f"Full video: {url}", description, count=1)


def find_long_file(out_dir: Path, eid: str, preference: list[str]) -> Path | None:
    for tag in preference:
        path = out_dir / eid / f"{eid}-{tag}.mp4"
        if path.is_file():
            return path
    return None


def find_thumbnail(out_dir: Path, eid: str, key: str) -> Path | None:
    """Optional custom thumbnail next to the render: out/<epId>/<epId>-thumb.png (or -S1-thumb.png for a Short)."""
    stem = f"{eid}-thumb" if key == "long" else f"{eid}-{key}-thumb"
    for ext in (".png", ".jpg", ".jpeg"):
        path = out_dir / eid / f"{stem}{ext}"
        if path.is_file():
            return path
    return None


def check(job: Job) -> list[str]:
    """Problems that would make YouTube reject the upload or that the owner should look at."""
    problems: list[str] = []
    if job.file is None:
        problems.append("render not found")
    if not job.title:
        problems.append("empty title")
    if len(job.description.encode("utf-8")) > DESCRIPTION_MAX_BYTES:
        problems.append("description over 5000 bytes")
    if job.kind == "short" and job.length_sec > SHORT_MAX_SEC:
        problems.append(f"planned length {job.length_sec}s is over YouTube's 3-minute Shorts limit")
    if job.thumbnail is not None and job.thumbnail.stat().st_size > 50 * 1024 * 1024:
        problems.append("thumbnail over 50 MB")
    return problems


def load_episode(root: Path, course: str, ep: int) -> dict | None:
    path = root / COURSE_FOLDERS[course] / f"ep{ep:03d}.json"
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def episode_numbers(root: Path, course: str) -> list[int]:
    folder = root / COURSE_FOLDERS[course]
    return sorted(int(p.stem[2:]) for p in folder.glob("ep[0-9][0-9][0-9].json"))


def build_jobs(
    episode: dict,
    course: str,
    out_dir: Path,
    long_preference: list[str],
    shorts_footer: str,
    long_urls: dict[int, str] | None = None,
    long_footer: str = "",
) -> list[Job]:
    """The long video first, then its Shorts in order."""
    ep = int(episode["ep"])
    eid = ep_id(course, ep)
    yt = episode["youtube"]
    long_title = fit_title(yt["title"])
    long_tags = fit_tags(list(yt.get("tags", [])))
    jobs = [
        Job(
            course=course,
            ep=ep,
            ep_id=eid,
            key="long",
            title=long_title,
            description=long_description(yt, long_footer),
            tags=long_tags,
            file=find_long_file(out_dir, eid, long_preference),
            thumbnail=find_thumbnail(out_dir, eid, "long"),
            length_sec=int(episode.get("lengthSec", 0)),
        )
    ]
    long_url = (long_urls or {}).get(ep)
    for short in episode.get("shorts", []):
        key = short["id"]
        path = out_dir / eid / f"{eid}-{key}.mp4"
        jobs.append(
            Job(
                course=course,
                ep=ep,
                ep_id=eid,
                key=key,
                title=short_title(short, yt["title"]),
                description=short_description(short, ep, long_title, shorts_footer, long_url),
                tags=fit_tags([*short.get("hashtags", []), "shorts", *long_tags]),
                file=path if path.is_file() else None,
                thumbnail=find_thumbnail(out_dir, eid, key),
                length_sec=int(short.get("lengthSec", 0)),
            )
        )
    for job in jobs:
        job.problems = check(job)
    return jobs


# ---------------------------------------------------------------- upload.json (publish kit)

UPLOAD_SCHEMA = 1


def load_upload_file(out_dir: Path, eid: str) -> dict | None:
    """out/<epId>/upload.json if the course's publish kit made one."""
    path = out_dir / eid / "upload.json"
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _local(out_dir: Path, eid: str, recorded: str | None) -> Path | None:
    """A file named in upload.json, looked up next to upload.json (so --out works on another drive)."""
    if not recorded:
        return None
    path = out_dir / eid / Path(recorded).name
    return path if path.is_file() else None


def build_jobs_from_upload(
    upload: dict, course: str, out_dir: Path, long_urls: dict[int, str] | None = None
) -> list[Job]:
    """Jobs from a publish kit's upload.json. Titles, descriptions and tags are used as written there."""
    ep = int(upload["ep"])
    eid = upload.get("episodeId") or ep_id(course, ep)
    blockers: list[str] = []
    if upload.get("schemaVersion") != UPLOAD_SCHEMA:
        blockers.append(f"upload.json schemaVersion {upload.get('schemaVersion')} is not {UPLOAD_SCHEMA}")
    if upload.get("status") != "ready":
        reasons = [*upload.get("problems", []), *(f"missing {m}" for m in upload.get("missing", []))]
        blockers.append(f"upload.json says {upload.get('status')}: {'; '.join(reasons) or 'no reason given'}")
    long = upload["long"]
    jobs = [
        Job(
            course=course,
            ep=ep,
            ep_id=eid,
            key="long",
            title=fit_title(long["title"]),
            description=clean_text(long["description"]),
            tags=fit_tags(list(long.get("tags", []))),
            file=_local(out_dir, eid, long.get("file")),
            thumbnail=_local(out_dir, eid, long.get("thumbnail")),
            length_sec=round(long.get("durationSec", 0)),
            origin="upload.json",
        )
    ]
    long_url = (long_urls or {}).get(ep)
    for short in upload.get("shorts", []):
        description = clean_text(short["description"])
        if long_url:
            description = with_long_link(description, long_url)
        jobs.append(
            Job(
                course=course,
                ep=ep,
                ep_id=eid,
                key=short["id"],
                title=fit_title(short["title"]),
                description=description,
                tags=fit_tags(list(short.get("tags", []))),
                file=_local(out_dir, eid, short.get("file")),
                thumbnail=find_thumbnail(out_dir, eid, short["id"]),
                length_sec=int(short.get("lengthSec", 0)),
                origin="upload.json",
            )
        )
    for job in jobs:
        job.problems = blockers + check(job)
    return jobs


def jobs_for_episode(
    root: Path,
    course: str,
    ep: int,
    out_dir: Path,
    long_preference: list[str],
    shorts_footer: str,
    long_urls: dict[int, str] | None = None,
) -> list[Job]:
    """upload.json when the publish kit made one, otherwise the episode JSON."""
    upload = load_upload_file(out_dir, ep_id(course, ep))
    if upload is not None:
        return build_jobs_from_upload(upload, course, out_dir, long_urls)
    episode = load_episode(root, course, ep)
    if episode is None:
        return []
    return build_jobs(episode, course, out_dir, long_preference, shorts_footer, long_urls)
