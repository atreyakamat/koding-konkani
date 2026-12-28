# Pilot episodes: Java, Docker, Kubernetes, Jenkins, SonarQube

One pilot (EP 01) for each new course, in the same Bible format as the C and C++ episodes:
11 scenes, STE narration with `[HL n]` cues, two code files with real output, one illustration,
Bug of the Day, pun, challenge and 5 Shorts. Voice is Piper `en_US-ryan-high`; mascot Crab Xecxec.

**Nothing here is rendered.** The pilots are for review first. Once you approve the format, the
next step is to teach `scripts/bible_to_json.py` the new course languages (see "Not done yet").

| Course | Bible | Episode | Length | What it teaches |
| --- | --- | --- | --- | --- |
| Java | [docs/java-bible/m00.md](../java-bible/m00.md) | Hello, Java! | 6:49 | Java and the JVM, `public class` + `main`, `println`, write/compile/run. Bug: class name that does not match the file name. |
| Docker | [docs/docker-bible/m00.md](../docker-bible/m00.md) | Hello, Docker! | 7:10 | Image vs container, `FROM` + `CMD`, `RUN` (build time) vs `CMD` (start time), `docker build` / `docker run`. Bug: `CDM` typo. |
| Kubernetes | [docs/kubernetes-bible/m00.md](../kubernetes-bible/m00.md) | Hello, Kubernetes! | 6:57 | Cluster, node, pod; a Pod in YAML; a Deployment with 3 replicas; `kubectl apply` / `get pods`. Bug: Deployment with `apiVersion: v1`. |
| Jenkins | [docs/jenkins-bible/m00.md](../jenkins-bible/m00.md) | Hello, Jenkins! | 6:15 | What CI is, a declarative Jenkinsfile, stages and steps, `echo` and `sh`, reading the console. Bug: `step` instead of `steps`. |
| SonarQube | [docs/sonarqube-bible/m00.md](../sonarqube-bible/m00.md) | Hello, SonarQube! | 6:30 | Static analysis, code smells, quality gate; start the server with Compose; first scan with `sonar-project.properties`. Bug: `sonar.projectkey` (small k). |

## Treatment first

Each pilot has a one-page treatment in `docs/pilots/treatments/` (structures considered, logline and arc, benchmark, shot list with camera moves, cue map, sound, script changes). The method is the Lemo-Opuscar directing method used inside our Remotion pipeline: see [METHOD.md](METHOD.md). The shot-list notes appear in each Bible's scene table, marked `treatment:`. `scripts/preflight_pilots.py` fails if a treatment or its 11-row shot list is missing.

## How the pilots are made and checked

- Source data: `scripts/pilots/<course>_m00.py`. Generator: `scripts/pilots/gen.py` (reuses the C++ generator's timing,
  cue and Shorts helpers, and `scripts/ste_lint.py`). Real tool runs: `scripts/pilots/runners.py`.
- Every output and error in the Bibles comes from a real run, saved in `scripts/pilots/captured.json` with the tool
  version and date. If a tool is missing, the generator reuses the saved capture; it never invents output.
  The only exceptions are the two Kubernetes outputs below, marked **"written, not run"** in their Checked lines.
- `scripts/preflight_pilots.py` runs the C++ preflight checks (11 scenes, 4:30–9:00, STE, cues, illustration JSON,
  code + expected output, bug section, 5 Shorts at 35–45 s) on each pilot. Result: **0 errors, 0 warnings.**
- `scripts/preflight_cpp.py` got a two-line change so the wrapper can set the fence language and file-name rule.
  The C++ result is unchanged (0 errors, 174 warnings, as before).

Commands (on your PC, from the repo root):

```
npm run pilots:check    # rebuild from the saved captures and compare with docs; then preflight
npm run pilots:live     # re-run every tool for real (needs Docker Desktop running), then preflight
```

`pilots:live` rewrites the Bibles if any output changed and prints the difference.

## What was verified here (cloud sandbox, 18 Dec 2026)

| Course | Tool run | Verified |
| --- | --- | --- |
| Java | OpenJDK 21.0.13, `javac -Xlint:all` + `java` | Both programs compiled and ran; the bug's compiler error is real. |
| Docker | Docker Engine 29.10.1 (Linux) | Both Dockerfiles built and ran; the `CDM` build error is real. |
| Kubernetes | k3s API server v1.34.3 in Docker | All manifests passed `kubectl apply --dry-run=server`; the `apiVersion` error is real. Pods could not start in this sandbox. |
| Jenkins | jenkinsfile-runner (Jenkins core 2.346.1) | Both pipelines ran to `Finished: SUCCESS`; the `step` error is the real WorkflowScript error. |
| SonarQube | SonarQube Community Build 26.12.0.136340 + SonarScanner CLI 8.5 (image 12.5) | `docker compose config` passed; server reached UP; real scans for the good and the bug file. The scan token was made on the fly and only passed as an environment variable. |

## Needs your PC (written, not run)

1. **Kubernetes pod output.** The pod log (`Namaskar, Goa!`) and the `kubectl get pods` table are written by hand.
   Install kind, then capture them:
   ```
   kind create cluster --name koding
   kubectl apply -f pod.yaml
   kubectl logs hello
   kubectl apply -f deployment.yaml
   kubectl get pods
   ```
   Paste the real table into `written=` in `scripts/pilots/kubernetes_m00.py` (pod names change every run).
2. **Jenkins console on the current LTS.** The engine here is Jenkins core 2.346.1. Run Jenkins LTS in Docker,
   make a pipeline job named `hello-goa` from the Jenkinsfile, press Build Now, and compare the console.
   A real job also prints lines like `Started by user` at the top; the Bible shows the part from
   `[Pipeline] Start of Pipeline` to `Finished: SUCCESS`.
3. **SonarQube on Docker Desktop.** Run `docker compose up -d` with the compose file from the episode and open
   http://localhost:9000 (first login admin/admin, then it asks you to change the password). The scan here used the
   built-in database, which is fine for learning but not for real projects.
4. **Pronunciation in Piper.** Listen to these words once before a full render: J V M, YAML, nginx, busybox, Alpine,
   "cube control" (kubectl), SonarQube, SonarScanner, Jenkins, Jenkinsfile, Mormugao, poder, Panjim.
   If one sounds wrong, change the spelling in the narration only (the code stays as is).

## Not done yet (needed before render)

- `scripts/bible_to_json.py` and `scripts/check_render_ready.mts` only know `c`, `python` and `cpp`,
  so the pilots are not converted to episode JSON. That is the next PR once the format is approved.
- `src/lib/highlight.ts` has no Groovy (Jenkinsfile) or `.properties` highlighting. `course.mts` already maps
  Jenkins and SonarQube to `shell`, which works for most lines. Proper Groovy colours are a small follow-up.

## Decisions for you (defaults I picked)

1. **Java version:** JDK 21 (LTS). JDK 25 is the newer LTS; say if you want the course on 25.
2. **Kubernetes on the PC:** kind (runs inside Docker Desktop). Alternative: minikube.
3. **SonarQube course:** 60 episodes (as in `course.mts`); sample code in Java and Python; scanner from its Docker
   image (nothing to install); Community Build, built-in database for the first module, PostgreSQL later.
4. **Docker on the PC:** Docker Desktop with WSL 2.
5. **Jenkins:** declarative pipelines only; Jenkins itself runs in Docker (EP 02).
6. **Pinned image tags:** `alpine:3.20`, `busybox:1.37`, `nginx:1.27-alpine`, `sonarqube:26.12.0.136340-community`.
   Bump them before recording if you want newer ones; then run `npm run pilots:live`.
7. **Module colours and thumbnails:** Peach (Java), Sky (Docker), Mint (Kubernetes), Butter (Jenkins), Lilac (SonarQube).
