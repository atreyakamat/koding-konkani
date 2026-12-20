"""Record of what is already on YouTube, one file per course: .youtube/ledger-<course>.json (git-ignored).

Each entry is keyed "<epId>/long" or "<epId>/S1" and is written straight after every finished step
(upload, playlist, thumbnail), so a rerun skips finished videos and only redoes the missing steps.
If the file is lost, `python scripts/youtube_upload.py rebuild-ledger` rebuilds it from the channel.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

from .schedule import parse_iso

VERSION = 1


class Ledger:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.data: dict = {"version": VERSION, "playlists": {}, "videos": {}}
        if path.is_file():
            loaded = json.loads(path.read_text(encoding="utf-8"))
            self.data.update(loaded)
            self.data.setdefault("playlists", {})
            self.data.setdefault("videos", {})

    @property
    def videos(self) -> dict[str, dict]:
        return self.data["videos"]

    def get(self, key: str) -> dict | None:
        return self.videos.get(key)

    def update(self, key: str, **fields: object) -> dict:
        entry = self.videos.setdefault(key, {})
        entry.update({k: v for k, v in fields.items() if v is not None})
        self.save()
        return entry

    def playlist_id(self, title: str) -> str | None:
        return self.data["playlists"].get(title)

    def set_playlist(self, title: str, playlist_id: str) -> None:
        self.data["playlists"][title] = playlist_id
        self.save()

    def last_scheduled(self, kind: str) -> datetime | None:
        """Latest publishAt among this course's scheduled uploads of one kind ("long" or "short")."""
        latest: datetime | None = None
        for key, entry in self.videos.items():
            if not entry.get("publishAt"):
                continue
            entry_kind = "long" if key.endswith("/long") else "short"
            if entry_kind != kind:
                continue
            moment = parse_iso(entry["publishAt"])
            if latest is None or moment > latest:
                latest = moment
        return latest

    def save(self) -> None:
        """Atomic write: a crash never leaves a half-written ledger."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(tmp, self.path)
