# Programming basics video: prompt for Claude Code

One prompt for the whole job. Open Claude Code in any folder on the PC, paste the prompt one time, and let it work. It pulls the main branch, tests the graphics card and makes a 4-minute sample. Then it stops. Watch the sample and type `CONTINUE`. After that it makes the one 2-hour video.

The script is in `docs/basics-course/`, and the pop art look is in `pop/`. Claude runs them, it does not write them again.

```text
TASK: Make my 2-hour "Programming basics" video in pop art style. One single video file. Draw and encode the picture on my graphics card (12 GB), not on the processor. The script, the drawings and the render program are ready in my repo. You run them. First make the sample and stop. After I type CONTINUE, make the whole video.

RULES
1. Do not upload or publish anything.
2. Do not delete files or folders. Do not run git clean, git reset or git stash drop.
3. Do not commit, push or merge.
4. Do not open .env files, keys, tokens or the .youtube folder.
5. Do not install or update software, and do not change Windows settings, before I say yes. First tell me the name, the source and the reason.
6. Never use KK_TEST_CPU. It is a test switch that renders on the processor.
7. Do not edit the script, the code or config/voice.json to make a check pass. Change them only when I ask for a change.
8. Run one render at a time. If a command fails two times, stop and show me the full error text.
9. Long commands: start them in the background, write the output to a log file in out\basics\, and read the end of the log every few minutes. A command that you wait for stops after 10 minutes.

PART 1: GET THE FILES
1. Find my repo. Its folder is called koding-konkani. Look in H:\ and G:\Projects\ first, then ask me. In the folder, "git remote -v" must show atreyakamat/koding-konkani. If you find more than one, show me each path with its branch and its last commit date, and ask which one to use.
2. Make sure that no render runs on this PC now. If one runs, stop and tell me.
3. Run: git status --short. If a tracked file has a change, stop, show me the list and ask what to do.
4. Write down the name of the branch that is open now.
5. Run: git fetch origin
6. Run: git switch main
7. Run: git pull --ff-only origin main. If it refuses, stop and show me the message.
8. Make sure that the file pop\print.mjs exists. If it does not exist, stop.
9. Read docs\basics-course\README.md.

PART 2: CHECKS
1. Run: node --version. It must be 22.18 or newer.
2. Run: npm run basics:check. The last line must say: 17 chapters, 232 scenes, 0 problems
3. Make sure that the drive has 25 GB of free space.
4. Run: npm run basics:gpu
   It lists the graphics cards, picks the one with the most memory, tests the video encoder on it, and draws 40 seconds. It stops with an error when the browser or the encoder does not use that card. It never changes to the processor by itself.
5. Tell me: the name of the card, its memory, the encoder, the frames in a second, and the load of the card.
6. If it says that the browser draws on another card, tell me the Windows setting that the message names. Wait for me.

PART 3: SAMPLE
1. Run in the background: npm run basics:sample
   It makes the voice of chapters 1 and 9 first (the voice uses the processor), and then about 4 minutes of video.
2. Wait for the line that starts with DONE.
3. Take a picture from out\basics\sample.mp4 at 3, 40, 90, 120, 160 and 200 seconds. Save the pictures in out\basics\check\ and look at each one. The text must be complete, and nothing may cover it.

STOP HERE. Tell me:
- Watch out\basics\sample.mp4 with sound, from start to end.
- Listen to the speed, and to the words Xecxec and Compu.
- Is the pop art look right? Say what to change: colours, size of the dots, pictures, text, music, sound effects.
- The speed of the card, and the estimated time for the whole video.
- Before the long render: plug in the PC, turn off sleep, and close games and other heavy programs.
- Ask me to type CONTINUE, or to say what to change.
Do not do PART 4 before I type CONTINUE. If I ask for a change, make it in pop\scenes.mjs, pop\art.mjs or docs\basics-course\, run PART 2 step 2 and the sample again, and stop again.

PART 4: THE WHOLE VIDEO
1. Run in the background: npm run basics:all
   It makes the voice, then the picture and the sound in 17 parts, and joins them into one file. The parts are only a safety net: if the PC restarts, run the same command again, and it goes on with the next part.
2. Read the log every few minutes. Every 30 minutes give me one line: the percent, the time left and the load of the card.
3. It is ready when a line starts with DONE and names programming-basics-1080.mp4.

PART 5: LAST CHECK
1. These files must exist in out\basics\: programming-basics-1080.mp4, programming-basics.srt, thumbnail.jpg, upload.md
2. Use ffprobe on the video. It must have one video stream of 1920x1080 at 30 frames a second, one sound stream, and a length between 1 h 50 min and 2 h 25 min.
3. Take one picture from the video 20 seconds after the start of each of the 17 chapters (the times are in upload.md). Save them in out\basics\check\ and look at each one.
4. Run: git switch <the branch from PART 1 step 4>

FINAL REPORT
- The path, the length and the size of the video.
- The card, the encoder, the average load and the render time.
- A table: chapter, start time, picture OK or not.
- Each problem that you saw, with its time in the video.
- Tell me to watch the last minute of chapter 1 and the first minute of chapter 2.
```

## What runs where

| Step | Where |
| --- | --- |
| Drawing every frame, the dots and the inks | Graphics card (Chrome or Edge, WebGL 2) |
| Making the H.264 video | Graphics card (NVENC, AMF or Quick Sync, whichever your card has) |
| The narrator's voice and the word times | Processor (Piper and Whisper) |
| Mixing the sound, joining the file | Processor, a few minutes |
| Moving finished frames from the browser to FFmpeg | Processor and memory |

So the picture is made on the card, but the processor is never at zero. The render program stops with an error when the card is not in use.

## The Lemo-Opuscar skill

The look follows the Pop Art style of [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar), and `pop/print.mjs` is built on its print engine (MIT licence). You do not need to install the skill for this video. Install it only if you want Claude to design new scenes with its style guide:

```text
claude plugin marketplace add lemomo-ai/lemo-opuscar
claude plugin install lemo-opuscar@lemolab
```
