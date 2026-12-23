# C++ course: prompts for Claude Code and Antigravity

Four copy-paste prompts. They are written in Simplified Technical English (ASD-STE100 rules: one instruction in each sentence, active voice, imperative, short sentences, approved words).

Each prompt works alone. Each prompt works in Claude Code and in Antigravity.

## How to use

1. Open the `koding-konkani` folder in Claude Code or Antigravity on the Windows PC.
2. Paste one prompt. Wait for its report.
3. Do the prompts in this order:

| Prompt | Name | Time | Stops for you |
| --- | --- | --- | --- |
| 1 | SETUP ENGINE | 20 to 40 min | If a tool must be installed |
| 2 | PILOT (EP 1, 13, 31) | about 1 hour | Yes: watch and approve |
| 3 | RENDER COURSE (EP 2 to 90) | 15 to 25 min per episode, many nights | Only on a failure |
| 4 | UPLOAD PLAN | 5 min | Yes: you upload |

## What only you do

- Say yes before the agent installs a tool (Node, Python 3.12, FFmpeg, MSYS2 GCC).
- Watch and listen to the pilot. Approve it before Prompt 3.
- Keep the PC awake and close heavy apps during renders.
- Do the Google Cloud setup and run `npm run yt:auth` yourself (`docs/YOUTUBE-UPLOAD.md`).
- Run the upload command yourself.

## Redo the pilot at a new narrator speed

The C++ narrator speed is `pacingOverrides.cpp.lengthScale` in `config/voice.json` (now 1.35; a higher number is slower). Change that one number. Rename `out\cpp-ep001` to `out\cpp-ep001-old` (the render skips files that exist). Paste Prompt 2 again. The narration is made again by itself.

---

## Prompt 1: SETUP ENGINE

```text
TASK: Set up the Koding Konkani video engine for the C++ course on this Windows PC. Do not render a full video.

CONTEXT
- You are in the root folder of the koding-konkani repo. Use PowerShell.
- Read CLAUDE.md, docs/LESSONS-LEARNED.md and docs/cpp-bible/RUN-GUIDE.md first.
- Use only the commands in those files and in this prompt.

RULES
1. Do not push to main. Do not commit. Do not open a pull request.
2. Do not delete files or folders.
3. Do not open, show or write .env files, keys, tokens or the .youtube folder.
4. Do not upload or publish a video.
5. Do not edit the Bible, the episode files or the code to make a check pass.
6. Do not install software before the owner says yes. First tell the owner the name, the version and the source.
7. Do not change system settings. You can change PATH for the current terminal only.
8. If a command fails two times, stop. Report the full error text.

STEPS
1. Run: git status -sb. If a file outside out/ has a change, stop and report it.
2. Run: git fetch origin. Then run: git switch main. Then run: git pull --ff-only origin main.
3. Put the MSYS2 compiler first on PATH: $env:Path = "C:\msys64\ucrt64\bin;" + $env:Path
4. Do step 3 again in each new terminal.
5. Run: g++ --version. The version must be 13 or higher. Expect 16.x.
6. Run: npm ci
7. If the .venv folder does not exist, run: py -3.12 -m venv .venv. Do not use Python 3.13.
8. Run: .venv\Scripts\python.exe -m pip install -r scripts\requirements.txt
9. Run: npm run system:check
10. For each FAIL line, do the "fix" line. Then run the check again. Continue until you see SYSTEM READY.
11. If the narrator voice line fails, find en_US-ryan-high.onnx and en_US-ryan-high.onnx.json on this PC. Copy both files into .cache\piper-voices\.
12. If you cannot find the voice files, tell the owner. Download them only from the official Piper voices repository (rhasspy/piper-voices, folder en/en_US/ryan/high) after the owner says yes.
13. Run: npm run typecheck. Then run: npm run lint. Both must show no errors.
14. Run: .venv\Scripts\python.exe scripts\check_cpp.py. Expect "0 not passed" on the last line.
15. If check_cpp.py shows four COMPILE-ERROR lines for EP 01, the old MinGW g++ is first on PATH. Do step 3 again.
16. Run: .venv\Scripts\python.exe scripts\preflight_cpp.py. Expect "errors: 0" on the last line.
17. Run: npm run cpp:build. Expect "90 episodes in episodes-cpp, 0 problems".
18. Run: npm run cpp:all -- --check. Expect "Checks passed. Nothing was rendered".
19. Make silent test audio for EP 1: .venv\Scripts\python.exe scripts\render_episode_audio.py 1 --lang cpp --fake-voice
20. Run: npm run cpp:smoke -- 1. Expect "0 problems" in out\smoke\cpp\report.md.
21. Run: git status -sb. Changes in episodes-cpp\, docs\cpp-bible\check-report.md and docs\cpp-bible\preflight.md are normal. Report all other changes.

REPORT
- Give a table: step number, command, PASS or FAIL, note.
- Give the versions of node, python (.venv), g++ and ffmpeg, and the free disk space.
- Write "ENGINE READY" as the last line. If a step failed, write "BLOCKED" and the step number.
```

---

## Prompt 2: PILOT (EP 1, 13, 31)

```text
TASK: Render the three C++ pilot episodes (EP 1, EP 13, EP 31) with the real narrator. Then stop for the owner's check.

CONTEXT
- You are in the root folder of the koding-konkani repo. Use PowerShell.
- Read docs/cpp-bible/RUN-GUIDE.md and docs/LESSONS-LEARNED.md first.
- One command does all the work for one episode: npm run cpp:all -- <episode>
- It makes the narration, the long video, the 5 Shorts, the quality check, the thumbnail and upload.json.
- The long video is 1080p on a PC with less than 20 GB RAM. This is correct.

RULES
1. Do not push to main. Do not commit. Do not open a pull request.
2. Do not delete files or folders.
3. Do not open, show or write .env files, keys, tokens or the .youtube folder.
4. Do not upload or publish a video.
5. Do not edit the Bible, the episode files, config/voice.json or the code.
6. Render one episode at a time. Do not start a second render while one runs.
7. Do not render other episodes.
8. If a command fails two times, stop. Report the full error text.

STEPS
1. Run: git status -sb. If a file outside out/, episodes-cpp/ or docs/cpp-bible/ has a change, stop and report it.
2. Put the MSYS2 compiler first on PATH: $env:Path = "C:\msys64\ucrt64\bin;" + $env:Path
3. Run: npm run system:check. If you do not see SYSTEM READY, stop. Tell the owner to do Prompt 1.
4. Run: npm run cpp:all -- 1. Wait until it ends.
5. Read out\render-all-report.md. The EP 1 row must say "ok".
6. If the render stops with "out of memory" or is killed, tell the owner to close other apps. Then run the same command one more time. Finished files are skipped.
7. Do steps 4 to 6 for EP 13. Then do them for EP 31.
8. Read out\cpp-upload-report.md. The rows for EP 1, 13 and 31 must say "ready".
9. For each pilot, list the files in out\cpp-ep001\, out\cpp-ep013\ and out\cpp-ep031\ with their sizes.
10. Make sure each folder has the long video, Shorts S1 to S5, the -thumb.png file and upload.json.

STOP HERE
- Tell the owner to watch out\cpp-ep001\cpp-ep001-1080.mp4 and one Short.
- Tell the owner to listen for "std::cout", "vector" and "nullptr" and for the speed of the narrator.
- Tell the owner to look at out\cpp-ep001\cpp-ep001-thumb.png.
- Do not start other episodes.

REPORT
- Give a table: episode, result, minutes, note.
- Give the file list from step 9.
- Give every FAIL row and the last 20 lines of out\render-queue.log, if a step failed.
```

---

## Prompt 3: RENDER COURSE (EP 2 to 90)

Paste this only after you approve the pilot. To render less, change the MODULES line (for example `MODULES: M1 M2`).

```text
TASK: Render the C++ course episodes in the modules below, one episode at a time. The owner approved the pilot.

MODULES: all (M0 to M10)

MODULE MAP: M0 = 1 4, M1 = 5 12, M2 = 13 20, M3 = 21 30, M4 = 31 40, M5 = 41 50, M6 = 51 60, M7 = 61 68, M8 = 69 76, M9 = 77 84, M10 = 85 90.

CONTEXT
- You are in the root folder of the koding-konkani repo. Use PowerShell.
- Read docs/cpp-bible/RUN-GUIDE.md and docs/LESSONS-LEARNED.md first.
- npm run cpp:all -- <first> <last> does narration, long video, 5 Shorts, quality check, thumbnail and upload.json for each episode.
- The command skips finished files. EP 1, 13 and 31 are already done and are skipped.

RULES
1. Do not push to main. Do not commit. Do not open a pull request.
2. Do not delete files or folders.
3. Do not open, show or write .env files, keys, tokens or the .youtube folder.
4. Do not upload or publish a video.
5. Do not edit the Bible, the episode files, config/voice.json or the code.
6. Run one command at a time. Do not start a second render while one runs.
7. Do not run an episode more than two times.

STEPS
1. Run: git status -sb. If a file outside out/, episodes-cpp/ or docs/cpp-bible/ has a change, stop and report it.
2. Put the MSYS2 compiler first on PATH: $env:Path = "C:\msys64\ucrt64\bin;" + $env:Path
3. Run: npm run system:check. If you do not see SYSTEM READY, stop. Tell the owner to do Prompt 1.
4. Take the first module from the MODULES line. Get its first and last episode from the MODULE MAP.
5. Run: npm run cpp:all -- <first> <last>. Wait until it ends.
6. Read out\render-all-report.md. Copy its table into your notes.
7. If a row says "failed", run the same command one more time. Only the missing work runs again.
8. If the same episode fails again, write it down and go on.
9. If three episodes in one module fail, stop. Report.
10. Do steps 4 to 9 for the next module. Continue until all modules on the MODULES line are done.
11. Read out\cpp-upload-report.md. List each episode that does not say "ready".

FAILURE TABLE
- "silent dry-run audio" or "no narration yet": cpp:all makes the narration. Run the command again.
- "BLACK at <time>": report the episode and the time. Do not try to fix it.
- Out of memory: tell the owner to close other apps. Run the command again one time.
- "problem" row in cpp-upload-report.md: report the row. Do not change the metadata.
- Any other error: report the full error text and the last 20 lines of out\render-queue.log.

REPORT
- Give one table for each module: episode, result, minutes, note.
- Give the list of failed episodes and the reason for each.
- Give the list of episodes that are ready to upload.
```

---

## Prompt 4: UPLOAD PLAN

Paste this only after you did the Google Cloud setup and ran `npm run yt:auth` yourself (`docs/YOUTUBE-UPLOAD.md`). Change the EPISODES line.

```text
TASK: Prepare the YouTube upload plan for the C++ episodes below. Do not upload. The owner uploads.

EPISODES: 1-4

CONTEXT
- You are in the root folder of the koding-konkani repo. Use PowerShell.
- Read docs/YOUTUBE-UPLOAD.md and docs/cpp-bible/PUBLISH.md first.

RULES
1. Do not run npm run yt:upload. Do not run scripts\youtube_upload.py upload.
2. Do not use the --yes or --publish options.
3. Do not open, show, copy or write the .youtube folder, client_secret.json or token.json.
4. Do not run npm run yt:auth. The owner signs in.
5. Do not install software before the owner says yes.
6. Do not push, commit or delete anything.

STEPS
1. Run: Test-Path .youtube\token.json. If it shows False, stop. Tell the owner to run npm run yt:auth.
2. Run: .venv\Scripts\python.exe -c "import googleapiclient". If it fails, ask the owner to say yes to: .venv\Scripts\python.exe -m pip install -r scripts\requirements-youtube.txt
3. Run: npm run cpp:publish -- <first> <last> for the EPISODES line.
4. Read out\cpp-upload-report.md. Each episode must say "ready". Remove the other episodes from the list.
5. Run: npm run yt:test. All tests must pass.
6. Run: npm run yt:plan -- --course cpp --eps <EPISODES>

REPORT
- Give the plan table: file, title, publish time (IST).
- Give the episodes that are not ready and why.
- Give the owner this command to run in the owner's own terminal: npm run yt:upload -- --course cpp --eps <EPISODES>
- Tell the owner that the command shows the channel name and asks the owner to type yes.
```
