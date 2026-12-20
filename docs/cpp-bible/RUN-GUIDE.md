# C++ course: run guide (Windows 11, PowerShell)

For an agent-run version, see `AGENT-RUNBOOK.md`. Run `npm run system:check` first, and tick the Windows checklist in `docs/LESSONS-LEARNED.md` (Python 3.12, `av<17`, MSYS2 g++ first on PATH, one render at a time).

Follow the steps in order. Each step says what you should see. If a check fails, the video does not start rendering. Nothing renders into the repo: all output goes to `out/`.

Run every command in the repo folder: `cd C:\path\to\koding-konkani`.

## The short way: one command

After step 0 and step 1, this does the system check, the data check, the upload metadata check, narration, rendering, QA, the thumbnail and the upload file for every episode, one at a time. You can stop it and run it again; finished work is skipped.

```powershell
npm run cpp:all                 # all 90 episodes (1080p long videos on a PC with less than 20 GB RAM)
npm run cpp:all -- 1 4          # only episodes 1 to 4 (start here: module 0)
npm run cpp:all -- --check      # checks only, renders nothing
npm run cpp:all -- --4k         # force 4K
```

The report is `out\render-all-report.md`. What is ready to upload is in `out\cpp-upload-report.md` (see step 6). Leave the PC awake and close other apps. Plan for about 15 to 25 minutes for each episode, so all 90 take days: run one module a night.

## Step 0. One-time setup

```powershell
git fetch origin
git checkout main
git pull origin main
npm install
py -3.12 -m venv .venv                     # only if .venv does not exist yet
.venv\Scripts\python.exe -m pip install -r scripts\requirements.txt
npm run system:check                       # expect SYSTEM READY
```

You need: Node LTS, Python 3.12 (the `.venv`; 3.13 failed to start on this PC), FFmpeg on PATH, GCC 16 from MSYS2 (`C:\msys64\ucrt64\bin` before `C:\MinGW\bin` on PATH), and the Piper voice files from the C course.

## Step 1. Build the episode files

```powershell
.venv\Scripts\python.exe scripts\check_cpp.py
npm run cpp:build
```

- `check_cpp.py` compiles every code sample with GCC 16 and compares the output. Expect no ERROR lines. Send me the output if GCC 16 prints different error text.
- `npm run cpp:build` makes `episodes-cpp\ep001.json` to `ep090.json` and runs the render-ready check. Expect: `90 episodes, 0 problems`.

## Step 2. Dry run with silent audio (no voice, about 1 hour for all 90)

```powershell
.venv\Scripts\python.exe scripts\render_episode_audio.py 1 --lang cpp --fake-voice
npm run cpp:smoke -- 1
```

For all episodes:

```powershell
foreach ($n in 1..90) { .venv\Scripts\python.exe scripts\render_episode_audio.py $n --lang cpp --fake-voice }
npm run cpp:smoke -- all
```

 This renders still frames of every scene and every Short, and tests that none is blank or black. Read `out\smoke\cpp\report.md`. Expect `0 problems`. Look at a few JPG files in `out\smoke\cpp\`.

## Step 3. Real narration for the pilot episode

```powershell
.venv\Scripts\python.exe scripts\render_episode_audio.py 1 --lang cpp
```

This replaces the silent audio. Listen to `audio\voice\cpp-ep001\scene2.wav`. Check how the narrator says `std::cout`, `vector` and `nullptr`. Tell me any word that sounds wrong.

## Step 4. Pilot render (EP1, then EP13 and EP31)

```powershell
npm run cpp:render -- 1
```

The queue renders the long video (4K), then the 5 Shorts, one at a time. It then checks size, frame rate, loudness and black frames. The summary at the end must show `PASS` on every row. Open `out\cpp-ep001\` and watch the video. Do the same for EP13 (loops) and EP31 (arrays and bars) before you start a batch.

The queue stops with a message if the audio is silent dry-run audio or if there is no narration yet. This is on purpose.

## Step 5. Batches (overnight)

Make the narration for a module, then render it:

```powershell
foreach ($n in 5..12) { .venv\Scripts\python.exe scripts\render_episode_audio.py $n --lang cpp }
npm run cpp:render -- 5 6 7 8 9 10 11 12
```

One module for each night. If RAM goes above 13 GB, the queue lowers the concurrency by itself. The log is `out\render-queue.log`.

## Step 6. Thumbnails and upload files

`npm run cpp:all` does this after each render. To do it by hand (for example after the queue in step 5):

```powershell
npm run cpp:publish -- 5 12
```

For each episode this makes `out\cpp-epNNN\cpp-epNNN-thumb.png` (1280x720) and `out\cpp-epNNN\upload.json` (title, description with the real chapter times, tags, file names for the long video and the 5 Shorts). Open `out\cpp-upload-report.md`: upload only episodes marked `ready`. Look at the first few thumbnails before you upload. Details and the file format: `PUBLISH.md`.

## If something fails

| What you see | What to do |
| --- | --- |
| `check_render_ready` lists a problem | Send me the line. Do not render. |
| `smoke` reports a blank frame | Open the JPG named in the report. Send it to me. |
| Queue says `BLACK at 12.3s` | The video has a black stretch. Send me the episode number and the time. |
| Queue says `silent dry-run audio` | Run step 3 for that episode. |
| `g++` error text differs from the Bible | Send me the `check_cpp.py` output. |
| `check_cpp.py` shows 4 COMPILE-ERROR lines for EP 01 | An old MinGW g++ is first on PATH. Put `C:\msys64\ucrt64\bin` first, open a new terminal, check `g++ --version`. |
| `open() got an unexpected keyword argument 'metadata_errors'` | `.venv\Scripts\python.exe -m pip install "av<17"` |
| Out of memory on a 4K long video | Close other apps, or `npm run cpp:render -- --1080 <ep>`. |
| `cpp-upload-report.md` shows `problem` | Send me the row. Do not upload that episode. |
| Thumbnail render failed | Run `npm run cpp:publish -- <ep> --force-thumbs` and send me the error if it fails again. |

## What is not checked here

- The real Piper narration for C++ words (step 3 is your listening check).
- GCC 16 on your PC (step 1).
- Thumbnails: I wrote the design but did not render one. Look at EP1's thumbnail after step 4.
- A full 4K render on your PC (step 4). I rendered EP1 end to end here at low resolution with silent audio: 204 s, no black or frozen frames. Stills of 9 episodes, all scene types, also passed.

Upload data for each rendered episode is in `out\cpp-epNNN\upload.json` (step 6). `docs/cpp-bible/metadata/` has the same text with the planned chapter times, so use `upload.json`. You upload the videos yourself.
