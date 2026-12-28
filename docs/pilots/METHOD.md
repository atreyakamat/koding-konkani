# Treatment first: the Lemo-Opuscar method, used inside our Remotion pipeline

Source: the directing method in `DIRECTOR.md` of github.com/lemomo-ai/lemo-opuscar (MIT), read as plain text on
19 Dec 2026, plus our own fit report on the branch `feat/lemo-ep001-cpp-pilot` (`docs/lemo-opuscar/FIT-REPORT.md`).
Nothing from Lemo-Opuscar is installed, cloned or copied into this repo. We keep Remotion, the 11 scene templates,
the pastel neo-brutalism look, the Piper narrator and Xecxec. We borrow only the way of working.

## The rule

Write a one-page treatment for an episode **before** writing or changing its script. The script then follows the
treatment. Treatments live in `docs/pilots/treatments/<course>.md`; `scripts/preflight_pilots.py` fails if one is
missing. The camera and staging notes of the treatment go into the episode data (`moves`) and appear in the Bible's
"Animation & SFX" column, marked `treatment:`, so the Remotion build sees them.

## What a treatment holds (adapted from DIRECTOR.md, section 4)

| Lemo-Opuscar step | Our version |
| --- | --- |
| Three candidate structures, then pick one | Same. Most C/C++ episodes fall into "first win", "before/after" or "break it, fix it". |
| Logline and arc (setup, turn, ending) | Same. The turn is usually the Bug of the Day; the ending echoes the opening. |
| Benchmark: what to learn, what not to take | Same. We learn grammar (pacing, metaphor, reveals) and never copy characters, art or jokes. |
| Shot list: framing, camera move, why | One row per scene. Moves come from `docs/STYLE.md` section 3 (slow push, focus pull, parallax, impact frame, punch-in, cut on action). At least four different moves and one signature shot per episode. |
| Beat sheet and cue map on a music grid | Our grid is the narration, not music: every cut, highlight and pop lands on a spoken word (`[HL n]` cues and word timestamps). Times come from the Bible's scene table. |
| Sound design table | Bed, foley and music state per section, inside the rules of `CLAUDE.md` (music about -24 dB, ducked; music stops for the Bug reveal). |
| Hook in the first 3 seconds | The first spoken sentence is the hook. No slow logo build before it. |
| Two real silences before the peak | 0.7 s before the first output appears; 1.0 s before the Bug of the Day reveal (already in `docs/STYLE.md`). |
| Hold text long enough to read | Hold on-screen text for about (letters / 15 + 1.5) seconds after it lands; show only the lines that matter in a terminal and dim the rest. |
| Cut the extras | Drop claims we cannot check and anything a beginner would have to ask about. |

## What we skip

Music cue grids, model sheets (Xecxec already has one), the storyboard sheet (only if the owner asks), Lemo's own
renderer, voice and build scripts, and its style library. Review of the rendered film (contact sheets, one full
viewing with sound) happens later, on the owner's PC, when the pilots are rendered.
