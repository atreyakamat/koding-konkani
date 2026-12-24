# Uploading to YouTube with `scripts/youtube_upload.py`

After you render an episode, one command uploads the long video and its 5 Shorts with their titles,
descriptions, tags, playlist and (if present) thumbnail, scheduled to go public on your publishing
calendar. Everything runs on your own PC with your own Google sign-in. Nothing uploads unless you run
`upload` and type `yes`.

## What it does

- **Metadata:** one source of truth per episode, in this order:
  1. `out/<epId>/upload.json` from the course's publish kit (`npm run cpp:publish` for C++, format in
     `docs/cpp-bible/PUBLISH.md`). Used as written: YouTube-safe titles, unique Short titles, chapter
     times from the real narration. The episode uploads only when its `status` is `ready`; otherwise
     `plan` shows the reason (for example "missing real narration") and skips it.
  2. Otherwise the episode JSON (`episodes/`, `episodes-cpp/`, `episodes-python/`), the same fields
     `scripts/publish_pack.py` uses. Long description = intro, chapters one per line, sign-off. Short
     title = `<Short title> | C++ Programming EP 01 #Shorts`. Chapter times are the planned ones.

  Either way, once an episode's long video is up, each Short's "Full video" line becomes its link.
- **Files:** the ones `upload.json` names, looked up in the same folder; without it
  `out/<epId>/<epId>-4k.mp4` (or `-1080.mp4`) and `out/<epId>/<epId>-S1.mp4` … `-S5.mp4`.
  `epId` is `ep001` for C, `cpp-ep001`, `python-ep001`.
- **Thumbnail (optional):** put `out/<epId>/<epId>-thumb.png` (or `.jpg`) next to the render. For a
  Short, `<epId>-S1-thumb.png`. No file means YouTube picks a frame.
- **Playlist:** one per course (title in `config/youtube.json`). Found by title, created if missing.
- **Scheduling:** uploads go up as private with a publish time (`publishAt`), so YouTube makes them
  public on schedule. Default: long videos Mon/Wed/Fri 18:00 IST, Shorts every day 12:00 and 20:00 IST.
  A Short is never scheduled before its long video. Each batch continues after the last scheduled slot.
- **Resumable:** files go up in 16 MB chunks; a dropped chunk is retried, not restarted.
- **Record:** `.youtube/ledger-<course>.json` lists every uploaded video and finished step. Reruns skip
  what is done and only finish missing steps (playlist, thumbnail).
- **Safe stops:** when the daily quota runs out it stops cleanly; run the same command the next day.

## One-time setup (about 20 minutes)

These steps happen in your Google account, so only you can do them. Google will ask you to accept its
Cloud terms the first time.

1. **Google Cloud project.** Go to <https://console.cloud.google.com/>, sign in with the Google account
   that owns the Koding Konkani channel, and create a project (for example `koding-konkani-uploader`).
   No billing account is needed.
2. **Turn on the API.** In that project open *APIs & Services → Library*, search **YouTube Data API v3**,
   and click **Enable**.
3. **OAuth consent screen** (*Google Auth Platform* in the menu). App name `Koding Konkani uploader`,
   your email as support contact, audience **External**. Under *Audience → Test users*, add the channel's
   Google account.
4. **OAuth client.** *Clients → Create client → Application type: Desktop app*. Download the JSON and
   save it in the repo as **`.youtube/client_secret.json`** (create the `.youtube` folder; it is
   git-ignored, never commit it).
5. **Install the Google libraries** into the repo's virtual environment:

   ```powershell
   .venv\Scripts\python.exe -m pip install -r scripts/requirements-youtube.txt
   ```

6. **Sign in once:**

   ```powershell
   npm run yt:auth
   ```

   A browser opens. Pick the channel account and allow access. Google may warn that the app is not
   verified: that is your own app, so choose *Advanced → Go to Koding Konkani uploader*. The script
   prints the channel name it signed in to. The token is saved in `.youtube/token.json`.

7. **Custom thumbnails** need a phone-verified channel: YouTube Studio → *Settings → Channel → Feature
   eligibility*. Until then the script uploads the video and notes that the thumbnail was not set.

### Sign-in lasting 7 days

While the consent screen is in **Testing**, Google ends the sign-in after 7 days, and the script will say
`Run: python scripts/youtube_upload.py auth`. Either sign in again weekly, or set the app to
**In production** under *Audience* (you keep using it yourself; the unverified-app warning stays).

## Every time: after rendering

```powershell
# 0. C++ only: make the upload files and thumbnails (npm run cpp:all already does this after each render).
npm run cpp:publish -- 1 5

# 1. See what would upload and when. No sign-in, nothing changes.
npm run yt:plan -- --course cpp --eps 1-5

# 2. Upload. It shows the channel name and asks you to type yes.
npm run yt:upload -- --course cpp --eps 1-5
```

Useful options:

| Option | Meaning |
|---|---|
| `--course c\|cpp\|python` | which course (default `c`) |
| `--eps 1-5,8` | which episodes (default all; episodes without renders are skipped) |
| `--kind long\|shorts` | only long videos or only Shorts |
| `--start "2027-01-05 18:00"` | earliest publish slot, channel time (or set `startAt` per course in the config) |
| `--publish private\|unlisted\|public` | no schedule; `public` goes live at once (you are asked to confirm) |
| `--limit 30` | most new uploads this run (default 20, never more than 100) |
| `--out G:\renders` | render folder if not `out/` |
| `--yes` | skip the typed confirmation |

If the record file is ever lost, rebuild it from the channel so nothing uploads twice:

```powershell
.venv\Scripts\python.exe scripts/youtube_upload.py rebuild-ledger --course cpp
```

## Quota: how many videos per day

Checked against Google's documentation on 20 December 2026
([quota calculator](https://developers.google.com/youtube/v3/determine_quota_cost),
[revision history](https://developers.google.com/youtube/v3/revision_history)):

- **Uploads** have their own bucket since 1 June 2026: **100 uploads per day** per Cloud project.
- **Everything else** shares **10,000 units per day**: adding to a playlist 50, setting a thumbnail 50,
  listing 1.
- One episode = 6 uploads (long + 5 Shorts) and about 100 units (playlist + thumbnail for the long).
  So roughly **16 episodes per day** is the ceiling; the default `--limit 20` is about 3 episodes.
- Quota resets at **midnight Pacific time** (13:30 IST in winter, 12:30 IST in summer). YouTube can also refuse uploads on its own
  (`uploadLimitExceeded`) for newer channels; the script stops and you rerun later.
- More quota is free to request through Google's YouTube API quota form, but needs an audit (below).

## The API audit and private-only uploads

Until November 2026 Google locked videos uploaded through the API to **private** unless the Cloud
project passed an audit. On **2 November 2026** Google removed that rule: uploads from unverified
projects are no longer restricted to private. For you this means scheduled uploads go public on time
with no audit. You would only need the audit to ask for more than the default quota. If a video ever
shows "Private (locked)" in Studio, Google has changed the rule again: stop and tell me.

## Settings (`config/youtube.json`)

- `schedule.long` / `schedule.short`: days and times in `utcOffset` (IST).
- `courses.<course>.playlist`: title, description, privacy (default `private`; switch to `public` when
  the first episode goes live, here or in Studio). `shortsPlaylist`: set one to also file Shorts.
- `categoryId` 27 = Education. `madeForKids` false (audience is Class 11 and up).
- `notifySubscribers`: on for long videos, off for Shorts.
- `containsSyntheticMedia`: YouTube's "altered or synthetic content" label. Left as `null` (not sent),
  so Studio's default applies. Set `true` if you decide the AI narrator should carry the label; that is
  your call.

## Things to know

- **Chapters:** right only when the metadata comes from `upload.json` with real narration. Courses
  without a publish kit yet (C, Python) fall back to the planned times from the Bible, which can drift
  by up to a minute. Check one episode's chapters in Studio before a big batch of those.
- **Thumbnails:** the C++ publish kit renders `cpp-epNNN-thumb.png`; for other courses, drop your own PNG
  in as described above.
- `plan` and the quick checks never touch the network:
  `npm run yt:test` runs them (they also check every episode's title, description and tags against
  YouTube's limits).
