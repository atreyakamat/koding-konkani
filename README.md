# Koding Konkani

Animated coding lessons for school and first-year college students, made entirely in code. Each episode is a full lesson with short clips to go with it, and a crab called Xecxec as the mascot.

## The courses

| Course | Episodes | Folder |
|---|---|---|
| C | 86 | `episodes/` |
| C++ | 90 | `episodes-cpp/` |
| Python | 90 | `episodes-python/` |

Each episode is a JSON file with its scenes, narration and code. Having a file here doesn't mean the video is rendered or published yet.

## How it works

1. Lessons are planned in Markdown (`docs/bible/` for C, `docs/cpp-bible/` for C++).
2. Scripts turn them into episode files.
3. Kokoro makes the narration on your own computer.
4. Remotion renders the long video and its Shorts.
5. One command uploads an episode to YouTube, after you type `yes`.

## Stack

Remotion, React and TypeScript for the video. Python 3.11 for the voice and tools. Set up for Windows without a graphics card.

## Quick start

```bash
npm install
npm run studio      # preview in Remotion Studio
npm run typecheck
npm run lint
```

## Guides

- [CLAUDE.md](CLAUDE.md): project guide, design rules and layout
- [PROMPTS.md](PROMPTS.md): prompts for each phase
- [Pipeline](docs/PIPELINE.md): from lesson to finished video
- [C++ course prompts](docs/prompts/CPP_VIDEO_PROMPTS.md)
- [Programming basics, the 2-hour video](docs/prompts/BASICS_VIDEO_PROMPT.md): needs a graphics card
- [Uploading to YouTube](docs/YOUTUBE-UPLOAD.md)
