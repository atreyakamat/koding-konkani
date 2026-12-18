import { isCCourse, type Episode, type Scene } from "../lib/episode.ts";
import { stripMarkdown } from "../lib/sanitize.ts";
import { terminalLinesFor } from "../lib/terminalLines.ts";
import { EPISODE_TITLES } from "../lib/episodeTitles.ts";
import { BUG_OVERRIDES } from "../lib/bugOverrides.ts";
import { bugCulprit } from "../lib/bugCulprit.ts";

const CUE_RE = /\[(HL|TRACK)\s+[^\]]*\]/g;
const MAX_LINE_CHARS = 48;
const MAX_LINES = 3;

/** Splits narration into sentences, strips [HL]/[TRACK] cues, and takes up to
 * MAX_LINES short ones for ConceptSlide's numbered points — the episode JSON
 * has no separately-authored "bullet point" text, so the spoken narration
 * (not the onScreen stage direction, which describes the shot, not viewer
 * text) is the best available source. Long or very wordy scenes (e.g. a
 * cold-open monologue) will only surface their first few short sentences;
 * see review.md for scenes where this under-represents the full narration. */
const linesFromNarration = (narration: string): string[] => {
  const clean = narration.replace(CUE_RE, "").replace(/\s+/g, " ").trim();
  const sentences = clean.split(/(?<=[.?!])\s+/).filter(Boolean);
  const lines: string[] = [];
  for (const sentence of sentences) {
    if (sentence.length > MAX_LINE_CHARS) continue; // skip run-on sentences, not truncate mid-word
    lines.push(sentence);
    if (lines.length >= MAX_LINES) break;
  }
  if (lines.length === 0 && sentences.length > 0) {
    const first = sentences[0];
    lines.push(first.length > MAX_LINE_CHARS ? `${first.slice(0, MAX_LINE_CHARS - 1)}…` : first);
  }
  return lines.map(stripMarkdown);
};

/** Many (not all) concept-slide onScreen directions are shaped "Title": description
 * (e.g. '"Why C?": laptop, washing machine, Python logo...') — a natural analogy
 * card. Cold-open-style concept slides (no colon in their direction) get none,
 * which is correct: they're narrative, not a numbered-point + analogy layout. */
export const analogyFromOnScreen = (
  onScreen: string,
): { title: string; body: string } | undefined => {
  const m = onScreen.match(/^"?([^":]{2,40})"?:\s*(.+)$/);
  if (!m) return undefined;
  return { title: stripMarkdown(m[1]), body: stripMarkdown(m[2]) };
};

/** Bug code fields hold real C most of the time (left untouched); when one is prose (a wrong
 * claim, a path) it is Markdown-stripped like every other on-screen string. */
const looksLikeCode = (text: string): boolean => /[;{]|#include/.test(text);
const bugText = (text: string): string => (looksLikeCode(text) ? text : stripMarkdown(text));

const HL_CUE_RE = /\[HL\s+(\d+)\]/g;
const MAX_LABEL_CHARS = 140;

/** Builds CodeExplain's { line -> short explanation } map by taking the
 * narration text right after each [HL n] marker, up to the next sentence
 * end or the next cue — i.e. what the narrator is saying while that line
 * is highlighted. There's no separately-authored label text in the Bible. */
const labelsFromNarration = (narration: string): Record<number, string> => {
  const labels: Record<number, string> = {};
  const matches = [...narration.matchAll(HL_CUE_RE)];
  for (let i = 0; i < matches.length; i++) {
    const m = matches[i];
    const line = Number(m[1]);
    const start = m.index! + m[0].length;
    const end = i + 1 < matches.length ? matches[i + 1].index! : narration.length;
    // [TRACK ...] cues inside the sentence are for the tracker, not for the card text (EP28, 37, 43, ... showed them raw).
    let segment = narration.slice(start, end).replace(CUE_RE, "").replace(/\s+/g, " ").trim();
    const sentenceEnd = segment.search(/[.?!](\s|$)/);
    if (sentenceEnd !== -1) segment = segment.slice(0, sentenceEnd + 1);
    if (segment.length > MAX_LABEL_CHARS) segment = `${segment.slice(0, MAX_LABEL_CHARS - 1)}…`;
    if (segment) labels[line] = stripMarkdown(segment);
  }
  return labels;
};

/**
 * Adapts one generic episode scene (+ the episode it belongs to) into the
 * specific props each scene template component expects. The Bible's
 * `onScreen` text is free prose, not pre-split into each template's
 * structured shape, so most of these are a best-effort single-line mapping.
 * Solid for the 7 templates EP01 actually uses (title-card, concept-slide,
 * code-explain, pun-card, bug-of-the-day, challenge, outro); terminal,
 * memory-boxes and algorithm-bars fall back to scene.trace/scene.code where
 * present and a single onScreen line otherwise — flagged in review.md as
 * needing real refinement once Module 6+ episodes are rendered.
 */
export const scenePropsFor = (episode: Episode, scene: Scene): Record<string, unknown> => ({
  ...derivedPropsFor(episode, scene),
  ...(scene.props ?? {}),
});

const derivedPropsFor = (episode: Episode, scene: Scene): Record<string, unknown> => {
  switch (scene.template) {
    case "title-card":
      return {
        ep: episode.ep,
        title: episode.title,
        moduleLabel: `M${String(episode.module).padStart(2, "0")}`,
      };
    case "concept-slide":
      return {
        lines: scene.points?.map(stripMarkdown) ?? linesFromNarration(scene.narration),
        // Written-out points mean the scene is authored (a recap card): no analogy is guessed from its stage direction.
        analogy: scene.analogy ?? (scene.points ? undefined : analogyFromOnScreen(scene.onScreen)),
        diagram: scene.diagram,
      };
    case "code-explain":
      return {
        file: scene.code?.file ?? (isCCourse(episode.lang) ? "code.c" : `code.${episode.lang === "python" ? "py" : "cpp"}`),
        source: scene.code?.source,
        onScreen: stripMarkdown(scene.onScreen),
        labels: labelsFromNarration(scene.narration),
        output: scene.code?.output,
      };
    case "terminal":
      return { lines: terminalLinesFor(episode, scene) };
    case "algorithm-bars":
      return { trace: scene.trace ?? [] };
    case "memory-boxes":
      return { boxes: scene.boxes, memory: scene.memory };
    case "bug-of-the-day": {
      // A second bug scene (EP10's bonus bug) carries its own record; the others use the episode's.
      const bug = scene.bug ?? episode.bug;
      const wrongCode = bugText(bug.wrong);
      const fixedCode = bugText(bug.fixed);
      const error = stripMarkdown(bug.error);
      return {
        wrongCode,
        error,
        // The override and culprit tables are keyed by C episode number; other courses must not hit them.
        errorOverride: isCCourse(episode.lang) ? BUG_OVERRIDES[episode.ep] : undefined,
        // Lines the code windows centre on (and highlight); only code has lines to point at.
        culprit: looksLikeCode(wrongCode) ? bugCulprit(isCCourse(episode.lang) ? episode.ep : 0, wrongCode, looksLikeCode(fixedCode) ? fixedCode : "", error) : undefined,
        fixedCode,
        why: stripMarkdown(bug.why),
      };
    }
    case "pun-card":
      return { pun: stripMarkdown(episode.pun) };
    case "challenge":
      return { task: stripMarkdown(episode.challenge) };
    case "outro": {
      // The next episode is always ep + 1 (checked against every Bible wording of the outro
      // line). Its title comes from the generated table, not from the free-text onScreen line,
      // which has many shapes ("Next: EP 43 Searching", "Next: EP 27, the for loop", ...).
      const nextEp = episode.ep + 1;
      return { nextEp, nextTitle: isCCourse(episode.lang) ? EPISODE_TITLES[nextEp] : episode.nextTitle };
    }
    default:
      return {};
  }
};
