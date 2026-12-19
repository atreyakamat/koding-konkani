# Treatment: Jenkins EP 01 "Hello, Jenkins!"

Method: [../METHOD.md](../METHOD.md). Script: `scripts/pilots/jenkins_m00.py` → `docs/jenkins-bible/m00.md` (times are in its scene table).

**Structures considered.** (1) A day in a team: changes pile up untested. (2) A daily routine: the poder rings his bell
every morning, Jenkins runs after every push. (3) A list that turns: build, test, report, each stage lights up.
**Chosen: 2, with 3 inside scene 4.** The routine bookends the episode (morning bell at the start and at the end) and
the stage lights give a clear peak.

**Logline.** A learner writes a pipeline that Jenkins runs on every push, and learns that Jenkins reads the whole file before it starts.
**Arc.** Setup: untested changes hide mistakes. Turn: one missing letter in `steps` stops the pipeline before any stage.
Ending: the learner adds a Deploy stage, and the outro rings the poder's bell again with three green lights.

**Benchmark.** TED-Ed animated lessons. Learn: a daily-life frame that opens and closes the lesson, one idea per beat.
Do not take: their art, music or narration style.

| # | Scene | Framing | Camera move | Why |
| --- | --- | --- | --- | --- |
| 1 | Title | Full | Impact frame | Hook first |
| 2 | Concept | Medium | Slow push; parallax on the poder's bicycle | Routine as the picture of CI |
| 3 | Code A | Close | Focus pull per block | Braces are the hard part; each block gets a beat |
| 4 | Push to report | Wide | **Signature:** a push rings the bell; stage lights turn green one after another, then a big green tick | The idea of CI in one move |
| 5 | Code B | Close | Focus pull; the second stage in tomato as the change | Two stages, in order |
| 6 | Console | Medium | Window pop | Show only the key lines (stage names, the `+` lines, `Finished: SUCCESS`); dim `[Pipeline]` lines to 35 percent |
| 7 | Recap | Medium | Punch-in | Four beats |
| 8 | Bug | Close | Whip, impact frame on "step", split | The turn; 1.0 s silence first |
| 9 | Pun | Full | Flip | Breath |
| 10 | Challenge | Medium | Parallax | Same move, a third stage |
| 11 | Outro | Full | Cut on action: bell rings, three green lights | Echo of scene 2 |

**Cue map.** Each stage light turns green on its name in the narration. In the console scene, the real output is 27
lines; at reading speed that needs far more than the scene length, so only about 8 key lines are bright.

**Sound.** Foley: bicycle bell for a push, soft click per green light, key-ticks, ding on success, buzzer on the error.

**Script changes from this treatment.**
- Title opened with "Today you…". Now the hook is first, then the promise and the speed tip.
- The console showed a "Checkout SCM" stage that the narration never explained. One sentence now explains it.
- The console scene now names the key lines to keep bright.
- Outro echoes the poder's bell.

**Still open.** The console was captured on an older Jenkins engine (core 2.346.1); re-check on the current LTS.
