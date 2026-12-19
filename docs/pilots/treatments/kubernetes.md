# Treatment: Kubernetes EP 01 "Hello, Kubernetes!"

Method: [../METHOD.md](../METHOD.md). Script: `scripts/pilots/kubernetes_m00.py` → `docs/kubernetes-bible/m00.md` (times are in its scene table).

**Structures considered.** (1) Scale story: one container becomes many, who looks after them? (2) Harbour metaphor
carried through: ships, docks, the harbour master at Mormugao. (3) A countdown: a pod crashes and gets replaced.
**Chosen: 2, with 3 as the signature shot.** The harbour gives cluster, node and pod one picture; self-healing is the
moment only Kubernetes gives, so it becomes the peak.

**Logline.** A learner asks for three copies of a web server and watches Kubernetes keep all three alive.
**Arc.** Setup: many containers need a manager. Turn: one wrong version word, and Kubernetes cannot find a Deployment.
Ending: the learner asks for five copies, and the outro shows the harbour with five ships docked.

**Benchmark.** "The Illustrated Children's Guide to Kubernetes" (CNCF). Learn: one story world explains every term.
Do not take: its characters (Phippy and friends), drawings or captain look. Our world is Mormugao port with Xecxec as harbour master.

| # | Scene | Framing | Camera move | Why |
| --- | --- | --- | --- | --- |
| 1 | Title | Full | Impact frame | Hook first: "ask for three, get three" |
| 2 | Concept | Wide port, then medium | Slow push; parallax on ships | Cluster, node, pod in one picture |
| 3 | Code A | Close | Focus pull per key | YAML keys get one beat each; the indents glow when spaces are mentioned |
| 4 | Cluster tree | Wide | Nodes pop in, edges draw on | The map of the whole system |
| 5 | Code B | Close, then wide | **Signature:** after "replicas: 3", three pods dock; one sinks (impact frame) and a new one sails in | Self-healing shown, the peak of the episode |
| 6 | Terminal | Medium | Window pop | apply, then get pods |
| 7 | Recap | Medium | Punch-in | Four beats |
| 8 | Bug | Close | Whip, impact frame on "v1", split | The turn; 1.0 s silence first |
| 9 | Pun | Full | Flip | Breath |
| 10 | Challenge | Medium | Parallax | Same move, five copies |
| 11 | Outro | Wide port | Cut on action: five ships dock | Echo of the opening port |

**Cue map.** The sinking pod lands on "If one pod crashes"; the new one on "It starts a new one". The error holds about
10 s; only the part from "no matches" on is highlighted, the path stays dim.

**Sound.** Bed: harbour ambience (gulls, water) very low under the music. Foley: ship horn for a new pod, splash for the
crash, key-ticks, ding, buzzer. Music stops for the reveal.

**Script changes from this treatment.**
- Title opened with "Today you…". Now the hook is first, then the promise and the speed tip.
- "Docker runs one container on one computer" was wrong (Docker runs many). Now "Docker runs containers on one computer".
- Thumbnail said "HELLO, K8S!", a short form a beginner has not met yet. Now "HELLO, KUBERNETES!".
- Outro echoes the port.

**Still open.** The pod log and the `kubectl get pods` table are written, not run, until they are captured on kind (see `docs/pilots/README.md`).
