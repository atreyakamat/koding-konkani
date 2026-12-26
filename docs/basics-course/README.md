# Programming basics: one 2-hour video

A fun first programming video for complete beginners, in 17 chapters. The code is Python. Xecxec the crab opens a tea stall, and hires Compu, the most obedient waiter in the world.

- **Plan and times:** [PLAN.md](PLAN.md) (made by the build)
- **The script:** `ch01.md` to `ch17.md`. **The engine renders from these files.** Edit them here.
- **All programs as files:** `out/basics/code/`, after `npm run basics:check`
- **Title, description, tags, thumbnail text:** `youtube.json`
- **The prompt for Antigravity:** [../prompts/BASICS_VIDEO_PROMPT.md](../prompts/BASICS_VIDEO_PROMPT.md)

## Commands

| Command | What it does |
| --- | --- |
| `npm run basics:check` | Runs every program, checks the text, writes `episodes-basics/` and `PLAN.md`. No render. |
| `npm run basics:render -- 1` | Narration and video for chapter 1 |
| `npm run basics:render -- 2 17` | Chapters 2 to 17, one at a time |
| `npm run basics:join` | Joins all chapters, makes the thumbnail and the upload text with the real chapter times |

The result is `out/basics/programming-basics-1080.mp4`, `thumbnail.png` and `upload.md`.

## Before you upload

- YouTube takes videos over 15 minutes only from a channel with a verified phone number.
- Chapter 17 and the description say that the full Python, C and C++ courses are on the channel. Publish those first, or change both texts.

## Change something

1. Edit the chapter file, for example a joke in `ch08.md`.
2. Run `npm run basics:check`. Fix the lines that say PROBLEM.
3. Run `npm run basics:render -- 8`. Only the changed chapter is made again. The old video is renamed, not deleted.
4. Run `npm run basics:join`.

To make the narrator slower or faster, change `pacingOverrides.basics.lengthScale` in `config/voice.json` (a higher number is slower). Then every chapter must be made again.

## How to write a scene

A scene starts with `## number · kind`. Then comes what is on the screen. All other text is what the narrator says.

| Kind | On the screen |
| --- | --- |
| `title` | The chapter title |
| `points` | 1 to 4 lines that start with `- `, and a card: `> Title \| text` |
| `picture` | 2 to 4 lines `- Place \| what it becomes`. A token moves from place to place. |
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

The estimate uses the narrator's real speed, measured on 17 rendered C++ episodes. It can be a few minutes off. After the render, `basics:join` prints the real length.
