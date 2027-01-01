// The scenes of the Programming basics video as pop art posters. Page size 1920 x 1080.
import { T, boxPath, ellipsePts, rectPts } from "./print.mjs";
import { drawArt } from "./art.mjs";

const PAPER = T.white,
  RED = T.red,
  YEL = T.yellow,
  BLU = T.blue,
  DARK = { r: 0.25, b: 1 },
  GREEN = { y: 1, b: 0.5 };
const HEAD = '"Archivo Black"',
  BODY = '"Space Grotesk"',
  CODE = '"JetBrains Mono"';
const PAGE = rectPts(0, 0, 1920, 1080);

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const out3 = (x) => 1 - (1 - clamp(x)) ** 3;
const back = (x) => {
  const k = clamp(x) - 1;
  return 1 + 2.3 * k ** 3 + 1.3 * k ** 2;
};

// ---------- text ----------
const cache = new Map();
const wrap = (p, text, o, width) => {
  const lines = [];
  for (const part of text.split("\n")) {
    let cur = "";
    for (const w of part.split(" ")) {
      const next = cur ? `${cur} ${w}` : w;
      if (cur && p.measure(next, o) > width) {
        lines.push(cur);
        cur = w;
      } else cur = next;
    }
    lines.push(cur);
  }
  return lines;
};
/** The biggest size (from `max` down to `min`) at which the text fits the box. */
export const fit = (
  p,
  text,
  { font = BODY, weight = font === HEAD ? "" : 700, width, height, max, min = 24, lh = 1.16 },
) => {
  const key = [text, font, width, height, max, min, lh].join("|");
  if (cache.has(key)) return cache.get(key);
  let best = null;
  for (let size = max; size >= min; size -= 2) {
    const o = { font, weight, size },
      lines = wrap(p, text, o, width);
    const ok = lines.length * size * lh <= height && lines.every((l) => p.measure(l, o) <= width);
    best = { size, lines, font, weight, lh, h: lines.length * size * lh, ok };
    if (ok) break;
  }
  // even lines: no single word left alone on the last one
  for (let w = width - 10; best.lines.length > 1 && w > width * 0.45; w -= 10) {
    const lines = wrap(p, text, { font, weight, size: best.size }, w);
    if (
      lines.length !== best.lines.length ||
      lines.some((l) => p.measure(l, { font, weight, size: best.size }) > w)
    )
      break;
    best.lines = lines;
  }
  if (!best.ok) fit.problems.add(`too long for its place: "${text}"`);
  cache.set(key, best);
  return best;
};
fit.problems = new Set();
const write = (p, f, x, yMid, o = {}) =>
  p.text(f.lines.join("\n"), x, yMid, {
    font: f.font,
    weight: f.weight,
    size: f.size,
    lh: f.lh,
    align: "left",
    ...o,
  });

// ---------- building blocks ----------
const panel = (p, x, y, w, h, { ink = PAPER, back: b = BLU, r = 0, line = 8, d = 16 } = {}) => {
  if (b) {
    p.fill(boxPath(x + d, y + d, w, h, r), b);
    p.outline(boxPath(x + d, y + d, w, h, r), 4, { closed: true, weight: 0 });
  }
  p.fill(boxPath(x, y, w, h, r), ink);
  p.outline(boxPath(x, y, w, h, r), line, { closed: true, weight: 0 });
};
/** Lands like a print: a little too big, then flat on the paper. `t` counts from its moment. */
const stamp = (p, t, cx, cy, draw, rot = 0) => {
  if (t < 0) return;
  const k = back(t / 0.3);
  p.save();
  p.translate(cx, cy);
  p.rotate(rot + (1 - k) * 0.05);
  p.scale(1.22 - 0.22 * k);
  p.translate(-cx, -cy);
  draw();
  p.restore();
};
const slip = (
  p,
  text,
  cx,
  cy,
  { size = 40, ink = YEL, back: b = RED, font = HEAD, rot = -0.02, pad = 26 } = {},
) => {
  const w = p.measure(text, { font, size }) + pad * 2,
    h = size * 1.6;
  p.save();
  p.translate(cx, cy);
  p.rotate(rot);
  panel(p, -w / 2, -h / 2, w, h, { ink, back: b, line: 7, d: 10 });
  p.text(text, 0, size * 0.04, { font, size });
  p.restore();
};
/** A dark screen in one flat colour, so that small type on it stays easy to read. */
const screen = (p, x, y, w, h, back) => {
  panel(p, x, y, w, h, { ink: DARK, back, line: 9 });
  p.spot(rectPts(x + 4, y + 4, w - 8, h - 8), "#15264a");
};
const disc = (p, x, y, r, ink, line = 8) =>
  p.shape(ellipsePts(x, y, r, r), ink, line, { closed: true });
const rays = (p, x, y, ink, t, n = 14) => {
  for (let k = 0; k < n; k++) {
    const a = (k / n) * Math.PI * 2 + t * 0.05,
      d = Math.PI / n / 1.05;
    p.over(
      [
        [x, y],
        [x + Math.cos(a) * 2400, y + Math.sin(a) * 2400],
        [x + Math.cos(a + d) * 2400, y + Math.sin(a + d) * 2400],
      ],
      ink,
    );
  }
};

// ---------- grounds ----------
const diagonal = (p, from, to) =>
  p.linear(0, 0, 1920, 1080, [
    [0, from],
    [1, to],
  ]);
const GROUNDS = {
  yellow: (p) => {
    p.fill(PAGE, YEL);
    p.overGrad(PAGE, diagonal(p, {}, { r: 0.5 }));
  },
  sky: (p) => p.fill(PAGE, diagonal(p, { b: 0.06 }, { b: 0.55 })),
  red: (p) => {
    p.fill(PAGE, RED);
    p.overGrad(PAGE, diagonal(p, { y: 0.75 }, { y: 0.02 }));
  },
  pink: (p) => p.fill(PAGE, diagonal(p, { r: 0.05 }, { r: 0.5 })),
  green: (p) => {
    p.fill(PAGE, YEL);
    p.overGrad(PAGE, diagonal(p, { b: 0.08 }, { b: 0.62 }));
  },
  blue: (p) => {
    p.fill(PAGE, BLU);
    p.overGrad(PAGE, diagonal(p, {}, { r: 0.5 }));
  },
  sun: (p) => p.fill(PAGE, diagonal(p, { y: 0.15 }, { y: 0.9 })),
};
/** Each chapter prints on two grounds that take turns. */
const PAIRS = [
  ["yellow", "sky"],
  ["sky", "sun"],
  ["green", "pink"],
  ["sky", "yellow"],
  ["pink", "sky"],
  ["sun", "green"],
];
const RAYS = {
  yellow: { r: 0.42 },
  sky: { b: 0.42 },
  red: { y: 1 },
  pink: { r: 0.45 },
  green: { b: 0.5 },
  blue: { r: 0.4 },
  sun: { r: 0.3, y: 1 },
};
/** Prints the ground and returns the ink for rays on it. */
const ground = (p, ch, s) => {
  const pair = PAIRS[(ch.ep - 1) % PAIRS.length];
  const name =
    { bug: "red", joke: "red", terminal: "blue", challenge: "yellow" }[s.kind] ?? pair[s.id % 2];
  GROUNDS[name](p);
  return RAYS[name];
};

// ---------- scenes ----------
const SCENES = {
  title(p, s, t, ch) {
    GROUNDS[PAIRS[(ch.ep - 1) % PAIRS.length][0]](p);
    rays(p, 1400, 560, { r: 0.4 }, t);
    disc(p, 1416, 556, 378, BLU, 10);
    disc(p, 1400, 540, 372, PAPER, 12);
    p.overGrad(
      ellipsePts(1400, 540, 366, 366),
      p.radial(1400, 540, 120, 366, [
        [0, {}],
        [1, { b: 0.42 }],
      ]),
    );
    drawArt(p, s.art, 1400, 540, 560, t);
    stamp(p, t - 1.2, 480, 200, () =>
      slip(p, `CHAPTER ${ch.ep}`, 400, 190, { size: 64, rot: -0.03 }),
    );
    const f = fit(p, ch.title.toUpperCase(), {
      font: HEAD,
      width: 880,
      height: 540,
      max: 170,
      min: 60,
      lh: 1.02,
    });
    f.lines.forEach((line, k) =>
      stamp(p, t - 1.45 - k * 0.16, 500, 560, () => {
        const y =
          540 - (f.lines.length > 2 ? 14 : 0) + (k - (f.lines.length - 1) / 2) * f.size * f.lh;
        p.text(line, 90, y, {
          font: HEAD,
          size: f.size,
          align: "left",
          fill: PAPER,
          outline: f.size * 0.17,
          shadow: { dx: 12, dy: 12, ink: RED },
        });
      }),
    );
    if (s.art !== "crabwave")
      stamp(p, t - 2.1, 800, 850, () => drawArt(p, "crabwave", 800, 850, 230, t));
  },

  points(p, s, t, ch, ray) {
    const { marks, card } = s.plan,
      n = s.lines.length,
      h = n === 4 ? 186 : 222,
      top = 490 - (n * (h + 30) - 30) / 2;
    rays(p, 1480, s.card ? 370 : 480, ray, t, 12);
    s.lines.forEach((line, k) => {
      const y = top + k * (h + 30),
        now = t >= marks[k] && !(t >= (marks[k + 1] ?? Infinity));
      stamp(
        p,
        t - marks[k],
        560,
        y + h / 2,
        () => {
          panel(p, 80, y, 990, h, { ink: now ? YEL : PAPER, back: [RED, BLU][k % 2] });
          disc(p, 104, y + h / 2, 52, [BLU, RED][k % 2]);
          p.text(String(k + 1), 104, y + h / 2 + 3, {
            font: HEAD,
            size: 58,
            fill: PAPER,
            outline: 9,
          });
          write(p, fit(p, line, { width: 840, height: h - 40, max: 62, min: 36 }), 190, y + h / 2);
        },
        k % 2 ? 0.006 : -0.006,
      );
    });
    const big = s.card ? 400 : 560,
      cy = s.card ? 370 : 480;
    stamp(p, t - 0.25, 1480, cy, () => {
      disc(p, 1492, cy + 12, big * 0.66, RED);
      disc(p, 1480, cy, big * 0.66, PAPER, 10);
      p.overGrad(
        ellipsePts(1480, cy, big * 0.645, big * 0.645),
        p.radial(1480, cy, 60, big * 0.64, [
          [0, {}],
          [1, { b: 0.4 }],
        ]),
      );
      drawArt(p, s.art, 1480, cy, big, t);
    });
    if (s.card)
      stamp(
        p,
        t - card,
        1480,
        800,
        () => {
          panel(p, 1140, 680, 690, 240, { ink: PAPER, back: RED });
          p.fill(rectPts(1144, 684, 682, 68), BLU);
          p.black(rectPts(1140, 750, 690, 7));
          const head = fit(p, s.card.title, {
            font: HEAD,
            width: 640,
            height: 60,
            max: 40,
            min: 28,
          });
          write(p, head, 1485, 719, { align: "center", spot: "#f8f2e2" });
          write(p, fit(p, s.card.body, { width: 630, height: 146, max: 46, min: 30 }), 1485, 838, {
            align: "center",
          });
        },
        0.008,
      );
  },

  picture(p, s, t) {
    SCENES.flow(p, s, t);
  },
  flow(p, s, t) {
    const { marks } = s.plan,
      n = s.stations.length,
      gap = 74,
      w = (1780 - gap * (n - 1)) / n;
    s.stations.forEach((st, k) => {
      const x = 70 + k * (w + gap),
        cx = x + w / 2,
        on = t >= marks[k],
        now = on && !(t >= (marks[k + 1] ?? Infinity));
      const show = Math.min(0.15 + k * 0.14, marks[k]);
      stamp(p, t - show, cx, 480, () => {
        panel(p, x, 90, w, 800, { ink: PAPER, back: [RED, BLU, RED, BLU][k], line: 10 });
        p.fill(rectPts(x + 5, 95, w - 10, 470), now ? YEL : on ? { y: 0.5 } : { b: 0.16 });
        if (now) {
          p.save();
          p.clip(rectPts(x + 5, 95, w - 10, 470));
          rays(p, cx, 330, { r: 0.45 }, t, 12);
          p.restore();
        }
        p.black(rectPts(x, 562, w, 9));
        const pulse = now ? 1 + 0.12 * Math.exp(-(t - marks[k]) * 4) : 1;
        drawArt(p, st.art, cx, 332, Math.min(w * 0.82, 390) * pulse, on ? t : 0);
        disc(p, x + 18, 108, 46, RED);
        p.text(String(k + 1), x + 18, 111, { font: HEAD, size: 52, fill: PAPER, outline: 8 });
        write(
          p,
          fit(p, st.name, { font: HEAD, width: w - 50, height: 116, max: 58, min: 32, lh: 1.04 }),
          cx,
          638,
          { align: "center" },
        );
      });
      stamp(p, t - marks[k] - 0.12, cx, 790, () => {
        p.fill(rectPts(x + 5, 712, w - 10, 173), [BLU, RED, BLU, RED][k]);
        p.black(rectPts(x, 706, w, 7));
        write(p, fit(p, st.detail, { width: w - 56, height: 150, max: 50, min: 30 }), cx, 800, {
          align: "center",
          spot: "#f8f2e2",
        });
      });
      if (k)
        stamp(p, t - marks[k] + 0.2, x - gap / 2, 330, () => {
          const a = x - gap / 2;
          p.shape(
            [
              [a - 58, 300],
              [a + 6, 300],
              [a + 6, 262],
              [a + 66, 330],
              [a + 6, 398],
              [a + 6, 360],
              [a - 58, 360],
            ],
            RED,
            9,
            { closed: true },
          );
        });
    });
  },

  table(p, s, t) {
    const { marks } = s.plan,
      n = s.rows.length,
      all = [s.headers, ...s.rows];
    const size = s.headers.map((_, c) => Math.max(...all.map((r) => r[c].length)) ** 0.75),
      sum = size.reduce((a, b) => a + b);
    const X = 110,
      Wd = 1700,
      rh = Math.min(128, 690 / n),
      top = 500 - (120 + n * rh) / 2;
    const cols = [];
    size.reduce((x, v) => {
      const w = (v / sum) * Wd;
      cols.push([x, w]);
      return x + w;
    }, X);
    panel(p, X, top, Wd, 120 + n * rh, { back: RED, line: 10, d: 20 });
    p.black(rectPts(X, top, Wd, 120));
    s.headers.forEach((h, c) =>
      write(
        p,
        fit(p, h, { font: HEAD, width: cols[c][1] - 50, height: 100, max: 56, min: 30, lh: 1 }),
        cols[c][0] + 30,
        top + 62,
        { spot: "#ffd21f" },
      ),
    );
    s.rows.forEach((row, r) => {
      const y = top + 120 + r * rh,
        since = t - marks[r];
      if (since < 0) return;
      const now = !(t >= (marks[r + 1] ?? Infinity)),
        k = out3(since / 0.35);
      p.fill(rectPts(X + 5, y, (Wd - 10) * k, rh), now ? YEL : r % 2 ? { b: 0.14 } : PAPER);
      if (r) p.black(rectPts(X, y - 3, Wd, 6));
      row.forEach((cell, c) => {
        if (k < (cols[c][0] - X) / Wd + 0.1) return;
        const code = /[()=[\]%#"]|\/\/|^\w+\(\)/.test(cell);
        write(
          p,
          fit(p, cell, {
            font: code ? CODE : BODY,
            width: cols[c][1] - 50,
            height: rh - 12,
            max: 50,
            min: 26,
            lh: 1.05,
          }),
          cols[c][0] + 30,
          y + rh / 2,
        );
      });
    });
    cols.slice(1).forEach(([x]) => p.black(rectPts(x - 3, top, 6, 120 + n * rh)));
    const peek = out3((t - 0.5) / 0.5) * 128;
    if (top > 190) drawArt(p, s.art, 1660, top - peek + 52, 230, t);
  },

  code(p, s, t) {
    const lines = s.source.split("\n"),
      n = lines.length,
      { typed, output } = s.plan;
    const rh = Math.min(76, 760 / n),
      size = Math.min(46, rh * 0.66),
      H = 92 + n * rh + 26,
      top = Math.max(50, 480 - H / 2),
      X = 60,
      Wd = 1080;
    const hl = s.cues.filter((c) => c.hl && c.t <= t).at(-1)?.hl ?? 0;
    window_(p, X, top, Wd, H, s.file);
    const shown = Math.floor(clamp((t - 0.3) / (typed - 0.3)) * s.source.length);
    let used = 0;
    lines.forEach((line, k) => {
      const y = top + 92 + k * rh + rh / 2,
        left = shown - used;
      used += line.length + 1;
      if (hl === k + 1 && t > typed) {
        p.fill(rectPts(X + 5, y - rh / 2 + 2, Wd - 10, rh - 4), YEL);
        p.black(rectPts(X + 4, y - rh / 2 - 1, Wd - 8, 5));
        p.black(rectPts(X + 4, y + rh / 2 - 4, Wd - 8, 5));
        p.shape(
          [
            [X - 34, y - 26],
            [X + 14, y],
            [X - 34, y + 26],
          ],
          RED,
          7,
          { closed: true },
        );
      }
      p.text(String(k + 1), X + 62, y, {
        font: CODE,
        weight: 700,
        size: size * 0.66,
        align: "right",
        spot: "#857c68",
      });
      if (left > 0) codeLine(p, line.slice(0, left), X + 90, y, size);
    });
    const R = 1200,
      Rw = 650,
      track = new Map();
    for (const c of s.cues)
      if (c.track && c.t <= t) track.set(c.track[0], { value: c.track[1], t: c.t });
    const done = t >= output;
    if (done) {
      const rows = s.output.split("\n"),
        longest = Math.max(...rows.map((x) => x.length), 10);
      const fs = Math.min(46, (Rw - 60) / (longest * 0.602), 640 / (rows.length * 1.35)),
        h = 84 + rows.length * fs * 1.35 + 40;
      const free = 900 - 60 - h,
        y0 = free > 300 ? 60 : Math.max(50, 480 - h / 2);
      stamp(p, t - output, R + Rw / 2, y0 + h / 2, () => {
        screen(p, R, y0, Rw, h, YEL);
        p.black(rectPts(R, y0, Rw, 66));
        p.text("COMPU SAYS", R + 30, y0 + 35, {
          font: HEAD,
          size: 34,
          align: "left",
          spot: "#ffd21f",
        });
        rows.forEach((x, k) => {
          if (t - output > 0.25 + k * 0.12)
            p.text(x, R + 30, y0 + 66 + 24 + (k + 0.5) * fs * 1.35, {
              font: CODE,
              weight: 700,
              size: fs,
              align: "left",
              spot: "#f8f2e2",
            });
        });
      });
      if (free > 300) {
        const z = Math.min(free - 20, 380);
        stamp(p, t - output - 0.1, R + Rw / 2, 920 - z / 2, () =>
          drawArt(p, "serve", R + Rw / 2, 905 - z / 2, z, t),
        );
      }
      return;
    }
    const text = s.labels[hl];
    const since = t - (s.cues.filter((c) => c.hl && c.t <= t).at(-1)?.t ?? 0);
    let y = 60;
    if (text && t > typed) {
      const f = fit(p, text, { width: Rw - 70, height: 330, max: 50, min: 32 }),
        h = f.h + 116;
      stamp(p, since, R + Rw / 2, y + h / 2, () => {
        panel(p, R, y, Rw, h, { back: RED });
        p.fill(rectPts(R + 4, y + 4, Rw - 8, 58), RED);
        p.black(rectPts(R, y + 60, Rw, 6));
        p.text(`LINE ${hl}`, R + 30, y + 34, {
          font: HEAD,
          size: 34,
          align: "left",
          spot: "#f8f2e2",
        });
        write(p, f, R + 34, y + 66 + (h - 66) / 2);
      });
      y += h + 46;
    }
    const items = [...track].slice(-3);
    items.forEach(([name, v], k) => {
      const h = 96,
        yy = y + k * (h + 26);
      stamp(p, t - v.t, R + Rw / 2, yy + h / 2, () => {
        panel(p, R, yy, Rw, h, { ink: YEL, back: BLU, line: 7, d: 10 });
        p.fill(rectPts(R + 4, yy + 4, Rw * 0.44, h - 8), BLU);
        p.black(rectPts(R + Rw * 0.44, yy, 7, h));
        write(
          p,
          fit(p, name, { font: CODE, width: Rw * 0.44 - 40, height: 80, max: 44, min: 20 }),
          R + 24,
          yy + h / 2,
          { spot: "#f8f2e2" },
        );
        write(
          p,
          fit(p, v.value, { font: CODE, width: Rw * 0.56 - 50, height: 80, max: 50, min: 20 }),
          R + Rw * 0.44 + 30,
          yy + h / 2,
        );
      });
    });
    y += items.length * 122;
    const room = 920 - y;
    if (room > 220) {
      const z = Math.min(room, 420);
      stamp(p, t - 0.4, R + Rw / 2, 900 - z / 2, () =>
        drawArt(p, s.art, R + Rw / 2, 910 - z / 2, z, t),
      );
    }
  },

  terminal(p, s, t) {
    const n = s.terminal.length,
      longest = Math.max(...s.terminal.map((x) => x.text.length + 2)),
      size = Math.min(52, 1300 / (longest * 0.602), 720 / (n * 1.5));
    const H = 92 + n * size * 1.5 + 50,
      top = 480 - H / 2;
    window_(p, 70, top, 1400, H, "Terminal", DARK);
    p.spot(rectPts(75, top + 74, 1390, H - 79), "#15264a");
    s.terminal.forEach((x, k) => {
      const since = t - s.plan.marks[k];
      if (since < 0) return;
      const text = (x.type === "input" ? "$ " : "") + x.text;
      p.text(
        x.type === "input" ? text.slice(0, Math.floor(since * 26)) : text,
        112,
        top + 92 + 22 + (k + 0.5) * size * 1.5,
        {
          font: CODE,
          weight: 700,
          size,
          align: "left",
          spot: { input: "#ffd21f", output: "#f8f2e2", error: "#ff9d8a" }[x.type],
        },
      );
    });
    const bad = s.terminal.some((x, k) => x.type === "error" && t > s.plan.marks[k]);
    stamp(p, t - 0.3, 1680, 620, () => drawArt(p, bad ? "dizzy" : "compu", 1690, 640, 380, t));
  },

  boxes(p, s, t) {
    const { marks } = s.plan,
      k = marks.findLastIndex((m) => t >= m),
      f = s.frames[k],
      since = t - marks[k],
      n = f.cells.length;
    stamp(p, since, 960, 160, () => {
      const lab = fit(p, f.label, {
        font: HEAD,
        width: 1560,
        height: 150,
        max: 60,
        min: 36,
        lh: 1.05,
      });
      panel(p, 120, 70, 1680, 190, { back: RED });
      write(p, lab, 960, 166, { align: "center" });
    });
    p.shape(rectPts(40, 850, 1840, 46), RED, 9, { closed: true });
    p.over(rectPts(40, 850, 1840, 46), { b: 0.3 });
    const w = Math.min(400, 1760 / n),
      g = Math.min(44, w * 0.14);
    f.cells.forEach((c, i) => {
      const cx = 960 + (i - (n - 1) / 2) * w,
        bw = w - g,
        old = s.frames[k - 1]?.cells[i],
        fresh = !old || old.value !== c.value,
        hop = fresh ? Math.abs(Math.sin(clamp(since / 0.45) * Math.PI)) * 46 : 0;
      const x = cx - bw / 2,
        y = 420 - hop,
        h = 430;
      const draw = () => {
        p.fill(boxPath(x, y, bw, h, 34), c.mark ? YEL : { b: 0.25 });
        p.overGrad(
          boxPath(x, y, bw, h, 34),
          p.linear(x, 0, x + bw, 0, [
            [0.55, {}],
            [1, c.mark ? { r: 0.55 } : { b: 0.85 }],
          ]),
        );
        p.outline(boxPath(x, y, bw, h, 34), 11, { closed: true, weight: 0 });
        p.shape(ellipsePts(cx, y + 6, bw / 2, 34), c.mark ? { y: 0.6 } : { b: 0.5 }, 9, {
          closed: true,
        });
        p.shape(rectPts(x + 18, y + 96, bw - 36, 150), PAPER, 8, { closed: true });
        write(
          p,
          fit(p, c.value, { font: CODE, width: bw - 60, height: 130, max: 84, min: 24 }),
          cx,
          y + 172,
          { align: "center" },
        );
        if (c.name) {
          p.black(boxPath(x + 30, y + 288, bw - 60, 82, 12));
          write(
            p,
            fit(p, c.name, { font: HEAD, width: bw - 90, height: 70, max: 50, min: 20 }),
            cx,
            y + 331,
            { align: "center", spot: "#ffd21f" },
          );
        } else {
          disc(p, cx, y + 326, 44, RED);
          p.text(String(c.index), cx, y + 329, { font: HEAD, size: 52, fill: PAPER, outline: 8 });
        }
      };
      if (k === 0 || !old) stamp(p, since - 0.1 - i * 0.12, cx, y + h / 2, draw);
      else draw();
    });
  },

  bars(p, s, t) {
    const { marks } = s.plan,
      k = marks.findLastIndex((m) => t >= m),
      st = s.trace[k],
      since = t - marks[k],
      n = st.array.length,
      top = Math.max(...st.array);
    panel(p, 110, 60, 1700, 840, { back: RED, line: 10, d: 20 });
    p.fill(rectPts(115, 65, 1690, 830), { y: 0.14 });
    const w = Math.min(230, 1560 / n),
      at = (i) => 960 + (i - (n - 1) / 2) * w;
    const sorted = st.sorted ?? [],
      look = st.swap ?? st.compare ?? [];
    st.array.forEach((v, i) => {
      let x = at(i),
        up = 0;
      if (st.swap && st.swap.includes(i) && st.swap[0] !== st.swap[1]) {
        const from = at(st.swap[0] === i ? st.swap[1] : st.swap[0]),
          q = out3(since / 0.7);
        x = from + (x - from) * q;
        up = Math.sin(clamp(since / 0.7) * Math.PI) * (i === st.swap[0] ? 60 : 0);
      }
      const h = 90 + (v / top) * 520,
        bw = w - 40,
        ink = sorted.includes(i) ? GREEN : look.includes(i) ? (st.swap ? RED : YEL) : { b: 0.4 };
      const grow = k === 0 ? back((since - i * 0.1) / 0.4) : 1;
      if (grow <= 0) return;
      p.shape(rectPts(x - bw / 2, 790 - h * grow - up, bw, h * grow), ink, 10, {
        closed: true,
        weight: 0,
      });
      p.text(String(v), x, 790 - h * grow - up + 56, {
        font: HEAD,
        size: 62,
        fill: PAPER,
        outline: 12,
      });
    });
    p.black(rectPts(150, 786, 1620, 12));
    const word = st.swap ? "SWAP!" : st.compare ? "LOOK" : "DONE!";
    stamp(p, since, 1620, 140, () =>
      slip(p, word, 1610, 140, { size: 58, ink: st.swap ? RED : YEL, back: BLU, rot: 0.04 }),
    );
  },

  bug(p, s, t) {
    const { error, fixed } = s.plan,
      b = s.bug,
      phase = t >= fixed ? 2 : t >= error ? 1 : 0;
    rays(p, 1500, 540, { b: 0.3 }, t, 12);
    const src = (phase === 2 ? b.fixed : b.wrong).split("\n"),
      rh = 78,
      size = 46,
      H = 92 + src.length * rh + 24,
      shake = phase === 1 && t - error < 0.5 ? Math.sin(t * 70) * 9 : 0;
    // under the code: first nothing, then the error, then the reason. The pair stays in the middle of the page.
    const room = 800 - H;
    const note =
      phase === 0
        ? null
        : phase === 1
          ? fit(p, b.error, {
              font: CODE,
              width: 1060,
              height: room - 50,
              max: 46,
              min: 26,
              lh: 1.25,
            })
          : fit(p, b.why, { width: 840, height: room - 40, max: 54, min: 28 });
    const h = note ? Math.max(170, note.h + 90) : 0,
      pair = (x) => 480 - (H + (x ? x + 44 : 0)) / 2;
    const top = phase === 1 ? pair(0) + (pair(h) - pair(0)) * out3((t - error) / 0.3) : pair(h),
      y = top + H + 44;
    stamp(p, phase === 2 ? t - fixed : t, 640, top + H / 2, () => {
      p.save();
      p.translate(shake, 0);
      window_(
        p,
        70,
        top,
        1140,
        H,
        phase === 2 ? `${s.file}: fixed` : `${s.file}: find the bug`,
        PAPER,
        phase === 2 ? GREEN : YEL,
      );
      src.forEach((line, k) => {
        const yy = top + 92 + (k + 0.5) * rh,
          mark = phase === 2 ? b.fixedLine === k + 1 : phase === 1 && b.wrongLine === k + 1;
        if (mark) {
          p.spot(rectPts(75, yy - rh / 2 + 2, 1130, rh - 4), phase === 2 ? "#cdeaa0" : "#ffb9b0");
          p.black(rectPts(74, yy - rh / 2 - 1, 1132, 5));
          p.black(rectPts(74, yy + rh / 2 - 4, 1132, 5));
        }
        codeLine(p, line, 112, yy, size);
      });
      p.restore();
    });
    if (phase === 1)
      stamp(p, t - error - 0.15, 640, y + h / 2, () => {
        screen(p, 70, y, 1140, h, YEL);
        write(p, note, 112, y + h / 2, { spot: "#ffb0a0" });
      });
    if (phase === 2)
      stamp(p, t - fixed - 0.5, 640, y + h / 2, () => {
        panel(p, 70, y, 1140, h, { back: BLU });
        p.fill(rectPts(74, y + 4, 210, h - 8), YEL);
        p.black(rectPts(282, y, 7, h));
        p.text("WHY", 178, y + h / 2 + 2, { font: HEAD, size: 62 });
        write(p, note, 324, y + h / 2);
      });
    if (phase < 2) {
      const run = phase === 0 ? Math.sin(t * 0.9) * 50 : 0;
      p.save();
      drawArt(
        p,
        "bug",
        1540 + run,
        500,
        phase === 1 ? 520 : 440,
        phase === 1 ? t * 2 : t,
        Math.sin(t * 0.9) * 0.1,
      );
      p.restore();
      stamp(p, t - 0.3, 1540, 140, () =>
        slip(p, "BUG OF THE CHAPTER", 1540, 130, { size: 42, back: BLU, rot: 0.03 }),
      );
    } else {
      stamp(p, t - fixed, 1540, 500, () => drawArt(p, "crabup", 1540, 540, 540, t));
      stamp(p, t - fixed - 0.3, 1540, 170, () =>
        slip(p, "FIXED!", 1540, 160, { size: 84, ink: GREEN, back: YEL, rot: -0.05 }),
      );
    }
  },

  joke(p, s, t) {
    rays(p, 960, 520, { y: 1 }, t, 16);
    const { parts, marks } = s.plan,
      wide = 1180;
    drawArt(p, s.art, 1560, 560, 620, t);
    const fits = parts.map((x, k) =>
      fit(p, x, {
        font: HEAD,
        width: wide - 110,
        height: parts.length === 1 ? 560 : k ? 400 : 320,
        max: k ? 96 : 76,
        min: 40,
        lh: 1.08,
      }),
    );
    const hs = fits.map((f) => f.h + 76),
      total = hs.reduce((a, b) => a + b) + (hs.length - 1) * 46;
    let y = 490 - total / 2;
    fits.forEach((f, k) => {
      const yy = y,
        h = hs[k];
      y += h + 46;
      stamp(
        p,
        t - marks[k],
        70 + wide / 2,
        yy + h / 2,
        () => {
          panel(p, 70 + k * 30, yy, wide, h, { ink: k ? YEL : PAPER, back: BLU, line: 10 });
          write(p, f, 70 + k * 30 + 52, yy + h / 2 + 4);
        },
        k ? 0.012 : -0.012,
      );
    });
  },

  challenge(p, s, t) {
    rays(p, 420, 520, { r: 0.55 }, t, 14);
    stamp(p, t - 0.2, 420, 520, () => {
      disc(p, 434, 534, 330, BLU);
      disc(p, 420, 520, 326, PAPER, 11);
      drawArt(p, s.art, 420, 520, 460, t);
    });
    stamp(
      p,
      t - 0.35,
      1300,
      470,
      () => {
        panel(p, 800, 210, 1020, 520, { back: RED, line: 10, d: 20 });
        write(
          p,
          fit(p, s.text, { font: HEAD, width: 900, height: 400, max: 78, min: 44, lh: 1.14 }),
          860,
          480,
        );
      },
      0.008,
    );
    stamp(p, t - 0.6, 1180, 190, () =>
      slip(p, "YOUR TURN", 1130, 190, { size: 76, ink: RED, back: YEL, rot: -0.04 }),
    );
    stamp(p, t - s.plan.pause, 1480, 820, () => {
      slip(p, "PAUSE AND TRY IT", 1420, 830, { size: 56, ink: YEL, back: BLU, rot: 0.02 });
      drawArt(p, "pause", 1010, 826, 150, t);
    });
  },

  end(p, s, t) {
    const ways = [
        [YEL, "compu"],
        [{ b: 0.35 }, "crabup"],
        [RED, "cup"],
        [{ r: 0.3 }, "you"],
        [GREEN, "samosa"],
        [BLU, "star"],
      ],
      front = (t - s.plan.wave) * 900;
    p.fill(PAGE, PAPER);
    for (let j = 0; j < 4; j++)
      for (let i = 0; i < 7; i++) {
        const x = 137 + i * 274,
          y = 135 + j * 270,
          show = t - 0.05 * (i + j * 2);
        if (show < 0) continue;
        const turned = front - Math.hypot(x - 960, y - 540),
          q = clamp(turned / 260),
          flip = Math.max(0.03, Math.abs(Math.cos(q * Math.PI)));
        const [ink, art] = q > 0.5 ? ways[(i * 2 + j * 3) % ways.length] : [YEL, "compu"];
        stamp(p, show, x, y, () => {
          p.save();
          p.translate(x, y);
          p.scale(flip, 1);
          p.fill(rectPts(-137, -135, 274, 270), ink);
          drawArt(p, art, 0, 0, 220, t + i);
          p.outline(rectPts(-137, -135, 274, 270), 8, { closed: true, weight: 0 });
          p.restore();
        });
      }
    stamp(
      p,
      t - s.plan.last,
      960,
      520,
      () => {
        panel(p, 230, 360, 1460, 320, { ink: PAPER, back: RED, line: 12, d: 22 });
        const f = fit(p, s.text, { font: HEAD, width: 1340, height: 250, max: 120, min: 60 });
        write(p, f, 960, 524, { align: "center" });
      },
      -0.015,
    );
  },

  thumb(p, s) {
    GROUNDS.yellow(p);
    rays(p, 1380, 560, { r: 0.6 }, 0, 14);
    disc(p, 1404, 584, 440, BLU, 12);
    disc(p, 1380, 560, 434, PAPER, 14);
    p.overGrad(
      ellipsePts(1380, 560, 426, 426),
      p.radial(1380, 560, 120, 426, [
        [0, {}],
        [1, { b: 0.45 }],
      ]),
    );
    drawArt(p, "serve", 1330, 500, 640, 0.4);
    drawArt(p, "crabup", 1660, 850, 420, 0.4);
    const f = fit(p, s.text, { font: HEAD, width: 900, height: 620, max: 210, min: 90, lh: 1 });
    write(p, f, 70, 560, {
      fill: PAPER,
      outline: f.size * 0.18,
      shadow: { dx: 16, dy: 16, ink: RED },
    });
    slip(p, s.chip, 480, 145, { size: 56, ink: PAPER, back: RED, rot: -0.03 });
    slip(p, s.sticker, 420, 960, { size: 84, ink: RED, back: BLU, rot: 0.02 });
  },
};

/** A program window: a black bar with three dots and the file name. */
function window_(p, x, y, w, h, name, ink = PAPER, bar = YEL) {
  panel(p, x, y, w, h, { ink, back: BLU, line: 10, d: 18 });
  p.black(rectPts(x, y, w, 74));
  [RED, YEL, PAPER].forEach((c, k) => p.fill(ellipsePts(x + 44 + k * 44, y + 38, 14, 14), c));
  p.text(name, x + 180, y + 40, {
    font: CODE,
    weight: 700,
    size: 36,
    align: "left",
    spot: bar === GREEN ? "#b9d86a" : "#ffd21f",
  });
}
const KEYWORDS =
  /^(and|def|elif|else|False|for|if|import|in|not|or|range|return|True|while|from|break)$/;
const TOKEN =
  /(#.*$)|(f?"(?:[^"\\]|\\.)*"?|f?'(?:[^'\\]|\\.)*'?)|(\b[A-Za-z_]\w*\b)|(\b\d+(?:\.\d+)?\b)|(\s+)|(.)/g;
function codeLine(p, line, x, y, size) {
  const cw = p.measure("0000000000", { font: CODE, weight: 700, size }) / 10;
  for (const m of line.matchAll(TOKEN)) {
    if (m[5]) continue;
    const spot = m[1]
      ? "#7d7666"
      : m[2]
        ? "#15509a"
        : m[3] && KEYWORDS.test(m[3])
          ? "#d01b25"
          : m[4]
            ? "#a3167a"
            : "#141414";
    p.text(m[0], x + m.index * cw, y, { font: CODE, weight: 700, size, align: "left", spot });
  }
}

const captionBar = (p, s, t) => {
  const c = s.plan.caps.findLast((x) => t >= x.s);
  if (!c || t > c.until) return;
  const size = 38,
    font = BODY,
    weight = 700,
    o = { font, weight, size },
    space = p.measure("a b", o) - p.measure("ab", o);
  const ws = c.words.map((w) => p.measure(w.text, o)),
    total = ws.reduce((a, b) => a + b) + space * (ws.length - 1);
  p.black(boxPath(960 - total / 2 - 34, 968, total + 68, 74, 16));
  let x = 960 - total / 2;
  c.words.forEach((w, k) => {
    const on = t >= w.s && t < (c.words[k + 1]?.s ?? w.e + 0.3);
    p.text(w.text, x, 1006, { ...o, align: "left", spot: on ? "#ffd21f" : "#f8f2e2" });
    x += ws[k] + space;
  });
};

/** Draws one scene at time t (seconds from its start). */
export const drawScene = (p, ch, s, t) => {
  const ray = ["title", "end", "thumb"].includes(s.kind) ? null : ground(p, ch, s);
  SCENES[s.kind](p, s, t, ch, ray);
  if (s.plan?.caps && s.kind !== "joke") captionBar(p, s, t);
};
