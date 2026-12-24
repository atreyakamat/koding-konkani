# Treatment: SonarQube EP 01 "Hello, SonarQube!"

Method: [../METHOD.md](../METHOD.md). Script: `scripts/pilots/sonarqube_m00.py` → `docs/sonarqube-bible/m00.md` (times are in its scene table).

**Structures considered.** (1) Inspection: look, find, show, verdict. (2) Before/after: messy code, then a clean
dashboard. (3) A setup tutorial: start the server, run a scan. **Chosen: 1, carrying 3 inside it.** The food inspector
gives the episode a rhythm (walk in, check, report, pass or fail) and setup steps fit inside that walk.

**Logline.** A learner starts SonarQube, scans a tiny project, and learns that property names are case sensitive.
**Arc.** Setup: code that runs can still hide problems. Turn: a small k in `projectKey` and the scan refuses to start.
Ending: the learner renames the project, scans again, and the outro shows the inspector's PASS stamp once more.

**Benchmark.** Kitchen-inspection segments in TV cooking shows. Learn: the reveal rhythm, look, find, show, verdict.
Do not take: shouting, insults, any show's format, people or branding.

| # | Scene | Framing | Camera move | Why |
| --- | --- | --- | --- | --- |
| 1 | Title | Full | Impact frame | Hook first |
| 2 | Concept | Medium | Slow push; magnifying glass parallax | Bugs, weak spots, smells defined once each |
| 3 | Code A | Close | Focus pull per key | Compose file; then the status page shows UP after a 0.7 s silence |
| 4 | Code to gate | Wide | **Signature:** the magnifying glass sweeps across the code and the gate stamps PASS | The verdict is the peak |
| 5 | Code B | Close | Focus pull; the token warning gets a punch-in | Safety habit, said once, clearly |
| 6 | Terminal | Medium | Window pop | Only the two success lines are bright |
| 7 | Recap | Medium | Punch-in | Four beats |
| 8 | Bug | Close | Whip, impact frame on the small k, split | The turn; 1.0 s silence first |
| 9 | Pun | Full | Flip | Breath |
| 10 | Challenge | Medium | Parallax | Same move with the learner's village |
| 11 | Outro | Full | Cut on action: PASS stamp again | Echo of scene 4 |

**Cue map.** The PASS stamp lands on "pass or fail". In scene 8 the error holds about 6 s; the word "projectKey" gets a
punch-in so the capital K is visible.

**Sound.** Foley: stamp thud for PASS, pen scratch while the glass sweeps, key-ticks, ding, buzzer. Music stops for the reveal.

**Script changes from this treatment.**
- Title opened with "Today you…". Now the hook is first, then the promise and the speed tip.
- Scene 3 showed a status line with no word on where it comes from. The narration now says to open the status page in the browser.
- "Teams in Goa and around the world" could not be checked. Cut to a claim we can stand behind.
- Outro echoes the PASS stamp.

**Still open.** SonarCloud's check on PR 29 (one security warning, likely a false alarm) waits on the owner.
The compose file has no volume, so data is lost when the container is removed; fine for EP 01, a volume comes in a later episode.
