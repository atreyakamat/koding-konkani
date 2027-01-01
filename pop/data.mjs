// Reads a chapter (script + narration) from disk and gives the scenes their length, word times and cues. Node only.
import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { join } from "node:path";

const ROOT = fileURLToPath(new URL("..", import.meta.url));
const json = (path) => JSON.parse(readFileSync(path, "utf-8"));
const pad = (n) => String(n).padStart(3, "0");
const CUE = /\[(HL|TRACK)\s+([^\]]*)\]/g;

export const voiceDir = (ep) => join(ROOT, "audio", "voice", `basics-ep${pad(ep)}`);
export const scriptPath = (ep) => join(ROOT, "episodes-basics", `ep${pad(ep)}.json`);
const cue = ({ type, raw }, t) =>
  type === "HL"
    ? { t, hl: Number(raw) }
    : { t, track: [raw.slice(0, raw.indexOf("=")), raw.slice(raw.indexOf("=") + 1)] };

/** Word and cue times without a narrator: even spacing over the estimated length. For checks only. */
const estimate = (scene) => {
  const words = [],
    cues = [];
  for (const part of scene.narration.split(/(\[(?:HL|TRACK)[^\]]*\])/)) {
    const m = [...part.matchAll(CUE)][0];
    if (m) cues.push({ type: m[1], raw: m[2], at: words.length });
    else words.push(...part.split(/\s+/).filter(Boolean));
  }
  const step = (scene.lengthSec - 0.7) / words.length;
  return {
    dur: scene.lengthSec,
    words: words.map((text, k) => ({ text, s: k * step, e: (k + 0.9) * step })),
    cues: cues.map((c) => cue(c, c.at * step)),
  };
};
const narrated = (ep, scene, timings) => {
  const dir = voiceDir(ep),
    at = timings.find((x) => x.scene === scene.id);
  return {
    dur: at.durationSec,
    words: json(join(dir, `scene${scene.id}.captions.json`)).map((w) => ({
      text: w.text,
      s: w.startMs / 1000,
      e: w.endMs / 1000,
    })),
    cues: json(join(dir, `scene${scene.id}.cues.json`)).map((c) => cue(c, c.atMs / 1000)),
  };
};

/** { ep, title, youtube, scenes: [{ kind, dur, words, cues, ... }] } */
export const loadChapter = (ep, { fake = false } = {}) => {
  const c = json(scriptPath(ep)),
    manifest = join(voiceDir(ep), "manifest.json");
  if (!fake && !existsSync(manifest)) throw new Error(`Chapter ${ep} has no narration yet.`);
  const timings = fake ? [] : json(manifest).timings;
  return {
    ep,
    title: c.title,
    youtube: c.youtube,
    scenes: c.scenes.map((s) => ({
      ...s,
      narration: undefined,
      onScreen: undefined,
      ...(fake ? estimate(s) : narrated(ep, s, timings)),
    })),
  };
};
