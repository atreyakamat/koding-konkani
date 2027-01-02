# Programming basics: one 2-hour video

A fun first programming video for complete beginners, in 17 chapters. The code is Python. Xecxec the crab opens a tea stall, and hires Compu, the most obedient waiter in the world.

- **Plan and times:** [PLAN.md](PLAN.md) (made by the build)
- **The script:** `ch01.md` to `ch17.md`. **The engine renders from these files.** Edit them here.
- **All programs as files:** `out/basics/code/`, after `npm run basics:check`
- **Title, description, tags, thumbnail text:** `youtube.json`
- **The look:** pop art, drawn in code in [`pop/`](../../pop). `art.mjs` has the 81 pictures, `scenes.mjs` the layouts.
- **The prompt for Claude Code:** [../prompts/BASICS_VIDEO_PROMPT.md](../prompts/BASICS_VIDEO_PROMPT.md)

## Commands

| Command | What it does |
| --- | --- |
| `npm run basics:check` | Runs every program, checks the text and the picture names, writes `episodes-basics/` and `PLAN.md`. No video. |
| `npm run basics:gpu` | Shows the graphics card, and tests that the browser and the encoder use it |
| `npm run basics:sample` | `out/basics/sample.mp4`, about 4 minutes from chapters 1 and 9, and the time for the whole video |
| `npm run basics:all` | Everything. Run it again after a stop, and it goes on. |
| `npm run basics:render -- 8` | Only chapter 8 (or `-- 8 10`) |
| `npm run basics:join` | Only the last step: join, thumbnail, subtitles, upload text |

The result is in `out/basics/`: `programming-basics-1080.mp4`, `programming-basics.srt`, `thumbnail.jpg` and `upload.md`. Add `-- --show` to see the browser window.

## How a render works

1. Piper reads the script, and Whisper finds the time of each word. This uses the processor.
2. A hidden Chrome or Edge window opens `pop/index.html`. It draws each frame with three print plates and a black plate, and a WebGL 2 shader turns them into dots. This uses the graphics card.
3. FFmpeg makes the H.264 video with the encoder of the same card. There is no fallback to the processor: without the card, the command stops and says why.
4. The sound of the whole video is mixed and joined with the picture into one file.

The long video is made in 17 parts inside one run, so a power cut costs one part only.

## Before you upload

- YouTube takes videos over 15 minutes only from a channel with a verified phone number.
- Chapter 17 and the description say that the full Python, C and C++ courses are on the channel. Publish those first, or change both texts.

## Change something

1. Edit the chapter file, for example a joke in `ch08.md`. For the look, edit `pop/scenes.mjs` or `pop/art.mjs`.
2. Run `npm run basics:check`. Fix the lines that say PROBLEM.
3. Run `npm run basics:all`. A change in one chapter makes only that chapter again. A change in `pop/` makes all pictures again. Old videos are renamed, not deleted.

To make the narrator slower or faster, change `pacingOverrides.basics.lengthScale` in `config/voice.json` (a higher number is slower). Then every chapter must be made again.

## How to write a scene

A scene starts with `## number · kind`. Then comes what is on the screen. A line `Art: cup` names the picture (one name, or one for each step in `picture` and `flow`). The names are in `pop/art.mjs`. All other text is what the narrator says.

| Kind | On the screen |
| --- | --- |
| `title` | The chapter title |
| `points` | 1 to 4 lines that start with `- `, and a card: `> Title \| text` |
| `picture` | 2 to 4 lines `- Place \| what it becomes`. Each place is a poster that lights up when the narrator says it. |
| `flow` | 2 to 4 lines `- Step \| detail`, with arrows |
| `table` | A Markdown table |
| `boxes` | `Label: text`, then `- name=value \| name=value`. A `*` marks a box. One pair of lines for each step. |
| `bars` | Bars for loops and sorting: `- 40 15 30 \| compare 0 1` |
| `code file.py` | A `python` block, and an `output` block. `typed` holds what the customer types. |
| `terminal` | A `terminal` block. `$ ` is a command, `! ` is an error. |
| `bug file.py` | Blocks `wrong`, `error`, `fixed`, and a `Why:` line. One for each chapter. |
| `joke`, `challenge`, `end` | One line that starts with `> ` |

Rules that the check enforces:

- Write numbers and signs as words in the narration ("fifteen", "a star"). The narrator cannot read `15` or `*` well.
- Keep a sentence at 24 words or less, and a scene at 60 seconds or less.
- Keep a code line at 35 characters or less.
- `[HL 2]` lights up code line 2. `[TRACK tea=15]` shows a value in the tracker.
- Two code scenes with the same file name are two parts of one program.

This script uses contractions and jokes, so it does not follow the strict STE rules of the C++ and Python courses.

## Length

The estimate uses the narrator's real speed, measured on 17 rendered C++ episodes. It can be a few minutes off. After the render, the last line prints the real length.
