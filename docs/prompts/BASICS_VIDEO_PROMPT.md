# Programming basics video: prompt for Antigravity

One prompt for the whole job. Paste it one time. It makes chapter 1, then it stops for you. Watch chapter 1. Then type `CONTINUE`.

The script is in `docs/basics-course/`. To change a joke or a line first, edit the chapter file there (see its README).

```text
TASK: Make the 2-hour "Programming basics" video. It has 17 chapters. Render chapter 1 first. Then stop for the owner. After the owner says CONTINUE, render the other chapters and join them.

FOLDER: H:\koding-konkani. Use PowerShell.

READ FIRST: docs/basics-course/README.md and docs/LESSONS-LEARNED.md (after PART 1).

RULES
1. Do not upload or publish a video.
2. Do not delete files or folders. Do not run git clean, git reset or git stash drop.
3. Do not commit, push or merge. Do not open a pull request.
4. Do not open .env files, keys, tokens or the .youtube folder.
5. Do not install software before the owner says yes. First give its name and its source.
6. Do not change the script, the code or config/voice.json to make a check pass.
7. Run one render at a time. Do not start a second render.
8. If a command fails two times, stop. Show the full error text.

PART 1: GET THE FILES
1. Make sure that no render runs on this PC. If one runs, stop and tell the owner.
2. Run: git status --short
3. If a tracked file has a change, stop. Show the list to the owner. Ask what to do.
4. Run: git branch --show-current. Write down the name of the branch.
5. Run: git fetch origin
6. Run: git switch feat/basics-2h
7. If step 6 fails because the branch does not exist, the work is in main. Then run: git switch main. Then run: git pull --ff-only origin main
8. Make sure that the folder docs\basics-course exists. If it does not exist, stop.

PART 2: CHECK
1. Run: npm run typecheck
2. Run: npm run basics:check
3. The last line must say: 17 chapters, 0 problems
4. Make sure that 20 GB of disk space is free.

PART 3: CHAPTER 1
1. Run: npm run basics:render -- 1
2. Wait for the line that starts with DONE.
3. Read out\basics-ep001\qa.md. The row must say PASS.
4. Write down the length of out\basics-ep001\basics-ep001-1080.mp4 and the render time.

STOP HERE. Tell the owner:
- Watch out\basics-ep001\basics-ep001-1080.mp4 from start to end.
- Listen to the speed, and to these words: Xecxec, Compu, bhaji-pao, samosa.
- Look at each screen. The text must not touch the crab or the captions.
- Give the length, and the render time. Estimate the time for all 17 chapters.
- Ask the owner to type CONTINUE, or to say what to change.
Do not do PART 4 before the owner types CONTINUE.

PART 4: THE OTHER CHAPTERS
1. Run: npm run basics:render -- 2 17
2. This takes many hours. Do not let the PC sleep. You can stop and run the same command again. Finished chapters are skipped.
3. If the command says that some chapters have a problem, run the same command one more time.
4. If a chapter fails again, stop. Show the last 20 lines of out\render-queue.log.

PART 5: JOIN
1. Run: npm run basics:join
2. The command must print 17 chapter times and a line that starts with DONE.
3. Make sure that these files exist: out\basics\programming-basics-1080.mp4, out\basics\thumbnail.png, out\basics\upload.md

PART 6: LAST CHECK
1. Take one picture from the video at 10 seconds after the start of each chapter. Save the pictures in out\basics\check\.
2. Look at each picture. The text must be complete. The screen must not be black.
3. Run: git switch <the branch from PART 1, step 4>

FINAL REPORT
- The path, the length and the size of the video.
- A table: chapter, length, PASS or FAIL.
- The 17 chapter times.
- Each problem that you saw, with the time in the video.
- Tell the owner to watch the last minute of chapter 1 and the first minute of chapter 2. The change must sound clean.
```
