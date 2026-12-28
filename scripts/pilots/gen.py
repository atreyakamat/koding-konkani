#!/usr/bin/env python3
"""Build the pilot episode (EP 01) of each new course: Java, Docker, Kubernetes, Jenkins, SonarQube.

Usage:
  python scripts/pilots/gen.py                    # all five pilots
  python scripts/pilots/gen.py java docker        # some of them
  python scripts/pilots/gen.py --check            # build in memory, compare with docs/, write nothing
  python scripts/pilots/gen.py --live             # run every live tool again, even if a capture exists

It writes docs/<course>-bible/m00.md in the same format as docs/cpp-bible/m00.md, so
scripts/preflight_pilots.py (a wrapper around preflight_cpp.py) can check it.

Like scripts/cpp_bible/gen.py, it works out scene times from the narration, builds the 5 Shorts
from the scene narration and lints the narration (STE). Every output, compiler message and tool
error in the Bible comes from a real run (scripts/pilots/runners.py). Runs are saved in
scripts/pilots/captured.json, keyed by the sample text. When a live tool is missing (for example
no Docker on this machine), the saved capture of the same text is used. If the text changed and
the tool is missing, the build stops: it never invents an output.

Outputs that this generator cannot run anywhere yet (for example pods that start on a real cluster)
come from the episode data with the label "written, not run". The pilot README lists them.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import importlib
import json
import math
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import importlib.util  # noqa: E402

import ste_lint  # noqa: E402
import runners  # noqa: E402

# Reuse the helpers of the C++ generator (timing, [HL: text] cues, paragraphs, JSON layout), so the
# pilots follow exactly the same rules. Loaded by path, because this file is also called gen.py.
_spec = importlib.util.spec_from_file_location("cpp_gen", HERE.parent / "cpp_bible" / "gen.py")
cpp_gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cpp_gen)
ORDS, dd, esc, fence, mmss, need = cpp_gen.ORDS, cpp_gen.dd, cpp_gen.esc, cpp_gen.fence, cpp_gen.mmss, cpp_gen.need
paragraphs, pretty_json, resolve_hl, sents, words = (cpp_gen.paragraphs, cpp_gen.pretty_json, cpp_gen.resolve_hl,
                                                    cpp_gen.sents, cpp_gen.words)

ROOT = HERE.parent.parent
CAPTURE = HERE / "captured.json"
COURSES = ["java", "docker", "kubernetes", "jenkins", "sonarqube"]
PROBLEMS: list[str] = []


# ------------------------------------------------------------------------------------ captures
class Captures:
    def __init__(self, live: bool) -> None:
        self.live = live
        self.data: dict = json.loads(CAPTURE.read_text(encoding="utf-8")) if CAPTURE.exists() else {}
        self.used: set[str] = set()
        self.changed = False

    def get(self, key: str, payload: str, fn) -> dict:
        """Run fn() for a sample, or reuse the capture of the same payload when the tool is missing."""
        h = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
        k = f"{key}:{h}"
        self.used.add(k)
        old = self.data.get(k)
        if old and not self.live:
            return old
        try:
            res = fn()
            res = {**res, "tool": res.get("tool", ""), "date": date.today().isoformat()}
        except runners.Unavailable as e:
            if old:
                print(f"  {key}: {e} is missing here, so the saved capture from {old['date']} is used")
                return old
            raise SystemExit(f"{key}: needs {e}, and there is no saved capture of this text. Run it on a machine with the tool.")
        if old and old["shown"] != res["shown"]:
            print(f"  NOTE {key}: the output changed since {old['date']}:\n" + "\n".join(
                difflib.unified_diff(old["shown"].split("\n"), res["shown"].split("\n"), "before", "now", lineterm="")))
            res["date"] = date.today().isoformat()
        elif old:
            res["date"] = old["date"]
        if self.data.get(k) != res:
            self.data[k] = res
            self.changed = True
        return res

    def save(self, prefixes: list[str]) -> None:
        stale = [k for k in self.data if k.split(":")[0] in prefixes and k not in self.used]
        for k in stale:
            del self.data[k]
            self.changed = True
        if self.changed:
            CAPTURE.write_text(json.dumps(self.data, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


# ------------------------------------------------------------------------------------- helpers
def lint(ep: str, label: str, text: str, exempt: bool = False) -> None:
    for lv, code, msg in ste_lint.lint_text(text):
        if exempt and code != "TTS-CHAR":
            continue
        if lv == "ERROR":
            PROBLEMS.append(f"{ep} [{label}] {code}: {msg}")
        else:
            print(f"  warn {ep} [{label}] {code}: {msg}")


def human_date(iso: str) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][m - 1]} {y}"


def checked_line(res: dict | None, note: str) -> str:
    parts = []
    if res:
        parts.append(f"ran with {res['tool']} on {human_date(res['date'])}" if res.get("tool") else f"ran on {human_date(res['date'])}")
    if note:
        parts.append(note)
    return "**Checked:** " + "; ".join(parts) + "."


# ------------------------------------------------------------------------------------- episode
def build_episode(course: dict, mod: dict, ep: dict, cap: Captures) -> str:
    n, key = ep["n"], course["key"]
    tag = f"{course['name']} EP {n:02d}"
    A, B, bug, ill = dict(ep["A"]), dict(ep["B"]), dict(ep["bug"]), ep["ill"]
    A["src"], B["src"] = dd(A["src"]), dd(B["src"])
    A["narr"], B["narr"] = resolve_hl(n, A["narr"], A["src"]), resolve_hl(n, B["narr"], B["src"])
    sc: list[dict] = []

    def add(template, label, on, narr, minimum, anim, fixed=None, exempt=False):
        sc.append({"t": template, "label": label, "on": on, "narr": narr.strip(), "min": minimum,
                   "anim": anim, "fixed": fixed, "exempt": exempt})

    add("Title card", "Title", f"EP {n:02d} · {ep['thumb']}", ep["intro"], 15,
        "Tomato title card: EP sticker thuds in, title stamps with a whoosh, Xecxec scuttles in and waves; thud, whoosh, claw-click, sting")
    pts = "; ".join(f"{i + 1}. {p}" for i, p in enumerate(ep["c_pts"]))
    add("Concept slide", ep["title"], f"\"{ep['title']}\": numbered lines ({pts}) and an analogy card: {ep['analogy']}",
        ep["concept"], 30, "Lines spring in one by one with a pop; the analogy card slides in from the right")
    add("Code explain", A["label"], f"{A['file']}: {A['on']}", A["narr"], 40,
        "Code types in with key-tick; butter \\[HL n\\] highlight sweeps line by line with marker-swipe; explanation card on the right")
    kind = ill["data"]["kind"]
    ill_anim = {"flow": "Steps drop in left to right with a pop; connecting arrows draw on; the active step glows butter",
                "graph": "Nodes pop in one by one; edges draw on as the narrator mentions them",
                "table": "Table rows slide in one by one; the row the narrator mentions glows butter"}[kind]
    add("Concept slide", ill["label"], ill["on"], ill["narr"], 30, ill_anim)
    add("Code explain", B["label"], f"{B['file']}: {B['on']}", B["narr"], 40,
        "Second file or a twist on the first; \\[HL n\\] cues drive the highlight; output panel fills line by line with a ding per line")
    add("Terminal", "Run it", ep["term_on"], ep["term_narr"], 20,
        "Dark-blue terminal: each command types with key-tick, output prints in mint with a ding")
    recap_narr = "Let us recap.\n" + " ".join(f"{ORDS[i]}. {r}" for i, r in enumerate(ep["recap"])) + \
        "\nPause the video. Say these ideas out loud, one time, slowly."
    add("Concept slide", "Recap", f"Recap: {len(ep['recap'])} ideas on one card", recap_narr, 30,
        "Recap lines tick in one by one with a pop; Xecxec nods after each tick")
    add("Bug of the Day", bug["title"], f"BUG OF THE DAY: {bug['title']}", bug["narr"], 40,
        f"Butter banner drops in with a buzzer; the wrong file shakes; the {bug['tool_name']} error lines appear in tomato; "
        "the fix slides in and the terminal turns mint with a ding")
    add("Pun card", "Pun", ep["pun"], ep["pun"], 8, "Full tomato screen, card flips in with a rimshot, Xecxec snaps his claw", fixed=8, exempt=True)
    add("Challenge", "Challenge", f"Task card: {ep['task']}", f"Your challenge: {ep['challenge']} Write your answer in the comments.", 20,
        "Task card pops in; checklist ticks with a pop; Xecxec holds a tiny pen")
    add("Outro", "Next episode", ep["next_line"], f"{ep['next_say']} Keep coding, says Xecxec!", 15,
        "Next-episode card slides up with a whoosh; right side stays empty for end-screen elements; sign-off text types in")

    # Camera and staging notes from the episode treatment (docs/pilots/treatments/<course>.md), per scene.
    for num, move in ep.get("moves", {}).items():
        sc[num - 1]["anim"] += f"; treatment: {move}"

    t = 0
    for s in sc:
        s["len"] = s["fixed"] or need(s["narr"], s["min"])
        s["start"] = t
        t += s["len"]
    total = t
    if not 270 <= total <= 540:
        PROBLEMS.append(f"{tag} is {mmss(total)}; a long video must be 4:30 to 9:00")
    for i, s in enumerate(sc, 1):
        lint(tag, f"scene {i} {s['label']}", "\n\n".join(paragraphs(s["narr"])), s["exempt"])

    chap_idx = [(1, "Intro"), (2, sc[1]["label"]), (3, sc[2]["label"]), (4, ill["label"]), (5, sc[4]["label"]),
                (7, "Recap"), (8, "Bug of the Day"), (10, "Challenge"), (11, "Next episode")]
    chapters = " · ".join(f"{mmss(sc[i - 1]['start'])} {lab}" for i, lab in chap_idx)
    g = ep["goals"]
    desc = f"In this episode you will {g[0]}, {g[1]} and {g[2]}, with Xecxec the crab. {chapters}"

    L: list[str] = []
    L.append(f"## EP {n:02d} — {ep['title']}\n")
    L.append(f"**Module {mod['id']} · {mod['name']} · {mmss(total)} · {mod['colours']} · Prerequisite: {ep.get('prereq', 'none')}**\n")
    L.append("**Learning goals:** " + "; ".join(g) + ".\n")
    L.append("### YouTube\n")
    L.append(f"- **Title:** {ep['yt']} | {course['series']} EP {n:02d}")
    L.append(f"- **Description:** {desc}")
    L.append(f"- **Tags:** {', '.join(course['base_tags'] + ep['tags'])}")
    L.append(f"- **Thumbnail:** big text \"{ep['thumb']}\" in tomato on {mod['bg']}; Xecxec next to {ep['vis']}; thin black border and drop shadow.\n")
    L.append("### Scene list\n")
    L.append("| # | Start | Length | Template | On screen | Animation & SFX |")
    L.append("| --- | --- | --- | --- | --- | --- |")
    for i, s in enumerate(sc, 1):
        L.append(f"| {i} | {mmss(s['start'])} | {mmss(s['len'])} | {s['t']} | {esc(s['on'])} | {s['anim']} |")
    L.append("\n### Narration script\n")
    for i, s in enumerate(sc, 1):
        L.append(f"**\\[{i} · {s['label']}\\]** " + "\n\n".join(esc(p) for p in paragraphs(s["narr"])) + "\n")

    L.append("### Code shown\n")
    for k, p in enumerate((A, B), 1):
        L.append(f"File {k}: {p['file']} ({'scene 3' if k == 1 else 'scene 5, 6'})\n")
        flang = p.get("fence", course["fence"])
        L.append(fence(p["src"], flang) + "\n")
        for prob in runners.static_check(flang, p["src"]):
            PROBLEMS.append(f"{tag} {p['file']}: {prob}")
        res = cap.get(f"{key}:{p['id']}", p["src"] + json.dumps(p.get("payload", "")), lambda p=p: p["run"](p["src"])) if p.get("run") else None
        shown = p["written"] if "written" in p else res["shown"]
        L.append("**Expected output:**\n")
        L.append(fence(shown, "text") + "\n")
        L.append(checked_line(res, p.get("note", "")) + "\n")
        hl = [int(x) for x in re.findall(r"\[HL (\d+)\]", p["narr"])]
        nlines = len(p["src"].rstrip("\n").split("\n"))
        if not hl or any(h < 1 or h > nlines for h in hl):
            PROBLEMS.append(f"{tag}: [HL] cues missing or out of range in {p['file']} (lines 1-{nlines}): {hl}")

    L.append("### Illustrations\n")
    data = {"scene": 4, **ill["data"]}
    data.setdefault("caption", ill["on"])
    L.append(f"**Scene 4 · {ill['label']}** (kind: {kind})\n")
    L.append("```json\n" + pretty_json(data) + "\n```\n")

    L.append("### Bug of the Day\n")
    bfence = bug.get("fence", course["fence"])
    wrong, fixed = dd(bug["wrong"]), dd(bug["fixed"])
    L.append(f"**Bug kind:** {bug['kind']} · **Bug file:** {bug['file']}\n")
    L.append(f"Wrong code ({bug['wrong_note']}):\n")
    L.append(fence(wrong, bfence) + "\n")
    wr = cap.get(f"{key}:bug-wrong", wrong + json.dumps(bug.get("payload", "")), lambda: bug["run_wrong"](wrong))
    L.append(wr["label"] + "\n")
    L.append(fence(wr["shown"], "text") + "\n")
    L.append(f"Fixed code ({bug['fixed_note']}):\n")
    L.append(fence(fixed, bug.get("fixed_fence", bfence)) + "\n")
    for prob in runners.static_check(bug.get("fixed_fence", bfence), fixed):
        PROBLEMS.append(f"{tag} bug fixed code: {prob}")
    fr = cap.get(f"{key}:bug-fixed", fixed + json.dumps(bug.get("payload", "")), lambda: bug["run_fixed"](fixed)) if bug.get("run_fixed") else None
    if fr is not None and fr.get("shown"):
        L.append("**Fixed output:**\n")
        L.append(fence(fr["shown"], "text") + "\n")
    L.append(checked_line(wr, bug.get("note", "")) + "\n")
    L.append(f"**Why:** {bug['why']}\n")
    lint(tag, "bug why", bug["why"])

    L.append("### Pun & challenge\n")
    L.append(f"- **Pun:** \"{ep['pun']}\"")
    L.append(f"- **Challenge:** {ep['challenge']}")
    L.append(f"- **Challenge answer:** {ep['answer']}\n")
    lint(tag, "challenge answer", ep["answer"])

    # ---- Shorts, built from the scene narration (same rules as the C++ generator)
    L.append(f"### Shorts for EP {n:02d}\n")
    narr = {i + 1: s["narr"] for i, s in enumerate(sc)}
    recap_s = list(ep["recap"])
    plan = [
        ("S1", f"What you will learn: {ep['title']}", [ep["hook"]] + sents(narr[1]) + sents(narr[2]) + recap_s, [1, 2]),
        ("S2", f"{ep['title']} in one minute", sents(narr[2]) + sents(narr[3]) + recap_s, [2, 3]),
        ("S3", ep.get("s3_title", "Inside the second file"), sents(narr[5]) + sents(ep["term_short"]) + recap_s, [5, 6]),
        ("S4", f"Bug of the Day: {bug['title']}", [f"Can you spot the bug in {ep['spoken']}?"] + sents(bug["narr"]) + sents(bug["why"]) + recap_s, [8]),
        ("S5", "Pun and challenge", [f"Can you {ep['task']} in {ep['spoken']}?", ep["pun"]] + sents(ep["challenge"]) + ["Write your answer in the comments."] + recap_s, [9, 10]),
    ]
    slug = re.sub(r"[^a-z0-9]", "", ep["title"].lower())
    used: set[str] = set()
    for sid, st, pool, frm in plan:
        while pool[0].strip() in used and len(pool) > 1:
            pool = pool[1:]
        used.add(pool[0].strip())
        body, w = [], 0
        for s in pool:
            if w >= 58:
                break
            body.append(s.strip())
            w += words(s)
        script = " ".join(body) + " Keep coding, says Xecxec!"
        tw = words(script)
        length = math.ceil(tw / 2) + 4
        if not 35 <= length <= 45:
            PROBLEMS.append(f"{tag} {sid}: {tw} words = {length}s; need 62-82 words")
        hook = body[0]
        if len(hook.split()) > 12:
            hook = hook.split(",")[0] if len(hook.split(",")[0].split()) <= 12 else " ".join(hook.split()[:10])
        for lv, code, msg in ste_lint.lint_text(script):
            if code == "TTS-CHAR":
                PROBLEMS.append(f"{tag} {sid}: {code}: {msg}")
        on = {"S2": ep["title"], "S4": "Bug of the Day"}.get(sid, st.replace("What you will learn: ", "")).upper()
        if len(on) > 45:
            PROBLEMS.append(f"{tag} {sid}: on-screen text over 45 characters: {on}")
        extra = {"S1": "#beginners", "S2": "#coding", "S3": "#learntocode", "S4": "#bugfix", "S5": "#codingchallenge"}[sid]
        L.append(f"**{sid} · {st}** — {mmss(length)} · built from scene{'s' if len(frm) > 1 else ''} {', '.join(map(str, frm))}")
        L.append(f"- **Hook (first 1.5s):** \"{hook}\"")
        L.append(f"- **Script:** {script}")
        L.append(f"- **On-screen text:** {on}")
        L.append(f"- **Caption + hashtags:** {st}. #{course['hashtag']} #kodingkonkani #{slug} {extra}\n")
    return "\n".join(L)


def build(course_key: str, cap: Captures) -> tuple[Path, str]:
    m = importlib.import_module(f"{course_key}_m00")
    course, mod, eps = m.COURSE, m.MODULE, m.EPISODES
    head = [f"# {course['name']} Module {mod['id']} — {mod['name']}\n",
            f"Pilot: episode {eps[0]['n']} of module {mod['id']} (episodes {mod['range']}) · {mod['colours']} · "
            f"{course['intro_line']} Every output and error below comes from a real run unless its **Checked** line says "
            "\"written, not run\". Narration follows docs/cpp-bible/STE.md. "
            f"Treatment: docs/pilots/treatments/{course['key']}.md.\n"]
    body = [build_episode(course, mod, ep, cap) for ep in eps]
    return ROOT / "docs" / course["bible"] / "m00.md", "\n".join(head + body)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("courses", nargs="*", default=COURSES)
    ap.add_argument("--check", action="store_true", help="compare with docs/ and write nothing")
    ap.add_argument("--live", action="store_true", help="run every live tool again")
    a = ap.parse_args()
    cap = Captures(a.live)
    rc = 0
    for c in a.courses:
        if c not in COURSES:
            raise SystemExit(f"unknown course {c!r}; use {', '.join(COURSES)}")
        print(f"== {c}")
        PROBLEMS.clear()
        path, text = build(c, cap)
        for p in PROBLEMS:
            print("PROBLEM", p)
        rc |= 1 if PROBLEMS else 0
        if a.check:
            old = path.read_text(encoding="utf-8") if path.exists() else ""
            if old != text:
                rc = 1
                print(f"DIFFERS {path.relative_to(ROOT)}:")
                print("\n".join(list(difflib.unified_diff(old.split("\n"), text.split("\n"), "docs", "built", lineterm=""))[:60]))
            else:
                print(f"same as {path.relative_to(ROOT)}")
        elif not PROBLEMS:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"wrote {path.relative_to(ROOT)}")
    if not a.check:
        cap.save(a.courses)
    return rc


if __name__ == "__main__":
    sys.exit(main())
