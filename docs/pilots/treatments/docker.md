# Treatment: Docker EP 01 "Hello, Docker!"

Method: [../METHOD.md](../METHOD.md). Script: `scripts/pilots/docker_m00.py` → `docs/docker-bible/m00.md` (times are in its scene table).

**Structures considered.** (1) Before/after: "works on my laptop" fails on a friend's laptop, then works in a container.
(2) One metaphor carried through: the steel tiffin box is packed, closed and opened. (3) Build up a Dockerfile line by line.
**Chosen: 2, opened by the "works on my laptop" problem from 1.** The tiffin box is local, concrete and can carry the
whole episode, including RUN (packing) and CMD (opening).

**Logline.** A learner packs a program in a box that runs the same on any computer, and learns that Docker knows only its own words.
**Arc.** Setup: the friend's laptop fails. Turn: one swapped letter (CDM) stops the build. Ending: the learner packs a
box with their own name and village, and the outro opens the same box once more.

**Benchmark.** Kurzgesagt explainers. Learn: one flat metaphor that keeps transforming instead of new pictures for each
idea. Do not take: their characters, colours, music or art style.

| # | Scene | Framing | Camera move | Why |
| --- | --- | --- | --- | --- |
| 1 | Title | Full | Impact frame | Hook first: the "works on my laptop" problem |
| 2 | Concept | Medium | Slow push; parallax on two laptops | Problem then fix, on one slide |
| 3 | Code A | Close | Focus pull per line | FROM, tag and CMD each get a beat; output lands alone after 0.7 s |
| 4 | Write, build, run | Wide | **Signature:** the Dockerfile lines drop into a steel tiffin box; the lid snaps shut (build), opens (run) and the words rise out | The metaphor does the teaching |
| 5 | Code B | Close | Focus pull; RUN line in tomato as the change from file 1 | Both files are called Dockerfile, so the change must be obvious |
| 6 | Terminal | Medium | Window pop | Build then run, at reading speed |
| 7 | Recap | Medium | Punch-in per idea | Four beats |
| 8 | Bug | Close | Whip, impact frame on "CDM", split to the fix | The turn; 1.0 s silence first |
| 9 | Pun | Full | Flip | Breath |
| 10 | Challenge | Medium | Parallax | Same move with the learner's words |
| 11 | Outro | Full | Cut on action: the tiffin box opens one last time | Echo of scene 4 |

**Cue map.** In scene 4 the lid closes on the word "builds" and opens on "runs". In scene 5 the RUN line turns tomato on
"RUN is new". In scene 8 the error holds about 9 s ("unknown instruction: CDM (did you mean CMD?)").

**Sound.** Foley: steel lid click on build, softer click on open, key-ticks, ding on output, buzzer on the error. Music stops for the reveal.

**On-screen text.** Show "File 2 replaces file 1" as a small label in scene 5, because both files have the same name.

**Script changes from this treatment.**
- Title opened with "Today you…". Now the hook is the laptop problem, then the promise and the speed tip.
- The challenge asked for two lines, which needs `>>` (append), never taught. It now asks for one line with name and village, using only CMD.
- "Many college labs in Goa use Docker every day" could not be checked. Cut.
- Bug narration now quotes Docker's own hint ("did you mean CMD").
- Outro echoes the tiffin box.
