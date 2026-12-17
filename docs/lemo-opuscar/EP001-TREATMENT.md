# EP 01 "Hello, C++!": treatment (Lemo-Opuscar method, Remotion renderer)

Written treatment-first, before any change to `episodes-cpp/ep001.json`. Length 447 s, 11 scenes, peach background `#FFD8BE` with tomato `#FF6F59`. Design system, narrator and mascot stay as they are. No scene data was changed.

**Logline.** A first-time learner types five lines, runs them, sees "Namaskar, Goa!" and learns that a missing semicolon is a normal mistake.

**Look.** Unchanged neo-brutalism: flat blocks, black borders, hard offset shadows. Motion rule borrowed from the Swiss Motion Graphics style: every move lands on a narration beat, one signal colour (tomato) for the thing being taught, butter highlight for the current code line.

**Beats (existing scenes).**

| Scene | Template | Time | Treatment note |
| --- | --- | --- | --- |
| 1 | title-card | 0-15 s | Sticker thud, title stamp. One signal colour only. |
| 2 | concept-slide | 15-98 s | One idea per line; each line appears as the narrator says it. |
| 3 | code-explain | 98-185 s | Highlight line n only while line n is spoken. Output "Namaskar, Goa!" appears last, alone. |
| 4 | concept-slide | 185-239 s | Write, compile, run: three steps drop in on the three words. |
| 5 | code-explain | 239-283 s | Show the second program as a change from the first (what is new is tomato). |
| 6 | terminal | 283-309 s | Real `g++ -std=c++20` command typed at reading speed, then the run. |
| 7 | concept-slide | 309-340 s | Recap ticks match the four spoken ideas. |
| 8 | bug-of-the-day | 340-399 s | Two-line error text, minimum 22 px at 1080p. |
| 9 | pun-card | 399-407 s | Judge the still at the card midpoint. |
| 10 | challenge | 407-432 s | Name and village prints; checklist ticks. |
| 11 | outro | 432-447 s | Next: EP 02. |

**Checks before any render.** `python scripts/check_cpp.py --episode 1` with MSYS2 g++ first on PATH (passed: 4 checks, 0 problems, g++ 16.2.0). Then `npm run cpp:smoke -- 1`, then the pilot render with `npm run cpp:render -- --1080 1` on the 15.4 GB PC. Renders go to `out/` only.

**Open decision for the owner.** Whether to apply any visual change from this treatment to the scene templates, or keep EP 01 exactly as already rendered in `out/cpp-ep001/`.
