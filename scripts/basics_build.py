#!/usr/bin/env python3
"""Builds the "Programming basics" 2-hour video from its script.

Source of truth: docs/basics-course/chNN.md (one file per chapter; format in docs/basics-course/README.md).
Output: episodes-basics/epNNN.json (what Remotion renders), docs/basics-course/PLAN.md (words and times) and
out/basics/code/ (every sample program as a file, not committed).

It also runs every code sample and compares the real output with the script, and checks that every text fits its
card. Any problem stops the build with exit code 1 and nothing is written.

Usage: python scripts/basics_build.py            check and write
       python scripts/basics_build.py --check    check only
Standard library only.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "basics-course"
OUT = ROOT / "episodes-basics"
PALETTE = {
    "peach": "#FFD8BE", "tomato": "#FF6F59", "pastelBlue": "#BFD7FF", "cream": "#FFF4EC", "apricot": "#FFB88A",
    "mint": "#B8F2D0", "darkBlue": "#1E2A4A", "butter": "#FFE58A", "lilac": "#D9C9FF",
}
# Same pairs as src/theme/modules.ts (index = module number).
MODULE_COLOURS = [
    ("peach", "tomato"), ("pastelBlue", "tomato"), ("cream", "apricot"), ("mint", "darkBlue"), ("butter", "darkBlue"),
    ("lilac", "tomato"), ("peach", "darkBlue"), ("pastelBlue", "apricot"), ("lilac", "darkBlue"), ("cream", "tomato"),
    ("mint", "tomato"), ("apricot", "darkBlue"),
]
TEMPLATES = {
    "title": "title-card", "points": "concept-slide", "picture": "concept-slide", "flow": "concept-slide",
    "table": "concept-slide", "boxes": "memory-boxes", "code": "code-explain", "terminal": "terminal",
    "bug": "bug-of-the-day", "joke": "pun-card", "challenge": "challenge", "bars": "algorithm-bars", "end": "outro",
}
SFX = {
    "title": ["thud", "claw-click"], "points": ["pop"], "picture": [], "flow": ["pop"], "table": ["pop"], "boxes": ["pop"],
    "code": ["key-tick", "marker-swipe"], "terminal": ["key-tick", "ding"], "bug": ["buzzer", "ding"], "joke": ["rimshot"],
    "challenge": ["pop"], "bars": ["pop"], "end": ["chime"],
}
MAX_CODE_COLS = 35  # characters on one row of the code panel at 40px
MAX_CODE_ROWS = 11
TRANSITION_SEC = 0.4

# Narration time, fitted on 17 rendered C++ episodes (review of 26 Dec 2026, Piper en_US-ryan-high at lengthScale 1.35):
# seconds of speech = 0.0672 x letters + 0.543 x sentences. Every one of the 17 came within 7 s of its real length.
FIT_SCALE, SEC_PER_LETTER, SEC_PER_SENTENCE = 1.35, 0.0672, 0.543
SCENE_PAUSE_SEC, BUG_PAUSE_SEC = 0.7, 1.0  # scripts/render_episode_audio.py

CUE = re.compile(r"\[(HL|TRACK)\s+([^\]]*)\]")


@dataclass
class Scene:
    id: int
    kind: str
    arg: str
    bullets: list[str] = field(default_factory=list)
    card: str = ""
    labels: list[str] = field(default_factory=list)
    table: list[list[str]] = field(default_factory=list)
    fences: dict[str, str] = field(default_factory=dict)
    why: str = ""
    say: str = ""


@dataclass
class Chapter:
    number: int
    title: str
    youtube: str
    module: int
    goals: list[str]
    scenes: list[Scene]


problems: list[str] = []
SAMPLES: list[tuple[str, str]] = []


def parse(path: Path) -> Chapter:
    lines = path.read_text(encoding="utf-8").splitlines()
    head = re.match(r"# Chapter (\d+) · (.+)", lines[0])
    if not head:
        sys.exit(f"{path.name}: line 1 must be '# Chapter N · Title'")
    meta: dict[str, str] = {}
    scenes: list[Scene] = []
    fence: str | None = None
    buf: list[str] = []
    say: list[str] = []

    def close() -> None:
        if scenes:
            scenes[-1].say = re.sub(r"\s+", " ", " ".join(say)).strip()
        say.clear()

    for n, line in enumerate(lines[1:], 2):
        if fence is not None:
            if line.startswith("```"):
                scenes[-1].fences[fence] = "\n".join(buf)
                fence, buf = None, []
            else:
                buf.append(line)
            continue
        m = re.match(r"## (\d+) · (\w+)\s*(.*)", line)
        if m:
            close()
            if m[2] not in TEMPLATES:
                sys.exit(f"{path.name}:{n}: unknown scene kind '{m[2]}'")
            scenes.append(Scene(int(m[1]), m[2], m[3].strip()))
            continue
        if not scenes:
            m = re.match(r"(\w+): (.+)", line)
            if m:
                meta[m[1]] = m[2]
            continue
        s = scenes[-1]
        if line.startswith("```"):
            fence = line[3:].strip()
        elif line.startswith("- "):
            s.bullets.append(line[2:].strip())
        elif line.startswith("> "):
            s.card = line[2:].strip()
        elif line.startswith("Label: "):
            s.labels.append(line[7:].strip())
        elif line.startswith("Why: "):
            s.why = line[5:].strip()
        elif line.startswith("|"):
            if not re.fullmatch(r"[|\-\s:]+", line):
                s.table.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif line.strip():
            say.append(line.strip())
    close()
    return Chapter(int(head[1]), head[2].strip(), meta["YouTube"], int(meta["Colours"]),
                   [g.strip() for g in meta["Goals"].split(";")], scenes)


# ---------------------------------------------------------------- timing

def load_pacing() -> dict:
    cfg = json.loads((ROOT / "config" / "voice.json").read_text(encoding="utf-8"))
    return {**cfg["pacing"], **cfg["pacingOverrides"]["basics"]}


def spoken(text: str) -> str:
    return re.sub(r"\s+", " ", CUE.sub(" ", text)).strip()


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", spoken(text)) if s]


def seconds(scene: Scene, pacing: dict) -> float:
    letters = len(re.findall(r"[A-Za-z0-9]", spoken(scene.say)))
    n = len(sentences(scene.say))
    speech = (SEC_PER_LETTER * letters + SEC_PER_SENTENCE * n) * pacing["lengthScale"] / FIT_SCALE
    return speech + max(0, n - 1) * pacing["sentencePauseSec"] + (BUG_PAUSE_SEC if scene.kind == "bug" else SCENE_PAUSE_SEC)


# ---------------------------------------------------------------- code samples

HARNESS = """import builtins, runpy, sys
def _input(prompt=""):
    sys.stdout.write(str(prompt))
    line = sys.stdin.readline()
    if not line:
        raise EOFError("the script gives too few typed answers")
    sys.stdout.write(line)
    return line.rstrip("\\n")
builtins.input = _input
runpy.run_path(sys.argv[1], run_name="__main__")
"""


def run_code(name: str, source: str, typed: str, harness: bool) -> tuple[str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / name).write_text(source + "\n", encoding="utf-8")
        (Path(tmp) / "_harness.py").write_text(HARNESS, encoding="utf-8")
        cmd = [sys.executable, "-X", "utf8"] + (["_harness.py", name] if harness else [name])
        try:
            r = subprocess.run(cmd, cwd=tmp, input=typed + "\n" if typed else "", capture_output=True, text=True,
                               encoding="utf-8", timeout=10)
        except subprocess.TimeoutExpired:
            return "", "TIMEOUT"
    return r.stdout.rstrip("\n"), re.sub(r'File "[^"]*[/\\]', 'File "', r.stderr)


def tidy(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.strip("\n").split("\n"))


def check_code(ch: Chapter) -> int:
    """Runs every sample. Scenes with the same file name are parts of one program; the last part carries the output."""
    parts: dict[str, list[Scene]] = {}
    count = 0
    for s in ch.scenes:
        if s.kind == "code":
            parts.setdefault(s.arg, []).append(s)
        elif s.kind == "bug":
            count += 2
            where = f"ch{ch.number:02d} scene {s.id} ({s.arg})"
            _, err = run_code(s.arg, s.fences["wrong"], s.fences.get("typed", ""), False)
            # A bug without an error message shows its wrong output instead: the text on the card is then free.
            for line in [] if "output" in s.fences else s.fences["error"].split("\n"):
                if line.strip() and err != "TIMEOUT" and line.strip() not in err:
                    problems.append(f"{where}: the real error does not contain: {line.strip()!r}\n{err}")
            if "output" in s.fences:
                out, _ = run_code(s.arg, s.fences["wrong"], s.fences.get("typed", ""), True)
                if tidy(out) != tidy(s.fences["output"]):
                    problems.append(f"{where}: wrong code prints {out!r}")
            typed = s.fences.get("typedfixed", "2" if "input(" in s.fences["fixed"] else "")
            _, err = run_code(s.arg, s.fences["fixed"], typed, False)
            if err:
                problems.append(f"{where}: the fixed code fails: {err}")
    for name, scenes in parts.items():
        count += 1
        last = scenes[-1]
        if "expecterror" in last.fences:  # a broken program, shown on purpose
            _, err = run_code(name, last.fences["python"], "", False)
            if last.fences["expecterror"].strip() not in err:
                problems.append(f"ch{ch.number:02d} {name}: expected {last.fences['expecterror']}")
            continue
        out, err = run_code(name, "\n".join(s.fences["python"] for s in scenes), last.fences.get("typed", ""), True)
        # ```run is the full output of a long program: checked, but not drawn on the code scene.
        if err or tidy(out) != tidy(last.fences.get("run", last.fences.get("output", ""))):
            problems.append(f"ch{ch.number:02d} {name}: real output differs from the script\n--- real\n{out}\n{err[-400:]}")
        SAMPLES.append((f"ch{ch.number:02d}_{name}", "\n\n".join(s.fences["python"].strip("\n") for s in scenes) + "\n"))
        # A terminal scene that names this file may only show lines that the program really prints.
        for s in ch.scenes:
            if s.kind == "terminal" and s.arg == name:
                for line in s.fences["terminal"].split("\n"):
                    if not line.startswith("$ ") and line not in tidy(out).split("\n"):
                        problems.append(f"ch{ch.number:02d} scene {s.id}: {name} does not print {line!r}")
    return count


# ---------------------------------------------------------------- scenes to engine props

def limit(where: str, what: str, text: str, n: int) -> str:
    if len(text) > n:
        problems.append(f"{where}: {what} has {len(text)} characters (max {n}): {text}")
    return text


def split2(where: str, text: str) -> tuple[str, str]:
    if " | " not in text:
        problems.append(f"{where}: expected 'left | right': {text}")
        return text, ""
    a, b = text.split(" | ", 1)
    return a.strip(), b.strip()


def picture(where: str, bullets: list[str]) -> dict:
    """A row of 2 to 4 stations; a token travels along them and changes at each stop."""
    n = len(bullets)
    if not 2 <= n <= 4:
        problems.append(f"{where}: a picture needs 2 to 4 lines")
    w = 12 // n
    objects, steps = [], []
    for i, b in enumerate(bullets):
        station, token = split2(where, b)
        limit(where, "station", station, 26)
        limit(where, "token", token, 34)
        at = round(0.12 + i * 0.76 / n, 3)
        objects.append({"id": f"s{i}", "shape": "card", "text": station, "colour": "cream", "col": i * w, "row": 3, "w": w, "h": 2})
        objects.append({"id": f"t{i}", "shape": "box", "text": token, "colour": "butter" if i < n - 1 else "mint",
                        "col": i * w, "row": 1, "w": w, "h": 1})
        steps.append({"t": round(0.01 + i * 0.02, 3), "do": "show", "target": f"s{i}"})
        steps.append({"t": at, "do": "show", "target": f"t{i}"})
        steps.append({"t": at, "do": "stamp", "target": f"t{i}", "sfx": "ding" if i == n - 1 else "pop"})
        steps.append({"t": at, "do": "glow", "target": f"s{i}"})
        if i:
            steps.append({"t": round(at - 0.025, 3), "do": "move", "target": f"t{i - 1}", "to": [i * w, 1], "sfx": "whoosh"})
            steps.append({"t": at, "do": "hide", "target": f"t{i - 1}"})
    steps.sort(key=lambda s: s["t"])
    return {"objects": objects, "steps": steps}


def labels(say: str) -> dict[str, str]:
    """Explanation card for each code line: the first sentence that the narrator says about it. The engine can derive these
    too, but it keeps the last one, and a loop comes back to the same line (the answer of a quiz would show early)."""
    out: dict[str, str] = {}
    parts = re.split(r"\[HL (\d+)\]", say)
    for line, text in zip(parts[1::2], parts[2::2]):
        said = sentences(text)
        if said and line not in out:
            out[line] = said[0] if len(said[0]) <= 140 else said[0][:139] + "…"
    return out


def code_lines(where: str, source: str, rows: int = MAX_CODE_ROWS, cols: int = MAX_CODE_COLS) -> None:
    lines = source.split("\n")
    if len(lines) > rows:
        problems.append(f"{where}: {len(lines)} code lines (max {rows})")
    for line in lines:
        limit(where, "code line", line, cols)


def props_for(ch: Chapter, s: Scene) -> tuple[dict, str]:
    """Extra JSON fields of the scene, and a one-line description of what is on screen."""
    where = f"ch{ch.number:02d} scene {s.id} ({s.kind})"
    card = None
    if s.card and s.kind in ("points",):
        title, body = split2(where, s.card)
        rows = -(-len(title) // 19) * 1.0 + -(-len(body) // (21 if len(body) > 70 else 18)) * 1.3
        if rows > 8.6:
            problems.append(f"{where}: the card is too full, shorten the title or the text")
        card = {"title": limit(where, "card title", title, 24), "body": limit(where, "card text", body, 100)}
    match s.kind:
        case "title":
            return {"props": {"title": limit(where, "title", ch.title, 48), "sticker": f"CHAPTER {ch.number}", "moduleLabel": None}}, ch.title
        case "points":
            if not 1 <= len(s.bullets) <= 4:
                problems.append(f"{where}: needs 1 to 4 lines")
            lines = [limit(where, "line", b, 70) for b in s.bullets]
            return {"props": {"lines": lines, "analogy": card}}, " / ".join(lines)
        case "picture":
            return {"props": {"lines": [], "illustration": picture(where, s.bullets)}}, " -> ".join(s.bullets)
        case "flow":
            if not 2 <= len(s.bullets) <= 4:
                problems.append(f"{where}: needs 2 to 4 steps")
            steps = []
            longest = {2: 20, 3: 13, 4: 8}.get(len(s.bullets), 8)  # a longer word breaks in two on the card
            for i, b in enumerate(s.bullets):
                label, detail = split2(where, b)
                for word in label.split():
                    limit(where, "step word", word, longest)
                steps.append({"id": f"f{i}", "label": limit(where, "step", label, 22), "detail": limit(where, "detail", detail, 52)})
            return {"diagram": {"kind": "flow", "steps": steps}}, " -> ".join(s.bullets)
        case "table":
            headers, *rows = s.table
            if not 1 <= len(rows) <= 7 or any(len(r) != len(headers) for r in rows):
                problems.append(f"{where}: table must be even, with 1 to 7 rows")
            for r in rows:
                for c in r:
                    limit(where, "cell", c, 104 // len(headers))
            return {"diagram": {"kind": "table", "headers": headers, "rows": rows}}, "Table: " + ", ".join(headers)
        case "boxes":
            frames = []
            if len(s.bullets) > 6 or len(s.labels) != len(s.bullets):
                problems.append(f"{where}: needs 1 to 6 '- ' lines, each with a 'Label:' line before it")
            for text, label in zip(s.bullets, s.labels):
                cells = []
                for i, part in enumerate(text.split(" | ")):
                    mark = part.startswith("*")
                    name, sep, value = part.lstrip("*").partition("=")
                    cell: dict = {"name": name, "value": value} if sep else {"value": name, "index": i}
                    limit(where, "box value", cell["value"], 18)
                    if mark:
                        cell["mark"] = "hl"
                    cells.append(cell)
                frames.append({"label": limit(where, "label", label, 80), "groups": [{"cells": cells}]})
            return {"memory": {"frames": frames}}, " / ".join(s.labels)
        case "code":
            source = s.fences["python"]
            output = s.fences.get("output")
            code_lines(where, source)
            hl = [int(m[2]) for m in CUE.finditer(s.say) if m[1] == "HL"]
            if not hl or any(not 1 <= h <= source.count("\n") + 1 for h in hl):
                problems.append(f"{where}: [HL n] cues missing or outside the code: {hl}")
            code = {"file": s.arg, "source": source}
            props = {"lang": "python", "command": f"python {s.arg}", "labels": labels(s.say)}
            if output:
                code["output"] = props["output"] = output
            return {"code": code, "props": props}, f"Code: {s.arg}"
        case "terminal":
            lines = []
            if s.fences["terminal"].count("\n") >= 10:
                problems.append(f"{where}: more than 10 terminal lines")
            for line in s.fences["terminal"].split("\n"):
                kind = "input" if line.startswith("$ ") else "error" if line.startswith("! ") else "output"
                lines.append({"text": line if kind == "output" else line[2:], "kind": kind})
            return {"props": {"lines": lines}}, "Terminal"
        case "bug":
            wrong, fixed, error = s.fences["wrong"], s.fences["fixed"], s.fences["error"]
            code_lines(where, wrong, 6, 39)
            code_lines(where, fixed, 6, 39)
            pairs = list(zip(wrong.split("\n"), fixed.split("\n")))
            diff = next((i + 1 for i, (a, b) in enumerate(pairs) if a != b), 1)
            shown = [x for x in error.split("\n") if x.strip()]
            nums = [int(x) for x in re.findall(r"line (\d+)", error)]
            limit(where, "why", s.why, 170)
            return {
                "bug": {"wrong": wrong, "error": error, "fixed": fixed, "why": s.why},
                "props": {
                    "wrongCode": wrong, "fixedCode": fixed, "error": error, "errorOverride": {"lines": shown}, "why": s.why,
                    "wrongIsCode": True, "fixedIsCode": True, "lang": "python", "command": f"python {s.arg}",
                    "culprit": {"wrong": nums[-1] if nums else diff, "fixed": diff},
                },
            }, f"Bug: {s.arg}"
        case "joke":
            return {"props": {"pun": limit(where, "joke", s.card, 120)}}, s.card
        case "challenge":
            return {"props": {"task": limit(where, "task", s.card, 110)}}, s.card
        case "bars":
            trace = []
            for i, b in enumerate(s.bullets, 1):
                step: dict = {"step": i, "array": [int(x) for x in b.split(" | ")[0].split()]}
                for extra in b.split(" | ")[1:]:
                    key, *nums = extra.split()
                    step[key] = [int(x) for x in nums]
                    if key == "compare" and len(nums) == 1:  # the engine wants a pair; one bar is the same bar twice
                        step[key] *= 2
                trace.append(step)
            return {"trace": trace}, "Bars"
        case "end":
            return {"props": {"nextEp": ch.number + 1, "finaleLine": limit(where, "last line", s.card, 40)}}, s.card
    raise AssertionError(s.kind)


def check_say(ch: Chapter, s: Scene) -> None:
    where = f"ch{ch.number:02d} scene {s.id}"
    text = spoken(s.say)
    if not text:
        problems.append(f"{where}: no narration")
    bad = re.findall(r"[=*/%_(){}<>\"#+\[\]\d;—]|\bRs\b", text)
    if bad:
        problems.append(f"{where}: the narrator cannot read {sorted(set(bad))}; write it in words")
    for x in sentences(text):
        if len(x.split()) > 24:
            problems.append(f"{where}: sentence has {len(x.split())} words (max 24): {x}")


def stamp(sec: float) -> str:
    s = int(sec)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def main() -> int:
    pacing = load_pacing()
    chapters = [parse(p) for p in sorted(SRC.glob("ch[0-9][0-9].md"))]
    episodes, rows, samples = [], [], 0
    total = 0.0
    for want, ch in enumerate(chapters, 1):
        if ch.number != want:
            problems.append(f"chapter {ch.number} is out of order")
        samples += check_code(ch)
        start, scenes, bug = 0.0, [], None
        for i, s in enumerate(ch.scenes, 1):
            if s.id != i:
                problems.append(f"ch{ch.number:02d}: scene {s.id} should be number {i}")
            check_say(ch, s)
            extra, screen = props_for(ch, s)
            sec = round(seconds(s, pacing), 1)
            if sec > 60:
                problems.append(f"ch{ch.number:02d} scene {s.id}: {sec:.0f} s (max 60); split the scene")
            if s.kind == "bug":
                if bug:
                    problems.append(f"ch{ch.number:02d}: only one bug scene for each chapter (the music rule needs it)")
                bug = extra["bug"]
            scenes.append({"id": s.id, "template": TEMPLATES[s.kind], "startSec": round(start, 1), "lengthSec": sec,
                           "onScreen": screen, "animation": s.kind, "sfx": SFX[s.kind], "narration": s.say, **extra})
            start += sec - (TRANSITION_SEC if i < len(ch.scenes) else 0)
        words = sum(len(spoken(s.say).split()) for s in ch.scenes)
        bg, accent = MODULE_COLOURS[ch.module]
        none = "No bug in this chapter."
        cards = {s.kind: s.card for s in ch.scenes}
        episodes.append({
            "lang": "basics", "ep": ch.number, "title": ch.title, "module": ch.module, "lengthSec": round(start),
            "colours": {"bg": PALETTE[bg], "accent": PALETTE[accent]}, "learningGoals": ch.goals,
            "youtube": {"title": ch.youtube, "description": ch.youtube, "chapters": [{"t": "0:00", "label": ch.youtube}],
                        "tags": ["programming basics"], "thumbnail": {"text": ch.title.upper(), "visual": "", "pose": ""}},
            "scenes": scenes, "bug": bug or {k: none for k in ("wrong", "error", "fixed", "why")},
            "pun": cards.get("joke") or "No joke in this chapter.", "challenge": cards.get("challenge") or "No challenge.",
            "challengeAnswer": "See the scene after the challenge.", "shorts": [],
        })
        rows.append(f"| {ch.number} | {ch.title} | {ch.youtube} | {stamp(total)} | {stamp(start)} | {words:,} | {len(ch.scenes)} |")
        total += start
        print(f"ch{ch.number:02d} {words:5d} words {stamp(start):>6}  {words / start * 60:.0f} wpm  {ch.title}")
    all_words = sum(len(spoken(s.say).split()) for c in chapters for s in c.scenes)
    print(f"TOTAL {all_words} words, {stamp(total)}, {samples} code samples run on Python {sys.version.split()[0]}")
    if problems:
        print("\n".join(f"PROBLEM {p}" for p in problems))
        print(f"{len(problems)} problems. Nothing was written.")
        return 1
    if "--check" not in sys.argv:
        OUT.mkdir(exist_ok=True)
        for e in episodes:
            (OUT / f"ep{e['ep']:03d}.json").write_text(json.dumps(e, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        code_dir = ROOT / "out" / "basics" / "code"
        code_dir.mkdir(parents=True, exist_ok=True)
        for name, source in SAMPLES:
            (code_dir / name).write_text(source, encoding="utf-8", newline="\n")
        (SRC / "PLAN.md").write_text(
            "# Chapter plan\n\nMade by `scripts/basics_build.py`. Do not edit this file.\n\n"
            f"Estimated total: **{stamp(total)}**, {all_words:,} spoken words. The real length comes from the narrator and can differ by a few minutes.\n\n"
            "| Chapter | Title | YouTube chapter | Starts at | Length | Words | Scenes |\n| --- | --- | --- | --- | --- | --- | --- |\n"
            + "\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        print(f"Wrote {len(episodes)} chapters to episodes-basics/ and docs/basics-course/PLAN.md")
    print("0 problems")
    return 0


if __name__ == "__main__":
    sys.exit(main())
