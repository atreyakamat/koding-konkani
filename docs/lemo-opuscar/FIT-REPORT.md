# Lemo-Opuscar: how it fits the Remotion pipeline

Status: review draft. Written from the upstream `README.md` and `plugin/skills/lemo-opuscar/SKILL.md` (github.com/lemomo-ai/lemo-opuscar, MIT), read as plain text on 17 Dec 2026. The skill is **not installed** on this PC and nothing was cloned or downloaded into `~/lemo-opuscar`. The buildwithclaude page returned 404, so it was not used.

## What the skill is

A Claude Code skill that directs and produces a short film made entirely in code, in a named style from a library (the library README now says 98 or 99 styles; the older blog post said 43). Its `setup.sh` clones the library to `~/lemo-opuscar`, checks Node 20+, ffmpeg 7+ and Python 3.11+, and installs packages. The agent then follows `AGENTS.md` and `DIRECTOR.md`: one round of questions, a written `TREATMENT.md`, then production. Each film is its own project folder with HTML/canvas/WebGL source and a build script that assembles frames and audio with ffmpeg. Default output is 1920x1080. Some styles also need an image generator the user supplies.

## Where it overlaps with this repo

| Lemo-Opuscar | Koding Konkani today |
| --- | --- |
| Treatment first (`TREATMENT.md`), then production | Episode Bible scene table, then `episodes-cpp/epNNN.json` |
| Frame-by-frame canvas/WebGL renderer | Remotion (React) renderer, 11 scene templates |
| Own TTS and music tooling (`deps voice`, `deps music`) | Piper/Kokoro narration, `audio/sfx`, `audio/music` |
| One named visual style per film | One fixed neo-brutalism pastel design system (`docs/STYLE.md`, `src/theme/`) |

## Where it does not fit

1. **Different renderer.** Lemo renders its own HTML pages with its own scripts. Remotion compositions cannot be driven by them. Running it for EP1 would produce a separate film, not a Remotion episode.
2. **Different look.** Our channel look is fixed (flat pastel blocks, thick black borders, hard shadows, Xecxec). Most Lemo styles (watercolor, ink wash, oil) would break that.
3. **Different voice.** Our narrator is fixed (Piper `en_US-ryan-high`, Kokoro) and is never sped up. Lemo's voice tools are not needed.
4. **Setup cost.** First use downloads the library and packages (network access) and installs into `~/lemo-opuscar`. Third-party sample libraries and demo assets have their own licences. Upstream says it is tuned for Opus 5.5 and a film takes 30 to 60 minutes of agent time.
5. **Memory.** A WebGL/canvas render plus ffmpeg on the 15.4 GB PC, next to Remotion, adds OOM risk.

## Recommendation

Use Lemo-Opuscar as a **method**, not as a renderer:

- Adopt its treatment-first step. For each pilot episode, write a one-page treatment (look, beats, camera/motion rules, what is cut) before touching scene JSON. EP 01 gets one: `docs/lemo-opuscar/EP001-TREATMENT.md`.
- Borrow ideas from a few of its styles that match our system (Swiss Motion Graphics: flat grid, one signal colour, moves on the beat; Whiteboard Explainer; Living Screencast for terminal scenes) as motion rules inside our existing scene templates.
- Do not install the plugin or render with it unless the owner decides to make a separate, non-course short film. If so, run it from a scratch folder outside this repo, with the owner present, because of the setup download.

## Not done

- No Lemo code or style files were copied into this repo (licence and size).
- The full `AGENTS.md`, `DIRECTOR.md` and per-style `STYLE.md` files were not read; only the README and `SKILL.md`. Read them before relying on any detail above.
