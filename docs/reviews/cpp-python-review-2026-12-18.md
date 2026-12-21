# C++ and Python course review, 18 December 2026

This review checks the C++ and Python courses against what the C course taught us: the defect list in `docs/EP19-ONWARDS.md`, the pilot reviews in this folder, and the ops notes on branch `feat/lemo-ep001-cpp-pilot` (`docs/LESSONS-LEARNED.md`, which is not on `main` yet). Nothing was rendered.

## What passes

| Check | C | C++ | Python |
|---|---|---|---|
| Every code sample compiles or runs and matches the Bible | not rerun | 90 episodes, 360 checks, 0 failed (g++ 13.3) | 90 episodes, 0 problems (Python 3.13) |
| Preflight / STE lint errors | not rerun | 0 errors, 174 passive-voice warnings | 0 errors |
| `validate_episodes` | 86, 0 failures | 90, 0 failures | 90, 0 failures |
| `check_render_ready` | n/a | 90, 0 problems | no Python version of this check |
| On-screen text (markdown leaks, symbols) | clean | clean | clean |
| Puns fit the card | all fit | all fit (EP5 fixed here) | all fit |
| Outro shows a title | 86 of 86 | 90 of 90 | 90 of 90 |
| Labels cut at 28px | 13 (unchanged) | 0 | 0 |
| Shorts: 5 per episode, one scene each | yes | yes | yes |

## What this branch fixes

### Both courses
- **The render checks only ever read the C course.** `check_onscreen_text`, `check_short_visuals`, `check_puns`, `check_outro_titles`, `scan_label_overflow` and `check_short_steps` now read the course from `KK_LANG` (`c`, `cpp` or `python`), like `validate_episodes` already did. Run them as `KK_LANG=python node scripts/check_puns.mts`.
- **Three of those checks did not start at all.** `src/compositions/sceneProps.ts` imported `../lib/episode` with no extension, so Node failed with `ERR_MODULE_NOT_FOUND`. This also hit the C course.

### Python
- **Dunder names vanished on screen.** The markdown cleaner treated `__init__`, `__main__`, `__str__` and `__enter__` as bold text and printed `init`, `main`. It hit EP57, EP62 to EP68 and EP78. The cleaner now strips `__x__` only when the text inside has a space. C and C++ have no `__x__` text, so they do not change.
- **The narrator would have read code symbols aloud.** `spoken()` in `scripts/python_bible/gen.py` now says dictionary literals, comprehensions, `>=`, `<=`, `<10`, `>10.2f`, `|`, `&`, `-`, spaced `**` and a lone `_` as words. That fixes EP11, EP20, EP34, EP35, EP36, EP38, EP50, EP84 and EP89. EP85's terminal line said `data/log.txt`. It now says "data slash log dot txt". Only narration changed. The on-screen text is the same.
- **Two challenge sentences ran past 20 words** after the symbols became words (EP11, EP50). Each is now two sentences.
- **EP3 Short S3 card repeated the hook** ("Which line prints?"). The card now reads `AGE 17: IF OR ELSE?`, so it adds something, as the C rule asks.
- **`py_enrich.py` wrote a different set order on every run** (seen in EP35's memory cells), because it iterated a Python set. It now keeps the order the Bible printed, so rerunning the pipeline gives no diff.

### C++
- **EP5 pun was 121 characters** and dropped to the smallest card size (56px). It is now "An uninitialised variable walks into a bar. What will you have? Whatever was there before." It fits at a normal size. The Bible, metadata and EP5 Short S5 script were regenerated.

## Still open

1. **Python videos are short.** *Update 21 Dec 2026: done on `feat/python-longer-scripts`. Python now uses the C++ pace (1.35), and narration averages 617 words (544 to 711).* Narration averages 453 words an episode (379 to 553). The Python EP5 pilot ran 164 seconds for 439 words, about 160 words a minute. At the course target of 125 to 135 words a minute, most Python episodes run 2.7 to 3.5 minutes. C++ averages 633 words and has its own slower pace (`pacingOverrides.cpp.lengthScale` 1.35). Python has no override. This is Atreya's decision (see the PR).
2. **35 Python Short hooks are longer than 12 words.** C++ has none, because `cpp_bible_export.py` enforces the limit. The C course has 15. The hook is the first sentence of the Short script, so shortening it means rewriting that sentence.
3. **`render_all.mts` only knows C++.** Python has no "render all" path and no `check_render_ready` equivalent.
4. **`docs/LESSONS-LEARNED.md` is only on `feat/lemo-ep001-cpp-pilot`,** with no pull request. It holds the Windows render setup notes (Python 3.12 venv, `av<17`, MSYS2 g++ before MinGW 6.3, one render at a time).
5. **Python terminal lines still read file names with underscores** (`age_next dot py`). The C course does the same, so this was left alone.

## How to repeat this review

```bash
python3 scripts/check_cpp.py
python3 scripts/preflight_cpp.py
python3 scripts/cpp_bible_export.py
python3 scripts/check_py.py docs/python-bible/m*.md
python3 scripts/ste_lint_py.py docs/python-bible/m*.md
node scripts/check_render_ready.mts --lang cpp
for L in c cpp python; do
  KK_LANG=$L node scripts/validate_episodes.mts
  KK_LANG=$L node scripts/check_onscreen_text.mts
  KK_LANG=$L node scripts/check_short_visuals.mts
  KK_LANG=$L node scripts/check_puns.mts
  KK_LANG=$L node scripts/check_outro_titles.mts
  KK_LANG=$L node scripts/scan_label_overflow.mts
done
npx tsc --noEmit
npx eslint src
```
