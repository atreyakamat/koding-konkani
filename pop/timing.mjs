// When things happen in a scene: pure functions of the script and the narrator's word times. The page uses them to draw,
// and scripts/pop.mts uses the same numbers to place the sounds, so picture and sound cannot drift apart.

export const FPS = 30;
export const TRANSITION = 0.45;

const norm = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
const SMALL = new Set(
  "the and that this with for you your are not but from what when have has its one his her they then than into does".split(
    " ",
  ),
);
const keys = (text) =>
  text
    .split(/[\s/|()=.,:;"'?!-]+/)
    .map(norm)
    .filter((w) => w.length > 2 && !SMALL.has(w));
const same = (a, b) =>
  a === b || (Math.min(a.length, b.length) >= 4 && (a.startsWith(b) || b.startsWith(a)));

/** For each text, the moment when the narrator says it. Falls back to even spacing between `from` and `to` (0 to 1). */
export const anchors = (texts, scene, from = 0.06, to = 0.8) => {
  const { dur, words } = scene,
    n = texts.length,
    out = [];
  let prev = -0.9;
  texts.forEach((text, k) => {
    const even = dur * (n === 1 ? from : from + ((to - from) * k) / (n - 1));
    const lo = prev + 0.9,
      hi = Math.max(lo, dur * (to + ((1 - to) * k) / (2 * n)));
    const want = keys(text);
    // the best word is one that only this line has, close to its even place
    let best = null;
    for (const w of words) {
      if (w.s < lo || w.s > hi) continue;
      const i = want.findIndex((k2) => same(k2, norm(w.text)));
      if (i < 0) continue;
      const score = Math.abs(w.s - even) / dur + i * 0.04;
      if (!best || score < best.score) best = { score, s: w.s };
    }
    const t =
      best && best.score < 0.3
        ? Math.max(0.3, best.s - 0.15)
        : Math.min(Math.max(even, lo), dur - 1.5);
    out.push(t);
    prev = t;
  });
  return out;
};

const even = (n, dur, until = 1) => Array.from({ length: n }, (_, k) => (dur * until * k) / n);

/** Subtitle pieces: a few words each, never across two sentences. */
export const captions = (words) => {
  const out = [];
  let cur = [];
  const close = () => {
    if (cur.length) out.push({ words: cur, s: cur[0].s, e: cur.at(-1).e });
    cur = [];
  };
  for (const w of words) {
    if (cur.length && cur.reduce((a, x) => a + x.text.length + 1, 0) + w.text.length > 52) close();
    cur.push(w);
    if (".!?".includes(w.text.at(-1)) || (w.text.endsWith(",") && cur.length > 6)) close();
  }
  close();
  out.forEach((c, k) => {
    c.until = Math.min(c.e + 0.9, out[k + 1]?.s ?? Infinity);
  });
  return out;
};

/** Everything time-based about one scene. `marks` are the moments when its parts arrive. */
export const plan = (s) => {
  const { dur } = s,
    ev = [];
  const add = (t, name, gain = 1) => ev.push({ t, name, gain });
  const out = { caps: captions(s.words) };
  switch (s.kind) {
    case "title":
      add(0, "sting", 0.7);
      add(1.3, "thud");
      add(2.2, "claw-click");
      break;
    case "points":
      out.marks = anchors(s.lines, s);
      if (s.card) out.card = anchors([`${s.card.body}`], s, 0.3, 0.9)[0];
      out.marks.forEach((t) => add(t, "stamp", 0.7));
      if (s.card) add(out.card, "pop");
      break;
    case "picture":
    case "flow":
      out.marks = anchors(
        s.stations.map((x) => `${x.name} ${x.detail}`),
        s,
        0.1,
        0.8,
      );
      out.marks.forEach((t, k) => {
        add(t, "stamp", 0.8);
        if (k) add(t - 0.2, "whoosh", 0.5);
      });
      break;
    case "table":
      out.marks = anchors(
        s.rows.map((r) => r[0]),
        s,
        0.15,
        0.85,
      );
      out.marks.forEach((t) => add(t, "pop", 0.8));
      break;
    case "code": {
      const last = Math.max(0, ...s.cues.map((c) => c.t));
      out.typed = Math.min(2.6, 0.5 + s.source.length / 90);
      out.output = s.output ? Math.min(dur - 2.5, Math.max(dur * 0.72, last + 0.6)) : Infinity;
      for (let t = 0.3; t < out.typed; t += 0.11) add(t, "key-tick", 0.35);
      s.cues
        .filter((c) => c.hl)
        .forEach((c, k, all) => {
          if (c.hl !== all[k - 1]?.hl) add(c.t, "marker-swipe", 0.35);
        });
      s.cues.filter((c) => c.track).forEach((c) => add(c.t, "pop", 0.4));
      if (s.output) add(out.output, "ding", 0.6);
      break;
    }
    case "terminal":
      out.marks = even(s.terminal.length, dur - 0.4, 0.72).map((t) => t + 0.4);
      out.marks.forEach((t, k) =>
        add(
          t,
          s.terminal[k].type === "error" ? "buzzer" : "key-tick",
          s.terminal[k].type === "error" ? 0.35 : 0.8,
        ),
      );
      break;
    case "boxes":
      out.marks = even(s.frames.length, dur);
      out.marks.forEach((t) => add(t + 0.3, "pop"));
      break;
    case "bars":
      out.marks = even(s.trace.length, dur);
      out.marks.forEach((t, k) => add(t + 0.1, s.trace[k].swap ? "whoosh" : "pop", 0.5));
      break;
    case "bug":
      out.error = dur * 0.4;
      out.fixed = dur * 0.68;
      add(0.4, "thud");
      add(out.error, "buzzer", 0.7);
      add(out.fixed, "stamp");
      add(out.fixed + 0.3, "ding", 0.7);
      break;
    case "joke":
      out.parts = s.text.split(/(?<=\D[.?!]["”]?) (?=["“A-Z])/); // not after a number: "1. Sleep"
      if (out.parts.length > 2) out.parts = [out.parts[0], out.parts.slice(1).join(" ")];
      out.marks = anchors(out.parts, s, 0.03, 0.5);
      out.marks[0] = 0.3;
      out.marks.forEach((t) => add(t, "stamp"));
      add(Math.max(0.5, dur - 1.2), "rimshot");
      break;
    case "challenge": {
      const w = s.words.find((x) => norm(x.text) === "pause" && x.s > dur * 0.25);
      out.pause = w ? w.s : dur * 0.72;
      add(0.3, "thud");
      add(out.pause, "chime", 0.8);
      break;
    }
    case "end":
      out.wave = dur * 0.45;
      out.last = dur * 0.2;
      add(0.1, "sting", 0.7);
      add(out.last, "stamp");
      add(out.wave, "chime");
      break;
    case "thumb":
      break;
    default:
      throw new Error(`unknown scene kind ${s.kind}`);
  }
  if (s.kind !== "title" && s.kind !== "thumb") add(0, "whoosh", 0.6);
  out.events = ev.filter((e) => e.t >= 0 && e.t < dur).sort((a, b) => a.t - b.t);
  return out;
};

/** Gives every scene a whole number of video frames, its first frame and its plan. */
export const schedule = (scenes) => {
  let next = 0;
  return scenes.map((s) => {
    const count = Math.round(s.dur * FPS),
      one = { ...s, dur: count / FPS, start: next, count };
    next += count;
    return { ...one, plan: plan(one) };
  });
};
