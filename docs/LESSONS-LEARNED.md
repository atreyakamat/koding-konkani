# Lessons learned: run checklist (Windows 11 PC, 15.4 GB RAM)

Tick every line before you start a render session. Linked from the run guides for the C, C++ and Python courses.

- [ ] **Python 3.12 for the `.venv`, not 3.13.** Python 3.13 failed to start on this PC. Make it with `py -3.12 -m venv .venv`, then `.venv\Scripts\python.exe -m pip install -r scripts\requirements.txt`.
- [ ] **`av<17` is pinned in `scripts/requirements.txt`.** av 17 clashes with faster-whisper (`open() got an unexpected keyword argument 'metadata_errors'`). Check with `.venv\Scripts\python.exe -m pip list`. The venv here has av 16.1.0. Fix: `pip install "av<17"`.
- [ ] **Windows socket drops are retried once.** `ERR_NO_BUFFER_SPACE` or a socket error in a smoke render is a dropped browser socket. `smoke_render.mts` retries once by itself. If it still fails, re-run only that episode. Do not retry in a loop.
- [ ] **Out of memory (OOM).** Close Chrome and other heavy apps. Run one render job at a time. 4K long videos and Short S5 were killed on 15.4 GB. Use the 1080p-only fallback: `npm run cpp:render -- --1080 <ep>` (long video 1920x1080, `<ep>-1080.mp4`). The queue also lowers concurrency by itself above the RAM limit. If a run is killed, run the same command again: finished files are skipped.
- [ ] **STE lint script names.** C and C++ use `scripts/ste_lint.py` (for example `python scripts/ste_lint.py "Some narration text."`). Python uses `scripts/ste_lint_py.py` (for example `python scripts/ste_lint_py.py docs/python-bible/m*.md`). There is no plain `ste_lint` command.
- [ ] **g++ must be the MSYS2 one.** `C:\msys64\ucrt64\bin` must come before `C:\MinGW\bin` on PATH. MinGW g++ 6.3.0 is found first otherwise, and `check_cpp.py` reports four false COMPILE-ERROR lines for EP 01. Check with `g++ --version` (expect 16.x).
- [ ] **Compile and run the code samples before any render.** `python scripts/check_cpp.py` (C++), `python scripts/check_c.py` (C), `python scripts/check_py.py docs/python-bible/m*.md` (Python). Expect no problems.
- [ ] **Run `npm run system:check` first.** It checks the venv, `av<17`, the g++ version (an old MinGW g++ is named in the fix line), FFmpeg, the voice files and free disk.
- [ ] **Renders go to `out/` only.** Nothing is uploaded. No `.env` or credentials. Never push to `main`.
