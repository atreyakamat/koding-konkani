#!/usr/bin/env python3
"""Preflight check of the pilot episodes of the new courses (docs/<course>-bible/m00.md).

It runs the same episode checks as scripts/preflight_cpp.py (11 scenes, times, STE lint, cues,
illustration JSON, two code files with expected output, bug section, 5 Shorts of 35-45 seconds),
with the code-fence language and the file-name rule of each course. Read-only. No network.

Usage: python scripts/preflight_pilots.py [java docker kubernetes jenkins sonarqube]
Exit code 1 on any ERROR. Passive-voice warnings do not stop a render.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preflight_cpp as pf  # noqa: E402

ROOT = HERE.parent
# course -> (Bible folder, fence languages of a code file, file-name pattern without the extension)
PILOTS = {
    "java": ("java-bible", ("java",), r"[A-Za-z]+"),
    "docker": ("docker-bible", ("dockerfile",), r"[A-Za-z]+"),
    "kubernetes": ("kubernetes-bible", ("yaml",), r"[A-Za-z]+"),
    "jenkins": ("jenkins-bible", ("groovy",), r"[A-Za-z]+"),
    # sonar-project.properties is the name the scanner looks for, so a hyphen is allowed here.
    "sonarqube": ("sonarqube-bible", ("yaml", "properties"), r"[A-Za-z]+(?:-[A-Za-z]+)*"),
}


def main() -> int:
    picks = sys.argv[1:] or list(PILOTS)
    total_err = total_warn = 0
    for course in picks:
        if course not in PILOTS:
            print(f"unknown course {course!r}; use {', '.join(PILOTS)}")
            return 2
        folder, fences, name_re = PILOTS[course]
        pf.CODE_FENCES = fences
        pf.FILE_NAME_OK = re.compile(name_re)
        # Treatment first (docs/pilots/METHOD.md): every pilot needs its treatment with an 11-row shot list.
        treat = ROOT / "docs" / "pilots" / "treatments" / f"{course}.md"
        if not treat.exists():
            print(f"ERROR {course}: {treat.relative_to(ROOT)} is missing (write the treatment before the script)")
            total_err += 1
        else:
            rows = re.findall(r"^\| (\d+) \|", treat.read_text(encoding="utf-8"), flags=re.M)
            if [int(r) for r in rows] != list(range(1, 12)):
                print(f"ERROR {course}: the shot list in {treat.name} must have one row per scene, 1 to 11 (found {rows})")
                total_err += 1
        path = ROOT / "docs" / folder / "m00.md"
        if not path.exists():
            print(f"ERROR {course}: {path.relative_to(ROOT)} is missing")
            total_err += 1
            continue
        parts = re.split(r"^## EP (\d+) — (.+)$", path.read_text(encoding="utf-8"), flags=re.M)
        for i in range(1, len(parts) - 2, 3):
            ep, title, body = int(parts[i]), parts[i + 1].strip(), parts[i + 2]
            warns: list[str] = []
            errs = pf.check_episode(ep, title, body, warns)
            total_err += len(errs)
            total_warn += len(warns)
            print(f"{course} EP {ep:02d} {title}: {'ok' if not errs else str(len(errs)) + ' ERRORS'}"
                  f"{' (' + str(len(warns)) + ' warnings)' if warns else ''}")
            for e in errs:
                print("   ERROR", e)
            for w in warns:
                print("   warn ", w)
    print(f"\nerrors: {total_err}, warnings: {total_warn}")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
