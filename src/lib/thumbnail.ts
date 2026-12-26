/**
 * Pure helpers for the YouTube thumbnail (src/compositions/Thumbnail.tsx). No React and no
 * imports beyond other pure helpers, so scripts/publish_kit.mts can build thumbnail props under Node.
 */
import { wrapLineCount } from "./punFit.ts";

/** YouTube's recommended thumbnail size. */
export const THUMB_WIDTH = 1280;
export const THUMB_HEIGHT = 720;

/** Box for the big outlined text: the left column above the code card. */
export const THUMB_TEXT_BOX = { width: 700, height: 290 } as const;
export const THUMB_TEXT_MAX_PX = 150;
export const THUMB_TEXT_MIN_PX = 64;
export const THUMB_TEXT_LINE_HEIGHT = 1.02;
/** Archivo Black capitals plus the outline average ~0.8em per character (a little wider than the title card). */
const CAPS_EM = 0.8;

/** Code card under the text. */
export const THUMB_CODE = { width: 700, fontSize: 28, maxLines: 4 } as const;

/**
 * Largest text size (4px steps) whose wrapped text fits the text box with every word on one line.
 * Without the word check the browser cuts a long word in two ("SHARED" / "_PTR").
 */
export const fitThumbText = (text: string): number => {
  const longestWord = Math.max(...text.split(/\s+/).map((w) => w.length));
  for (let size = THUMB_TEXT_MAX_PX; size >= THUMB_TEXT_MIN_PX; size -= 4) {
    if (longestWord * size * CAPS_EM > THUMB_TEXT_BOX.width) continue;
    const lines = wrapLineCount(text, size, THUMB_TEXT_BOX.width, CAPS_EM);
    if (lines * size * THUMB_TEXT_LINE_HEIGHT <= THUMB_TEXT_BOX.height) return size;
  }
  return THUMB_TEXT_MIN_PX;
};

/** Lines that say nothing on a thumbnail: blank, braces only, includes, using, return 0. */
const isBoilerplate = (line: string): boolean => {
  const t = line.trim();
  return (
    t === "" ||
    /^[{}]+;?$/.test(t) ||
    t.startsWith("#include") ||
    t.startsWith("using namespace") ||
    t === "return 0;"
  );
};

/**
 * Up to `maxLines` lines of the episode's main program, starting at the first line the narrator
 * highlights that is not boilerplate. Blank lines are dropped and the common indent is removed.
 * Returns "" when the episode has no code scene with a highlight cue.
 */
export const thumbnailSnippet = (
  scenes: readonly { template: string; narration: string; code?: { source: string } }[],
  maxLines: number = THUMB_CODE.maxLines,
): string => {
  const scene = scenes.find((s) => s.template === "code-explain" && s.code?.source);
  if (!scene?.code) return "";
  const lines = scene.code.source.replaceAll("\r\n", "\n").split("\n");
  const cues = [...scene.narration.matchAll(/\[HL (\d+)\]/g)].map((m) => Number(m[1]));
  const start =
    cues.find((n) => lines[n - 1] !== undefined && !isBoilerplate(lines[n - 1])) ??
    lines.findIndex((l) => !isBoilerplate(l)) + 1;
  if (start < 1) return "";
  const picked = lines
    .slice(start - 1)
    .filter((l) => l.trim() !== "")
    .slice(0, maxLines);
  const indent = Math.min(...picked.map((l) => (/^ */.exec(l)?.[0] ?? "").length));
  return picked.map((l) => l.slice(indent).trimEnd()).join("\n");
};
