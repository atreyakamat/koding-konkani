# 4K masters EP41–50: PROVISIONAL (not reviewed)

Rendered on 2026-11-05 from `83248dd` (fix pass 4 content + concurrency 2 + the check_c allow-list for EP41 and EP48). Local report, not pushed.
**Every file below is PROVISIONAL: it passed the automatic QA only, nobody has watched it.**

QA rules (same as EP01–19): −16 LUFS ±1; true peak PASS below −1.5 dBTP (WARN −1.5 to −1.0, FAIL above −1.0); no black frames in the long video;
AAC 320 kbps; long 3840×2160 and Shorts 1080×1920 at 30 fps. Result: **10 of 10 episodes PASS, 60 of 60 files PASS, no WARN, no retries needed.**
Worst long-video true peak: −1.66 dBTP (EP43). Loudness −15.99 to −16.03 LUFS on the long videos.

## History
- 4 Nov 23:55: first start killed after 66 frames (Claude Code's memory guard, concurrency 4). Nothing written. No sleep or shutdown event in the Windows log.
- 5 Nov 07:55: restart at concurrency 2 from `83248dd`. Killed again at 08:25 by the same guard, during EP42.
  By then EP41's long video and S2–S5 were done; S1 had failed after 27 s (a Remotion temp folder vanished mid-render, an environment glitch).
- 5 Nov 08:42: restarted from your own window. The supervisor log shows two launches, at 08:42:10 and 08:42:44. The first logged only the EP41 start and the long-video skip, and every later line comes from one pipeline (one S1 render, one sequence of episodes), so it looks like the first launch ended at once. I can't see why. No two renders overlapped in the log, and every output passes QA. The run resumed: EP41 kept its long video and S2–S5 (the SKIPPED rows; times are from the first run) and rendered S1; EP42–50 rendered in full. Finished 11:29:15, exit code 0.

## Per episode

| Episode | Verdict | Long 4K render time | Shorts (5) render time | Size |
|---|---|---|---|---|
| EP41 | PASS | 16:14 (kept from the first run) | 2:01 | 169 MB |
| EP42 | PASS | 15:45 | 2:05 | 154 MB |
| EP43 | PASS | 17:02 | 1:56 | 164 MB |
| EP44 | PASS | 16:49 | 2:00 | 160 MB |
| EP45 | PASS | 12:22 | 1:57 | 137 MB |
| EP46 | PASS | 14:42 | 2:05 | 155 MB |
| EP47 | PASS | 13:45 | 1:50 | 143 MB |
| EP48 | PASS | 15:01 | 1:55 | 154 MB |
| EP49 | PASS | 14:45 | 2:05 | 165 MB |
| EP50 | PASS | 14:31 | 1:58 | 152 MB |

Total render time recorded in the QA files: 2 h 51 min; total size 1.52 GB.

## Per file

| File | Status | Render time | Resolution | Frames | MB | LUFS | True peak (dBTP) | Black frames | AAC kbps | Verdict | Review |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ep041-4k.mp4 | SKIPPED | 16:14 | 3840x2160 | 8844, | 142.9 | -15.99 | -1.7 | 0 | 320 | PASS | PROVISIONAL |
| ep041-S1.mp4 | DONE | 0:29 | 1080x1920 | 481, | 5.6 | -16 | -4.21 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep041-S2.mp4 | SKIPPED | 0:28 | 1080x1920 | 584, | 6.9 | -16.01 | -4.28 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep041-S3.mp4 | SKIPPED | 0:27 | 1080x1920 | 542, | 6.6 | -16 | -3.73 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep041-S4.mp4 | SKIPPED | 0:12 | 1080x1920 | 134, | 1.7 | -16.01 | -4.52 | n/a (Short) | 322 | PASS | PROVISIONAL |
| ep041-S5.mp4 | SKIPPED | 0:25 | 1080x1920 | 447, | 5.2 | -16.02 | -3.8 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep042-4k.mp4 | DONE | 15:45 | 3840x2160 | 7767, | 127.8 | -16 | -1.69 | 0 | 320 | PASS | PROVISIONAL |
| ep042-S1.mp4 | DONE | 0:26 | 1080x1920 | 446, | 5.1 | -16.01 | -3.96 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep042-S2.mp4 | DONE | 0:27 | 1080x1920 | 490, | 5.7 | -16.01 | -3.85 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep042-S3.mp4 | DONE | 0:29 | 1080x1920 | 575, | 6.8 | -16.03 | -3.91 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep042-S4.mp4 | DONE | 0:12 | 1080x1920 | 135, | 1.8 | -15.98 | -4.88 | n/a (Short) | 322 | PASS | PROVISIONAL |
| ep042-S5.mp4 | DONE | 0:31 | 1080x1920 | 579, | 6.6 | -16.03 | -3.86 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep043-4k.mp4 | DONE | 17:02 | 3840x2160 | 8822, | 139.7 | -16.01 | -1.66 | 0 | 320 | PASS | PROVISIONAL |
| ep043-S1.mp4 | DONE | 0:26 | 1080x1920 | 461, | 5.4 | -16.01 | -4.66 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep043-S2.mp4 | DONE | 0:26 | 1080x1920 | 517, | 6.8 | -16.02 | -3.93 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep043-S3.mp4 | DONE | 0:28 | 1080x1920 | 489, | 5.8 | -16.01 | -3.93 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep043-S4.mp4 | DONE | 0:12 | 1080x1920 | 124, | 1.6 | -16.01 | -4.54 | n/a (Short) | 322 | PASS | PROVISIONAL |
| ep043-S5.mp4 | DONE | 0:25 | 1080x1920 | 424, | 5.0 | -16 | -4 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep044-4k.mp4 | DONE | 16:49 | 3840x2160 | 8594, | 136.4 | -16 | -1.69 | 0 | 320 | PASS | PROVISIONAL |
| ep044-S1.mp4 | DONE | 0:25 | 1080x1920 | 416, | 4.7 | -16.01 | -4.18 | n/a (Short) | 321 | PASS | PROVISIONAL |
| ep044-S2.mp4 | DONE | 0:29 | 1080x1920 | 511, | 5.9 | -15.98 | -4 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep044-S3.mp4 | DONE | 0:26 | 1080x1920 | 487, | 6.0 | -16.01 | -3.89 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep044-S4.mp4 | DONE | 0:15 | 1080x1920 | 185, | 2.3 | -16 | -4.08 | n/a (Short) | 321 | PASS | PROVISIONAL |
| ep044-S5.mp4 | DONE | 0:26 | 1080x1920 | 449, | 5.2 | -16.01 | -3.92 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep045-4k.mp4 | DONE | 12:22 | 3840x2160 | 6874, | 114.0 | -15.99 | -1.67 | 0 | 320 | PASS | PROVISIONAL |
| ep045-S1.mp4 | DONE | 0:27 | 1080x1920 | 447, | 5.0 | -16.01 | -4.14 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep045-S2.mp4 | DONE | 0:27 | 1080x1920 | 454, | 5.6 | -16.03 | -3.92 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep045-S3.mp4 | DONE | 0:25 | 1080x1920 | 478, | 5.7 | -16.02 | -3.89 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep045-S4.mp4 | DONE | 0:13 | 1080x1920 | 168, | 2.0 | -16.02 | -3.99 | n/a (Short) | 321 | PASS | PROVISIONAL |
| ep045-S5.mp4 | DONE | 0:25 | 1080x1920 | 430, | 5.0 | -16.02 | -3.93 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep046-4k.mp4 | DONE | 14:42 | 3840x2160 | 7801, | 130.1 | -15.99 | -1.66 | 0 | 320 | PASS | PROVISIONAL |
| ep046-S1.mp4 | DONE | 0:23 | 1080x1920 | 365, | 4.3 | -15.98 | -4.3 | n/a (Short) | 321 | PASS | PROVISIONAL |
| ep046-S2.mp4 | DONE | 0:28 | 1080x1920 | 483, | 5.4 | -16.01 | -4.23 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep046-S3.mp4 | DONE | 0:34 | 1080x1920 | 625, | 7.5 | -16.02 | -3.92 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep046-S4.mp4 | DONE | 0:13 | 1080x1920 | 179, | 2.2 | -16 | -3.43 | n/a (Short) | 321 | PASS | PROVISIONAL |
| ep046-S5.mp4 | DONE | 0:27 | 1080x1920 | 482, | 5.6 | -16.01 | -3.61 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep047-4k.mp4 | DONE | 13:45 | 3840x2160 | 7598, | 120.8 | -16 | -1.68 | 0 | 320 | PASS | PROVISIONAL |
| ep047-S1.mp4 | DONE | 0:20 | 1080x1920 | 365, | 4.2 | -16 | -3.99 | n/a (Short) | 321 | PASS | PROVISIONAL |
| ep047-S2.mp4 | DONE | 0:28 | 1080x1920 | 490, | 5.8 | -16.02 | -3.93 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep047-S3.mp4 | DONE | 0:29 | 1080x1920 | 512, | 6.1 | -16 | -3.99 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep047-S4.mp4 | DONE | 0:11 | 1080x1920 | 112, | 1.4 | -16.01 | -5.23 | n/a (Short) | 322 | PASS | PROVISIONAL |
| ep047-S5.mp4 | DONE | 0:22 | 1080x1920 | 424, | 4.7 | -16.01 | -3.94 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep048-4k.mp4 | DONE | 15:01 | 3840x2160 | 7799, | 130.9 | -16 | -1.71 | 0 | 320 | PASS | PROVISIONAL |
| ep048-S1.mp4 | DONE | 0:24 | 1080x1920 | 413, | 4.7 | -16.02 | -3.78 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep048-S2.mp4 | DONE | 0:31 | 1080x1920 | 555, | 6.0 | -16 | -3.94 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep048-S3.mp4 | DONE | 0:23 | 1080x1920 | 464, | 5.1 | -16.01 | -3.99 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep048-S4.mp4 | DONE | 0:13 | 1080x1920 | 146, | 1.9 | -16 | -4.48 | n/a (Short) | 321 | PASS | PROVISIONAL |
| ep048-S5.mp4 | DONE | 0:24 | 1080x1920 | 494, | 5.4 | -16.02 | -3.95 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep049-4k.mp4 | DONE | 14:45 | 3840x2160 | 8463, | 139.7 | -16 | -1.68 | 0 | 320 | PASS | PROVISIONAL |
| ep049-S1.mp4 | DONE | 0:30 | 1080x1920 | 511, | 5.8 | -16.01 | -3.86 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep049-S2.mp4 | DONE | 0:25 | 1080x1920 | 513, | 5.7 | -16 | -3.95 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep049-S3.mp4 | DONE | 0:34 | 1080x1920 | 618, | 7.2 | -16 | -4.03 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep049-S4.mp4 | DONE | 0:14 | 1080x1920 | 166, | 2.1 | -15.99 | -4.15 | n/a (Short) | 321 | PASS | PROVISIONAL |
| ep049-S5.mp4 | DONE | 0:23 | 1080x1920 | 372, | 4.3 | -16.02 | -4.38 | n/a (Short) | 321 | PASS | PROVISIONAL |
| ep050-4k.mp4 | DONE | 14:31 | 3840x2160 | 7985, | 130.0 | -15.99 | -1.67 | 0 | 320 | PASS | PROVISIONAL |
| ep050-S1.mp4 | DONE | 0:27 | 1080x1920 | 452, | 5.0 | -16.01 | -4.17 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep050-S2.mp4 | DONE | 0:26 | 1080x1920 | 453, | 4.9 | -16.02 | -3.97 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep050-S3.mp4 | DONE | 0:28 | 1080x1920 | 495, | 5.5 | -16.01 | -4 | n/a (Short) | 320 | PASS | PROVISIONAL |
| ep050-S4.mp4 | DONE | 0:13 | 1080x1920 | 138, | 1.8 | -16 | -4.83 | n/a (Short) | 321 | PASS | PROVISIONAL |
| ep050-S5.mp4 | DONE | 0:23 | 1080x1920 | 383, | 4.2 | -16.02 | -3.8 | n/a (Short) | 321 | PASS | PROVISIONAL |

## Notes
- EP41 `file3.c` (copy.c) and EP48 `file1.c` fail the `check_c` gate on purpose (a compile-error teaching example and a program that needs stdin). The pipeline accepts exactly those two (`be9c13e`).
- Not checked by eye: the contact sheets `out/epNNN/epNNN-contact-long.png` and the Shorts sheets are there for review.
- The takeover layout change (`5030302`) and the Bug of the Day excerpt fixes (`fix/bug-excerpts`) came after or alongside these renders: EP41–50 were rendered from `83248dd`, which includes the takeover change; none of the nine changed bug panels are in EP41–50.
