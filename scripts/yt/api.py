"""The only module that talks to Google. Uses the official YouTube Data API v3 client.

Install once (see docs/YOUTUBE-UPLOAD.md):  pip install -r scripts/requirements-youtube.txt
The Google libraries are imported inside the functions, so the planner and the tests run without them.
"""

from __future__ import annotations

import json
import random
import time
from collections.abc import Callable
from pathlib import Path

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",  # videos.insert, thumbnails.set
    "https://www.googleapis.com/auth/youtube",  # playlists and reading the channel's uploads
]
RETRIABLE_STATUS = {500, 502, 503, 504}
MAX_RETRIES = 8
CHUNK_BYTES = 16 * 1024 * 1024  # resumable upload chunk; must be a multiple of 256 KB


class ApiError(Exception):
    def __init__(self, message: str, reason: str = "", status: int = 0) -> None:
        super().__init__(message)
        self.reason = reason
        self.status = status


class QuotaExceeded(ApiError):
    """Daily quota used up (10,000 units shared, or 100 uploads). Resets at midnight Pacific time."""


class UploadLimit(ApiError):
    """The channel hit YouTube's own limit on uploads (uploadLimitExceeded)."""


class AuthError(ApiError):
    """Token missing, expired or revoked: run `python scripts/youtube_upload.py auth`."""


def _reason(err: Exception) -> tuple[int, str, str]:
    status = int(getattr(getattr(err, "resp", None), "status", 0) or 0)
    reason, message = "", str(err)
    content = getattr(err, "content", b"") or b""
    try:
        body = json.loads(content.decode("utf-8") if isinstance(content, bytes) else content)
        error = body.get("error", {})
        message = error.get("message", message)
        details = error.get("errors") or [{}]
        reason = details[0].get("reason", "")
    except (ValueError, AttributeError):
        pass
    return status, reason, message


def _translate(err: Exception) -> ApiError:
    status, reason, message = _reason(err)
    if reason in {"quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded"}:
        return QuotaExceeded(message, reason, status)
    if reason == "uploadLimitExceeded":
        return UploadLimit(message, reason, status)
    if status == 401:
        return AuthError(message, reason, status)
    return ApiError(message, reason, status)


def _with_retries(call: Callable[[], object]) -> object:
    from googleapiclient.errors import HttpError

    for attempt in range(MAX_RETRIES):
        try:
            return call()
        except HttpError as err:
            if err.resp.status not in RETRIABLE_STATUS or attempt == MAX_RETRIES - 1:
                raise _translate(err) from err
        except (ConnectionError, TimeoutError, OSError):
            if attempt == MAX_RETRIES - 1:
                raise
        time.sleep(min(2**attempt + random.random(), 64))
    raise RuntimeError("unreachable")


def authorize(secrets_dir: Path, interactive: bool) -> object:
    """Returns OAuth credentials. Opens the browser for the owner's consent only when `interactive`."""
    from google.auth.exceptions import RefreshError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    client_file = secrets_dir / "client_secret.json"
    token_file = secrets_dir / "token.json"
    creds = None
    if token_file.is_file():
        creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)
    if creds and creds.valid:
        return creds
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            token_file.write_text(creds.to_json(), encoding="utf-8")
            return creds
        except RefreshError:
            creds = None
    if not interactive:
        raise AuthError("Not signed in, or the sign-in expired. Run: python scripts/youtube_upload.py auth")
    if not client_file.is_file():
        raise AuthError(f"Missing {client_file}. See docs/YOUTUBE-UPLOAD.md, step 4.")
    flow = InstalledAppFlow.from_client_secrets_file(str(client_file), SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent")
    secrets_dir.mkdir(parents=True, exist_ok=True)
    token_file.write_text(creds.to_json(), encoding="utf-8")
    return creds


class YouTube:
    """Thin wrapper over the API calls the uploader needs. Tests use a fake with the same methods."""

    def __init__(self, creds: object) -> None:
        from googleapiclient.discovery import build

        self.service = build("youtube", "v3", credentials=creds, cache_discovery=False)

    def channel_title(self) -> str:
        resp = _with_retries(lambda: self.service.channels().list(part="snippet", mine=True).execute())
        items = resp.get("items", [])
        return items[0]["snippet"]["title"] if items else ""

    def upload_video(
        self,
        path: Path,
        body: dict,
        notify: bool,
        progress: Callable[[float], None] | None = None,
    ) -> str:
        """Resumable upload: the file goes up in chunks and a dropped chunk is retried, not restarted."""
        from googleapiclient.errors import HttpError
        from googleapiclient.http import MediaFileUpload

        media = MediaFileUpload(str(path), mimetype="video/mp4", chunksize=CHUNK_BYTES, resumable=True)
        request = self.service.videos().insert(
            part="snippet,status", body=body, media_body=media, notifySubscribers=notify
        )
        response = None
        failures = 0
        while response is None:
            try:
                status, response = request.next_chunk()
                failures = 0
                if status and progress:
                    progress(status.progress())
            except HttpError as err:
                if err.resp.status not in RETRIABLE_STATUS:
                    raise _translate(err) from err
                failures += 1
            except (ConnectionError, TimeoutError, OSError):
                failures += 1
            if failures:
                if failures > MAX_RETRIES:
                    raise ApiError(f"upload of {path.name} kept failing; rerun to try again")
                time.sleep(min(2**failures + random.random(), 64))
        if "id" not in response:
            raise ApiError(f"upload of {path.name} returned no video id: {response}")
        if progress:
            progress(1.0)
        return response["id"]

    def find_playlist(self, title: str) -> str | None:
        token = None
        while True:
            resp = _with_retries(
                lambda token=token: (
                    self.service.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=token).execute()
                )
            )
            for item in resp.get("items", []):
                if item["snippet"]["title"] == title:
                    return item["id"]
            token = resp.get("nextPageToken")
            if not token:
                return None

    def create_playlist(self, title: str, description: str, privacy: str) -> str:
        body = {"snippet": {"title": title, "description": description}, "status": {"privacyStatus": privacy}}
        resp = _with_retries(lambda: self.service.playlists().insert(part="snippet,status", body=body).execute())
        return resp["id"]

    def add_to_playlist(self, playlist_id: str, video_id: str) -> str:
        body = {"snippet": {"playlistId": playlist_id, "resourceId": {"kind": "youtube#video", "videoId": video_id}}}
        resp = _with_retries(lambda: self.service.playlistItems().insert(part="snippet", body=body).execute())
        return resp["id"]

    def set_thumbnail(self, video_id: str, path: Path) -> None:
        from googleapiclient.http import MediaFileUpload

        mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        _with_retries(
            lambda: (
                self.service.thumbnails()
                .set(videoId=video_id, media_body=MediaFileUpload(str(path), mimetype=mime))
                .execute()
            )
        )

    def list_uploads(self) -> list[dict]:
        """Every video on the channel: id, title, privacyStatus, publishAt. About 1 quota unit per 50 videos."""
        resp = _with_retries(lambda: self.service.channels().list(part="contentDetails", mine=True).execute())
        items = resp.get("items", [])
        if not items:
            return []
        uploads = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        ids: list[str] = []
        token = None
        while True:
            page = _with_retries(
                lambda token=token: (
                    self.service.playlistItems()
                    .list(part="contentDetails", playlistId=uploads, maxResults=50, pageToken=token)
                    .execute()
                )
            )
            ids += [it["contentDetails"]["videoId"] for it in page.get("items", [])]
            token = page.get("nextPageToken")
            if not token:
                break
        videos: list[dict] = []
        for start in range(0, len(ids), 50):
            batch = ",".join(ids[start : start + 50])
            page = _with_retries(
                lambda batch=batch: self.service.videos().list(part="snippet,status", id=batch, maxResults=50).execute()
            )
            for it in page.get("items", []):
                videos.append(
                    {
                        "id": it["id"],
                        "title": it["snippet"]["title"],
                        "privacyStatus": it["status"].get("privacyStatus", ""),
                        "publishAt": it["status"].get("publishAt"),
                    }
                )
        return videos
