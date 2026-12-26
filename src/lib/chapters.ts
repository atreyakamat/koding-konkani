/**
 * YouTube chapters from the real scene timings. Pure functions with no imports, so Node scripts
 * (scripts/publish_kit.mts) and the compositions share one copy of the timing rule.
 *
 * The Bible's chapter times are planned. After narration, the audio length of each scene wins
 * (CLAUDE.md, "Timing rule"), so the planned times drift by seconds or minutes. These helpers
 * place each chapter at the frame where its scene starts in the rendered long video.
 */

/** Frames that two neighbouring scenes overlap in LongVideo's TransitionSeries (docs/STYLE.md: max 12 frames). */
export const TRANSITION_FRAMES = 12;

/**
 * Start frame of every scene, in order. Mirrors LongVideo's calculateMetadata: each scene after
 * the first starts TRANSITION_FRAMES before the previous one ends.
 */
export const sceneStartFrames = (durationsInFrames: readonly number[]): number[] => {
  const starts: number[] = [];
  let frame = 0;
  durationsInFrames.forEach((d, i) => {
    if (i > 0) frame -= TRANSITION_FRAMES;
    starts.push(Math.max(0, frame));
    frame += d;
  });
  return starts;
};

/** Total frames of the long video for these scene durations. */
export const totalFrames = (durationsInFrames: readonly number[]): number =>
  durationsInFrames.reduce((sum, d) => sum + d, 0) -
  TRANSITION_FRAMES * Math.max(0, durationsInFrames.length - 1);

/** "m:ss" (or "h:mm:ss") -> seconds. */
export const parseStamp = (t: string): number =>
  t.split(":").reduce((acc, part) => acc * 60 + Number(part), 0);

/** Seconds -> YouTube's "m:ss" (or "h:mm:ss"). Rounds down, so a chapter never starts after its scene. */
export const formatStamp = (seconds: number): string => {
  const s = Math.max(0, Math.floor(seconds));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const ss = String(s % 60).padStart(2, "0");
  return h > 0 ? `${h}:${String(m).padStart(2, "0")}:${ss}` : `${m}:${ss}`;
};

export type PlannedChapter = { t: string; label: string };
export type PlannedScene = { id: number; startSec: number };
export type FinalChapter = { t: string; seconds: number; label: string; sceneId: number };

/**
 * Moves each planned chapter to the real start of the scene it was planned on. A chapter belongs
 * to the scene whose planned start equals the chapter's planned time (every C++ chapter does).
 * Returns null for a chapter with no matching scene, so the caller can report it.
 */
export const finalChapters = (
  planned: readonly PlannedChapter[],
  scenes: readonly PlannedScene[],
  startSecById: ReadonlyMap<number, number>,
): (FinalChapter | null)[] =>
  planned.map((c) => {
    const scene = scenes.find((s) => s.startSec === parseStamp(c.t));
    const start = scene ? startSecById.get(scene.id) : undefined;
    if (!scene || start === undefined) return null;
    const seconds = Math.floor(start);
    return { t: formatStamp(seconds), seconds, label: c.label, sceneId: scene.id };
  });

/** YouTube ignores a video's chapters when one of them is shorter than this. */
export const MIN_CHAPTER_SECONDS = 10;

/**
 * Joins every chapter shorter than MIN_CHAPTER_SECONDS to a neighbour. The title card ("Intro") and
 * the outro ("Next episode") are only a few seconds long, so on their own they break YouTube's rule.
 * A short first chapter takes the label of the chapter after it and keeps 0:00; any other short
 * chapter becomes the end of the chapter before it. No other start time moves.
 */
export const mergeShortChapters = <C extends { t: string; seconds: number; label: string }>(
  chapters: readonly C[],
  videoSeconds: number,
): C[] => {
  const out = [...chapters];
  for (;;) {
    const i = out.findIndex(
      (c, k) => (out[k + 1]?.seconds ?? videoSeconds) - c.seconds < MIN_CHAPTER_SECONDS,
    );
    if (i < 0 || out.length < 2) return out;
    if (i === 0) out.splice(0, 2, { ...out[1], t: out[0].t, seconds: out[0].seconds });
    else out.splice(i, 1);
  }
};

/** YouTube's chapter rules: first at 0:00, at least 3 chapters, each at least 10 seconds long. */
export const chapterProblems = (
  chapters: readonly { seconds: number; label: string }[],
  videoSeconds: number,
): string[] => {
  const problems: string[] = [];
  if (chapters.length < 3) problems.push(`${chapters.length} chapters (YouTube needs 3 or more)`);
  if (chapters[0] && chapters[0].seconds !== 0) problems.push("first chapter is not at 0:00");
  chapters.forEach((c, i) => {
    const end = chapters[i + 1]?.seconds ?? videoSeconds;
    if (end - c.seconds < MIN_CHAPTER_SECONDS)
      problems.push(`chapter "${c.label}" is shorter than ${MIN_CHAPTER_SECONDS} seconds`);
  });
  return problems;
};
