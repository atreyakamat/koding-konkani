// The pictures of the Crab Shack, drawn in code with the four print plates.
// Every picture fits a box of 400 x 400 around (0, 0). `t` is the time in seconds since the picture appeared.
import { T, ellipsePts, rectPts, boxPath } from "./print.mjs";

const PAPER = T.white,
  RED = T.red,
  YEL = T.yellow,
  BLU = T.blue;
const DARK = { r: 0.25, b: 1 };
const GREY = { b: 0.22 };
const BROWN = { r: 0.75, y: 1, b: 0.35 };
const TEA = { r: 0.6, y: 1, b: 0.12 };
const W = 9; // outline width

const wave = (t, speed = 1, size = 1) => Math.sin(t * Math.PI * 2 * speed) * size;
const oval = (x, y, rx, ry = rx, n = 40) => ellipsePts(x, y, rx, ry, n);
const at = (p, x, y, rot, size, draw) => {
  p.save();
  p.translate(x, y);
  if (rot) p.rotate(rot);
  if (size !== 1) p.scale(size);
  draw();
  p.restore();
};
const shape = (p, s, ink, w = W) => p.shape(s, ink, w, { closed: true });
const word = (p, text, x, y, size, o = {}) =>
  p.text(text, x, y, { font: '"Archivo Black"', size, ...o });
const stroke = (p, pts, w = W) => {
  const fine = [];
  for (let k = 0; k < pts.length - 1; k++)
    for (let i = 0; i < 6; i++)
      fine.push([
        pts[k][0] + ((pts[k + 1][0] - pts[k][0]) * i) / 6,
        pts[k][1] + ((pts[k + 1][1] - pts[k][1]) * i) / 6,
      ]);
  p.line([...fine, pts.at(-1)], w, { taper: 0.1, tmin: 0.7, weight: 0 });
};
const eyes = (p, x, y, gap, r, t, look = 0) => {
  const open = t % 3.4 > 3.25 ? 0.12 : 1;
  for (const s of [-1, 1]) {
    shape(p, oval(x + s * gap, y, r, r * open, 24), PAPER, W * 0.8);
    if (open === 1) p.black(oval(x + s * gap + look * r * 0.4, y + r * 0.1, r * 0.42, r * 0.5, 16));
  }
};
const steam = (p, x, y, t) => {
  for (let k = -1; k <= 1; k++) {
    const pts = [];
    for (let i = 0; i <= 14; i++)
      pts.push([x + k * 42 + Math.sin(i * 0.55 + t * 3 + k) * 11, y - i * 6.5]);
    stroke(p, pts, 8);
  }
};
const note = (p, x, y, w, h, rot = 0) =>
  at(p, x, y, rot, 1, () => {
    shape(p, rectPts(-w / 2, -h / 2, w, h), { y: 1, b: 0.45 });
    shape(p, oval(0, 0, h * 0.28), PAPER, 6);
  });

/** Compu: a friendly old computer with arms. mood: happy, confused, serve, dizzy */
const compu = (p, t, mood = "happy") => {
  const bob = wave(t, 0.5, 4);
  stroke(
    p,
    [
      [-60, 120],
      [-62, 178],
      [-92, 182],
    ],
    12,
  );
  stroke(
    p,
    [
      [60, 120],
      [62, 178],
      [92, 182],
    ],
    12,
  );
  const lift = mood === "serve" ? -70 : mood === "happy" ? wave(t, 1, 16) - 30 : 30;
  stroke(
    p,
    [
      [-138, 20 + bob],
      [-176, 60],
      [-168, 96],
    ],
    12,
  );
  stroke(
    p,
    [
      [138, 20 + bob],
      [180, 10 + lift / 2],
      [172, -10 + lift],
    ],
    12,
  );
  at(p, 0, bob, mood === "dizzy" ? wave(t, 0.8, 0.07) : 0, 1, () => {
    shape(p, boxPath(-142, -150, 284, 250, 34), { b: 0.3 }, 11);
    p.over(boxPath(60, -140, 72, 230, 26), { b: 0.6 });
    shape(p, boxPath(-112, -122, 224, 160, 20), YEL, 8);
    const look = mood === "confused" ? wave(t, 0.4, 1) : 0;
    eyes(p, 0, -62, 46, 25, t, look);
    if (mood === "confused")
      stroke(
        p,
        [
          [-34, 8],
          [-12, -4],
          [10, 8],
          [34, -4],
        ],
        9,
      );
    else if (mood === "dizzy") shape(p, oval(0, 4, 15, 18, 20), RED, 7);
    else p.shape(ellipsePts(0, -8, 38, 30, 20, 0, Math.PI), RED, 8, { closed: true });
    p.black(boxPath(-106, 60, 64, 14, 6));
    shape(p, oval(88, 67, 13), RED, 6);
    stroke(
      p,
      [
        [0, -152],
        [0, -182],
      ],
      9,
    );
    shape(p, oval(0, -190, 13), RED, 7);
    shape(
      p,
      [
        [-30, 104],
        [-30, 140],
        [0, 122],
        [30, 140],
        [30, 104],
        [0, 122],
        [-30, 104],
      ],
      RED,
      6,
    );
  });
  if (mood === "serve") {
    shape(p, oval(172, -92, 62, 14), YEL, 8);
    at(p, 172, -146, 0, 0.32, () => ART.cup(p, t));
  }
  if (mood === "confused")
    word(p, "?", 168, -132 + wave(t, 0.7, 8), 110, { fill: YEL, outline: 14 });
};

/** Xecxec the crab. pose: idle, up, wave, snap */
const crab = (p, t, pose = "idle") => {
  const bob = wave(t, 0.6, 5),
    legs = wave(t, 2, 6);
  for (const s of [-1, 1])
    for (let k = 0; k < 3; k++) {
      const x = s * (70 + k * 34),
        kick = (k % 2 ? 1 : -1) * legs;
      stroke(
        p,
        [
          [x, 90 + bob],
          [x + s * 46, 104 + kick],
          [x + s * 58, 158],
        ],
        13,
      );
    }
  const claw = (s, lift) => {
    stroke(
      p,
      [
        [s * 110, 40 + bob],
        [s * 150, 20 + lift * 0.4],
        [s * 150, -20 + lift],
      ],
      17,
    );
    at(p, s * 150, -58 + lift, s * (pose === "snap" ? wave(t, 2, 0.25) : 0.15), 1, () => {
      shape(p, oval(0, 0, 50, 42), RED);
      p.over(ellipsePts(0, 8, 40, 28, 24, 0, Math.PI), { b: 0.3 });
      shape(
        p,
        [
          [-16, -50],
          [0, -6],
          [16, -50],
          [-16, -50],
        ],
        PAPER,
        7,
      );
    });
  };
  claw(-1, pose === "up" ? -70 + wave(t, 1.5, 12) : 0);
  claw(1, pose === "up" ? -70 - wave(t, 1.5, 12) : pose === "wave" ? -50 + wave(t, 1.2, 26) : 0);
  at(p, 0, bob, 0, 1, () => {
    stroke(
      p,
      [
        [-44, -30],
        [-54, -92],
      ],
      11,
    );
    stroke(
      p,
      [
        [44, -30],
        [54, -92],
      ],
      11,
    );
    shape(p, oval(0, 52, 134, 92), RED, 12);
    p.overGrad(
      oval(0, 52, 128, 86),
      p.linear(0, 40, 0, 144, [
        [0, {}],
        [1, { b: 0.55 }],
      ]),
    );
    p.over(oval(-58, 4, 34, 13), { y: 1 });
    eyes(p, 0, -104, 54, 29, t);
    for (const s of [-1, 1]) p.fill(oval(s * 78, 62, 19, 12), { r: 1, y: 0.8 });
    p.shape(ellipsePts(0, 48, 42, 36, 20, 0, Math.PI), PAPER, 9, { closed: true });
  });
};

const person = (p, t, shirt = BLU, hair = true) => {
  p.shape(
    [
      [-120, 200],
      [-112, 96],
      [-60, 58],
      [60, 58],
      [112, 96],
      [120, 200],
    ],
    shirt,
    11,
    { closed: true },
  );
  p.over(
    [
      [40, 62],
      [112, 96],
      [120, 200],
      [56, 200],
    ],
    { b: 0.5, r: 0.3 },
  );
  shape(
    p,
    [
      [-26, 30],
      [-26, 70],
      [0, 92],
      [26, 70],
      [26, 30],
    ],
    { r: 0.45 },
    7,
  );
  shape(p, oval(0, -46 + wave(t, 0.4, 2), 82, 94), { r: 0.28 }, 11);
  eyes(p, 0, -52, 32, 15, t);
  p.shape(ellipsePts(0, -14, 27, 20, 16, 0, Math.PI), PAPER, 7, { closed: true });
  if (hair)
    p.black([
      [-92, -40],
      [-98, -120],
      [-40, -164],
      [40, -162],
      [96, -120],
      [92, -44],
      [70, -92],
      [10, -100],
      [-50, -88],
      [-78, -60],
    ]);
};

const paperSheet = (p, lines = 4, tick = true) =>
  at(p, 0, 0, -0.06, 1, () => {
    p.fill(rectPts(-118, -160, 260, 344), BLU);
    shape(p, rectPts(-136, -178, 260, 344), PAPER, 10);
    for (let k = 0; k < lines; k++) {
      const y = -122 + k * (270 / lines);
      if (tick) {
        shape(p, rectPts(-112, y - 15, 30, 30), YEL, 6);
        stroke(
          p,
          [
            [-108, y],
            [-98, y + 12],
            [-76, y - 22],
          ],
          8,
        );
      }
      p.black(rectPts(-64, y - 6, 150 - (k % 2) * 40, 12));
    }
  });

const wheel = (p, x, y, r) => {
  p.black(oval(x, y, r));
  shape(p, oval(x, y, r * 0.5), PAPER, 5);
};
const burst = (n, r0, r1, rot = 0) => {
  const o = [];
  for (let k = 0; k <= n * 2; k++) {
    const a = rot + (k * Math.PI) / n,
      r = k % 2 ? r0 : r1;
    o.push([Math.cos(a) * r, Math.sin(a) * r]);
  }
  return o;
};

export const ART = {
  crab: (p, t) => crab(p, t),
  crabup: (p, t) => crab(p, t, "up"),
  crabwave: (p, t) => crab(p, t, "wave"),
  crabsnap: (p, t) => crab(p, t, "snap"),
  compu: (p, t) => compu(p, t),
  confused: (p, t) => compu(p, t, "confused"),
  serve: (p, t) => compu(p, t, "serve"),
  dizzy: (p, t) => compu(p, t, "dizzy"),
  you: (p, t) => person(p, t, YEL),
  rohan: (p, t) => person(p, t, BLU),
  maria: (p, t) => {
    p.black([
      [-104, 70],
      [-116, -60],
      [-60, -172],
      [60, -172],
      [116, -60],
      [104, 70],
    ]);
    person(p, t, RED, false);
    p.black([
      [-84, -60],
      [-70, -130],
      [0, -146],
      [70, -130],
      [84, -60],
      [30, -104],
      [-30, -104],
    ]);
  },
  cup: (p, t) => {
    steam(p, 0, -92, t);
    shape(
      p,
      [
        ...ellipsePts(104, 34, 62, 56, 30, -1.5, 1.6),
        ...ellipsePts(104, 34, 34, 30, 24, 1.5, -1.5),
      ],
      PAPER,
    );
    p.shape("M-128 -58 L-96 118 Q-90 146 -58 146 L58 146 Q90 146 96 118 L128 -58 Z", PAPER, 11);
    p.overGrad(
      "M-110 30 L-96 118 Q-90 146 -58 146 L58 146 Q90 146 96 118 L110 30 Z",
      p.linear(0, 20, 0, 146, [
        [0, {}],
        [1, { r: 0.7 }],
      ]),
    );
    shape(p, oval(0, -58, 128, 30), TEA, 10);
    p.shape(oval(0, 166, 158, 20), RED, 9, { closed: true });
  },
  water: (p) => {
    p.shape(
      [
        [-84, -150],
        [-62, 164],
        [62, 164],
        [84, -150],
      ],
      PAPER,
      11,
      { closed: true },
    );
    p.fill(
      [
        [-72, -40],
        [-58, 158],
        [58, 158],
        [72, -40],
      ],
      { b: 0.38 },
    );
    shape(p, oval(0, -40, 72, 15), { b: 0.16 }, 7);
    p.outline(
      [
        [-84, -150],
        [-62, 164],
        [62, 164],
        [84, -150],
      ],
      11,
      { closed: true },
    );
  },
  kettle: (p, t) => {
    steam(p, 182, -70, t);
    shape(
      p,
      [
        [110, 20],
        [176, -50],
        [200, -40],
        [150, 80],
        [110, 96],
      ],
      RED,
    );
    stroke(
      p,
      [
        [-90, -76],
        [-70, -164],
        [70, -164],
        [90, -76],
      ],
      20,
    );
    p.shape("M-110 -70 Q-160 130 -120 150 L120 150 Q160 130 110 -70 Z", RED, 12);
    p.overGrad(
      "M-110 -70 Q-160 130 -120 150 L120 150 Q160 130 110 -70 Z",
      p.linear(-120, 0, 140, 0, [
        [0.3, {}],
        [1, { b: 0.7 }],
      ]),
    );
    shape(p, oval(0, -74, 110, 24), YEL);
    shape(p, oval(0, -106, 20), YEL, 8);
    p.fill(oval(-78, 10, 14, 44), PAPER);
    for (let k = -2; k <= 2; k++)
      shape(
        p,
        [
          [k * 44 - 15, 196],
          [k * 44, 160 + wave(t + k * 0.3, 2, 8)],
          [k * 44 + 15, 196],
        ],
        YEL,
        6,
      );
  },
  packet: (p) =>
    at(p, 0, 0, 0.05, 1, () => {
      p.fill(rectPts(-90, -140, 210, 320), BLU);
      shape(p, rectPts(-110, -160, 210, 320), { y: 1, b: 0.5 }, 11);
      p.over(rectPts(50, -160, 50, 320), { b: 0.85 });
      shape(p, rectPts(-110, -160, 210, 46), YEL, 9);
      shape(p, oval(-5, 20, 78), PAPER, 9);
      word(p, "TEA", -5, 24, 62);
    }),
  sugar: (p) => {
    for (const [x, y, c] of [
      [-70, 110, PAPER],
      [66, 110, PAPER],
      [0, 6, PAPER],
    ]) {
      shape(
        p,
        [
          [x - 62, y - 40],
          [x, y - 72],
          [x + 62, y - 40],
          [x + 62, y + 36],
          [x, y + 70],
          [x - 62, y + 36],
        ],
        c,
        9,
      );
      p.fill(
        [
          [x, y - 8],
          [x + 58, y - 38],
          [x + 58, y + 34],
          [x, y + 64],
        ],
        { b: 0.3 },
      );
      stroke(
        p,
        [
          [x - 62, y - 40],
          [x, y - 8],
          [x + 62, y - 40],
        ],
        7,
      );
      stroke(
        p,
        [
          [x, y - 8],
          [x, y + 70],
        ],
        7,
      );
    }
    at(p, 30, -126, -0.5, 1, () => {
      stroke(
        p,
        [
          [0, 0],
          [170, 0],
        ],
        15,
      );
      shape(p, oval(-20, 0, 48, 28), YEL, 9);
    });
  },
  list: (p) => paperSheet(p, 4),
  steps: (p) => {
    [RED, YEL, BLU].forEach((c, k) => {
      shape(p, rectPts(-180 + k * 110, 70 - k * 90, 140, 110 + k * 90), c, 11);
      word(p, String(k + 1), -110 + k * 110, 124 - k * 90, 78, { fill: PAPER, outline: 12 });
    });
    at(p, 148, -160, 0, 0.3, () => ART.flag(p, 0));
  },
  flag: (p, t) => {
    stroke(
      p,
      [
        [-90, 190],
        [-90, -180],
      ],
      18,
    );
    const top = [],
      low = [];
    for (let k = 0; k <= 12; k++) {
      const y = Math.sin(k * 0.6 + t * 4) * 12;
      top.push([-84 + k * 20, -172 + y]);
      low.unshift([-84 + k * 20, -20 + y]);
    }
    shape(p, [...top, ...low], RED);
  },
  phone: (p) =>
    at(p, 0, 0, 0.08, 1, () => {
      p.fill(boxPath(-76, -172, 200, 364, 30), BLU);
      p.black(boxPath(-100, -190, 200, 364, 30));
      p.fill(boxPath(-82, -158, 164, 284, 8), { y: 1 });
      p.fill(rectPts(-82, -158, 164, 76), RED);
      p.fill(oval(0, 150, 13), PAPER);
      shape(p, oval(0, -10, 46, 30), PAPER, 7);
      for (let k = 0; k < 3; k++) p.black(rectPts(-58, 48 + k * 24, 116 - k * 22, 10));
    }),
  cash: (p, t) => {
    shape(p, boxPath(-160, -180, 320, 230, 18), BLU, 12);
    shape(p, rectPts(-116, -148, 232, 104), { y: 0.5 }, 8);
    word(p, "HELLO", 0, -94, 54);
    p.black(boxPath(-120, 4, 240, 24, 6));
    note(p, 0, 84 + wave(t, 0.5, 8), 196, 108, 0);
  },
  lift: (p, t) => {
    shape(p, rectPts(-150, -190, 300, 380), { b: 0.25 }, 12);
    const g = 22 + 22 * (0.5 + wave(t, 0.25, 0.5));
    p.fill(rectPts(-112, -110, 224, 300), YEL);
    shape(p, rectPts(-112, -110, 112 - g, 300), PAPER, 8);
    shape(p, rectPts(g, -110, 112 - g, 300), PAPER, 8);
    p.black(rectPts(-60, -172, 120, 46));
    word(p, "3", 0, -148, 38, { spot: "#ffd21f" });
  },
  switch: (p, t) => {
    shape(p, boxPath(-110, -170, 220, 340, 22), PAPER, 12);
    const on = Math.floor(t / 1.6) % 2 === 0;
    shape(p, rectPts(-50, -100, 100, 200), on ? YEL : GREY, 10);
    shape(p, rectPts(-50, on ? -100 : 0, 100, 100), on ? RED : DARK, 10);
    word(p, on ? "1" : "0", 0, on ? -48 : 52, 70, { fill: PAPER, outline: 10 });
  },
  chip: (p) => {
    for (let k = -2; k <= 2; k++)
      for (const s of [-1, 1]) {
        stroke(
          p,
          [
            [k * 48, s * 110],
            [k * 48, s * 180],
          ],
          14,
        );
        stroke(
          p,
          [
            [s * 110, k * 48],
            [s * 180, k * 48],
          ],
          14,
        );
      }
    shape(p, boxPath(-126, -126, 252, 252, 16), DARK, 12);
    shape(p, rectPts(-74, -74, 148, 148), YEL, 9);
    word(p, "1 2 3", 0, 2, 42);
  },
  counter: (p, t) => {
    at(p, -80, -40, 0, 0.5, () => ART.cup(p, t));
    at(p, 86, -36, 0, 0.44, () => ART.kettle(p, t));
    shape(p, rectPts(-190, 50, 380, 40), YEL, 11);
    shape(p, rectPts(-170, 90, 340, 100), RED, 11);
    p.over(rectPts(-170, 90, 340, 100), { b: 0.25 });
  },
  cupboard: (p) => {
    shape(p, rectPts(-160, -186, 320, 372), BROWN, 12);
    for (let j = 0; j < 3; j++) {
      p.fill(rectPts(-136, -164 + j * 116, 272, 98), PAPER);
      p.outline(rectPts(-136, -164 + j * 116, 272, 98), 7, { closed: true });
      for (let i = 0; i < 3; i++)
        shape(
          p,
          boxPath(-122 + i * 86, -140 + j * 116, 70, 74, 10),
          [RED, YEL, BLU][(i + j) % 3],
          7,
        );
    }
  },
  box: (p) => {
    p.shape(
      "M-140 -40 L-130 150 Q-130 172 -100 172 L100 172 Q130 172 130 150 L140 -40 Z",
      { b: 0.3 },
      12,
    );
    p.over(
      [
        [60, -40],
        [140, -40],
        [128, 166],
        [60, 170],
      ],
      { b: 0.65 },
    );
    shape(p, oval(0, -44, 140, 34), { b: 0.55 }, 10);
    shape(p, oval(-20, -120, 120, 30), { b: 0.16 }, 10);
    shape(p, oval(-20, -142, 20, 14), RED, 7);
    shape(p, rectPts(-78, 26, 156, 84), YEL, 9);
    word(p, "tea", 0, 68, 58);
  },
  coin: (p, t) => {
    const k = Math.cos(t * 1.4);
    const w = Math.max(0.14, Math.abs(k));
    shape(p, oval(14, 10, 160 * w + 10, 160), RED, 10);
    shape(p, oval(0, 0, 160 * w, 160), YEL, 12);
    p.outline(oval(0, 0, 124 * w, 124), 7, { closed: true });
    if (w > 0.5)
      at(p, 0, 0, 0, 1, () => {
        p.transform(w, 0, 0, 1, 0, 0);
        word(p, "Rs", 0, 6, 110);
      });
  },
  receipt: (p) => {
    const z = [];
    for (let k = 0; k <= 10; k++) z.push([120 - k * 24, 180 - (k % 2) * 22]);
    shape(p, [[-120, -184], [120, -184], ...z], PAPER, 11);
    p.black(rectPts(-84, -150, 168, 20));
    for (let k = 0; k < 4; k++) {
      p.black(rectPts(-84, -96 + k * 42, 92, 11));
      p.black(rectPts(44, -96 + k * 42, 40, 11));
    }
    shape(p, rectPts(-90, 74, 180, 52), YEL, 8);
    word(p, "Rs 95", 0, 101, 36);
  },
  samosa: (p, t) => {
    steam(p, 0, -120, t);
    shape(p, oval(0, 130, 178, 40), { b: 0.25 }, 10);
    p.shape(
      "M0 -130 Q30 -130 46 -96 L150 84 Q166 126 120 130 L-120 130 Q-166 126 -150 84 L-46 -96 Q-30 -130 0 -130 Z",
      { r: 0.4, y: 1 },
      12,
    );
    p.over("M30 -120 L150 84 Q166 126 120 130 L20 130 Z", { r: 0.75 });
    for (const [x, y] of [
      [-50, 40],
      [10, -20],
      [40, 70],
      [-90, 96],
      [-10, 90],
    ])
      p.black(oval(x, y, 7, 5, 10));
  },
  pao: (p) => {
    shape(p, oval(0, 120, 184, 44), PAPER, 10);
    for (const x of [-78, 78]) {
      p.shape(
        `M${x - 98} 90 Q${x - 104} -60 ${x} -64 Q${x + 104} -60 ${x + 98} 90 Q${x} 128 ${x - 98} 90 Z`,
        { r: 0.35, y: 1 },
        11,
      );
      p.over(ellipsePts(x + 20, 30, 74, 74, 20, -1, 1.6), { r: 0.7 });
      p.fill(oval(x - 34, -14, 24, 12), PAPER);
    }
  },
  train: (p, t) => {
    const roll = wave(t, 2, 2);
    stroke(
      p,
      [
        [-196, 120],
        [196, 120],
      ],
      10,
    );
    [
      [-176, YEL, "0"],
      [-54, RED, "1"],
      [68, BLU, "2"],
    ].forEach(([x, c, n]) => {
      shape(p, boxPath(x, -50 + roll, 112, 130, 12), c, 10);
      shape(p, rectPts(x + 22, -28 + roll, 68, 52), PAPER, 7);
      word(p, n, x + 56, 0 + roll, 42);
      wheel(p, x + 28, 94, 22);
      wheel(p, x + 84, 94, 22);
    });
  },
  bus: (p, t) => {
    const r = wave(t, 2, 2);
    shape(p, boxPath(-186, -110 + r, 372, 190, 26), YEL, 12);
    p.over(rectPts(-180, 20 + r, 360, 54), { r: 0.6 });
    for (let k = 0; k < 4; k++) shape(p, rectPts(-160 + k * 84, -80 + r, 66, 70), { b: 0.25 }, 8);
    wheel(p, -106, 92, 38);
    wheel(p, 106, 92, 38);
  },
  book: (p) => {
    p.fill(
      [
        [-176, -110],
        [0, -76],
        [176, -110],
        [190, 140],
        [0, 176],
        [-190, 140],
      ],
      RED,
    );
    p.outline(
      [
        [-176, -110],
        [0, -76],
        [176, -110],
        [190, 140],
        [0, 176],
        [-190, 140],
      ],
      11,
      { closed: true },
    );
    shape(
      p,
      [
        [-164, -130],
        [0, -96],
        [0, 146],
        [-170, 112],
      ],
      PAPER,
      9,
    );
    shape(
      p,
      [
        [164, -130],
        [0, -96],
        [0, 146],
        [170, 112],
      ],
      PAPER,
      9,
    );
    word(p, "tea", -84, -44, 44, { rot: 0.17 });
    word(p, "15", 84, -44, 48, { rot: -0.17 });
    word(p, "pao", -84, 34, 44, { rot: 0.17 });
    word(p, "40", 84, 34, 48, { rot: -0.17 });
  },
  key: (p, t) =>
    at(p, 0, 0, -0.6 + wave(t, 0.4, 0.06), 1, () => {
      shape(p, oval(-96, 0, 82), YEL, 12);
      shape(p, oval(-96, 0, 34), PAPER, 9);
      shape(
        p,
        [
          [-18, -22],
          [180, -22],
          [180, 70],
          [142, 70],
          [142, 22],
          [112, 22],
          [112, 54],
          [76, 54],
          [76, 22],
          [-18, 22],
        ],
        YEL,
        11,
      );
    }),
  bulb: (p, t) => {
    for (let k = 0; k < 9; k++) {
      const a = Math.PI * (1 + k / 8),
        r = 158 + wave(t + k * 0.1, 1, 8);
      stroke(
        p,
        [
          [Math.cos(a) * r, -40 + Math.sin(a) * r],
          [Math.cos(a) * (r + 34), -40 + Math.sin(a) * (r + 34)],
        ],
        11,
      );
    }
    p.shape(
      "M-50 84 Q-54 40 -88 16 Q-126 -24 -116 -74 Q-96 -156 0 -158 Q96 -156 116 -74 Q126 -24 88 16 Q54 40 50 84 Z",
      YEL,
      12,
    );
    p.over(ellipsePts(10, -50, 84, 92, 20, -0.9, 1.3), { r: 0.45 });
    stroke(
      p,
      [
        [-28, 76],
        [-30, -20],
        [0, 14],
        [30, -20],
        [28, 76],
      ],
      8,
    );
    for (let k = 0; k < 3; k++)
      shape(p, boxPath(-50 + k * 5, 84 + k * 30, 100 - k * 10, 28, 10), GREY, 8);
  },
  bug: (p, t) => {
    for (const s of [-1, 1])
      for (let k = -1; k <= 1; k++) {
        const y = 30 + k * 60;
        stroke(
          p,
          [
            [s * 90, y],
            [s * 146, y - 20 + wave(t + k * 0.2, 3, 8)],
            [s * 184, y + 26],
          ],
          13,
        );
      }
    stroke(
      p,
      [
        [-30, -118],
        [-70, -184],
      ],
      9,
    );
    stroke(
      p,
      [
        [30, -118],
        [70, -184],
      ],
      9,
    );
    shape(p, oval(0, -80, 74, 58), DARK, 11);
    shape(p, oval(0, 50, 120, 132), { y: 1, b: 0.6 }, 12);
    p.overGrad(
      oval(0, 50, 114, 126),
      p.linear(-100, 0, 120, 60, [
        [0.3, {}],
        [1, { b: 1 }],
      ]),
    );
    stroke(
      p,
      [
        [0, -78],
        [0, 180],
      ],
      10,
    );
    for (const [x, y] of [
      [-56, 10],
      [56, 10],
      [-50, 98],
      [50, 98],
    ])
      shape(p, oval(x, y, 24), RED, 7);
    eyes(p, 0, -92, 32, 19, t);
  },
  glass: (p, t) =>
    at(p, wave(t, 0.3, 14), wave(t, 0.42, 8), 0, 1, () => {
      at(p, 84, 84, 0.785, 1, () => shape(p, boxPath(0, -24, 156, 48, 18), RED, 11));
      shape(p, oval(-30, -30, 134), DARK, 12);
      shape(p, oval(-30, -30, 104), { b: 0.14 }, 9);
      p.fill(
        ellipsePts(-30, -30, 82, 82, 16, 3.4, 4.5).concat(
          ellipsePts(-30, -30, 60, 60, 16, 4.5, 3.4),
        ),
        PAPER,
      );
    }),
  duck: (p, t) =>
    at(p, 0, wave(t, 0.5, 6), 0, 1, () => {
      p.shape(
        "M-170 30 Q-120 40 -70 10 L30 10 Q130 10 150 60 Q150 160 0 164 Q-150 160 -170 30 Z",
        YEL,
        12,
      );
      p.over(ellipsePts(0, 70, 142, 90, 30, 0.1, 3), { r: 0.45 });
      shape(p, oval(64, -66, 84), YEL, 12);
      shape(
        p,
        [
          [138, -76],
          [196, -56],
          [138, -30],
        ],
        { r: 0.9, y: 1 },
        9,
      );
      shape(p, oval(84, -84, 17), PAPER, 7);
      p.black(oval(88, -82, 8));
      p.shape("M-90 50 Q-20 30 20 60 Q-10 120 -70 100 Z", { r: 0.3, y: 1 }, 9);
    }),
  coconut: (p, t) => {
    eyes(p, 0, 0, 0, 1, t);
    shape(p, oval(0, 20, 150), BROWN, 12);
    p.over(ellipsePts(0, 20, 140, 140, 30, -0.6, 1.9), { b: 0.7 });
    for (const [x, y] of [
      [-46, -34],
      [46, -34],
      [0, 34],
    ])
      p.black(oval(x, y, 21, 25));
    for (let k = -3; k <= 3; k++)
      stroke(
        p,
        [
          [k * 14, -128],
          [k * 32, -182],
        ],
        8,
      );
  },
  calendar: (p) => {
    p.fill(rectPts(-140, -120, 310, 310), BLU);
    shape(p, rectPts(-160, -140, 310, 310), PAPER, 11);
    shape(p, rectPts(-160, -140, 310, 78), RED, 11);
    for (const x of [-90, 80])
      stroke(
        p,
        [
          [x, -176],
          [x, -112],
        ],
        16,
      );
    for (let j = 0; j < 3; j++)
      for (let i = 0; i < 4; i++)
        shape(
          p,
          rectPts(-136 + i * 68, -38 + j * 66, 50, 48),
          (i + j * 4) % 5 === 2 ? YEL : PAPER,
          6,
        );
  },
  clock: (p, t) => {
    shape(p, oval(12, 12, 168), RED, 10);
    shape(p, oval(0, 0, 168), PAPER, 13);
    for (let k = 0; k < 12; k++) {
      const a = (k * Math.PI) / 6;
      stroke(
        p,
        [
          [Math.cos(a) * 128, Math.sin(a) * 128],
          [Math.cos(a) * 148, Math.sin(a) * 148],
        ],
        11,
      );
    }
    const a = t * 0.9 - 1.5,
      b = t * 0.12 - 0.4;
    stroke(
      p,
      [
        [0, 0],
        [Math.cos(a) * 112, Math.sin(a) * 112],
      ],
      13,
    );
    stroke(
      p,
      [
        [0, 0],
        [Math.cos(b) * 74, Math.sin(b) * 74],
      ],
      17,
    );
    shape(p, oval(0, 0, 15), YEL, 7);
  },
  dice: (p, t) =>
    at(p, 0, 0, wave(t, 0.3, 0.1), 1, () => {
      p.fill(boxPath(-112, -112, 280, 280, 40), BLU);
      shape(p, boxPath(-140, -140, 280, 280, 40), RED, 13);
      for (const [x, y] of [
        [-70, -70],
        [70, -70],
        [0, 0],
        [-70, 70],
        [70, 70],
      ])
        shape(p, oval(x, y, 27), PAPER, 7);
    }),
  scooter: (p, t) =>
    at(p, 0, wave(t, 2, 2), 0, 1, () => {
      shape(p, oval(-120, 110, 58), DARK, 11);
      shape(p, oval(-120, 110, 22), PAPER, 7);
      shape(p, oval(126, 110, 58), DARK, 11);
      shape(p, oval(126, 110, 22), PAPER, 7);
      p.shape(
        "M-186 70 Q-180 -20 -70 -16 L20 0 L40 70 L84 70 L72 -110 L108 -116 L140 40 Q150 70 130 110 L-60 110 Q-90 40 -186 70 Z",
        RED,
        12,
      );
      p.over(
        [
          [-170, 50],
          [-60, 110],
          [40, 110],
          [20, 40],
          [-120, 20],
        ],
        { b: 0.4 },
      );
      p.black(boxPath(-166, -52, 170, 38, 16));
      stroke(
        p,
        [
          [74, -108],
          [40, -150],
        ],
        14,
      );
      shape(p, oval(112, -84, 24), YEL, 8);
    }),
  rain: (p, t) => {
    for (let k = 0; k < 7; k++) {
      const y = ((k * 53 + t * 260) % 200) + 0;
      stroke(
        p,
        [
          [-150 + k * 50, y],
          [-160 + k * 50, y + 36],
        ],
        9,
      );
    }
    p.shape(
      "M-176 20 Q-170 -150 0 -156 Q170 -150 176 20 Q140 -14 104 16 Q52 -18 0 16 Q-52 -18 -104 16 Q-140 -14 -176 20 Z",
      RED,
      12,
    );
    p.over("M0 -156 Q170 -150 176 20 Q140 -14 104 16 Q80 -100 0 -156 Z", { b: 0.4 });
    stroke(
      p,
      [
        [0, 10],
        [0, 160],
        [-34, 180],
        [-56, 150],
      ],
      14,
    );
    stroke(
      p,
      [
        [0, -156],
        [0, -184],
      ],
      12,
    );
  },
  cloud: (p) => {
    p.shape(
      "M-140 80 Q-200 70 -186 10 Q-176 -40 -116 -36 Q-96 -120 0 -116 Q84 -116 104 -40 Q180 -48 186 16 Q190 76 130 80 Z",
      PAPER,
      12,
    );
    p.over("M-130 78 Q-60 20 20 50 Q100 30 180 30 Q170 78 130 80 Z", { b: 0.4 });
  },
  sun: (p, t) => {
    shape(p, burst(12, 124, 184, t * 0.25), RED, 10);
    shape(p, oval(0, 0, 112), YEL, 12);
    eyes(p, 0, -14, 38, 17, t);
    p.shape(ellipsePts(0, 22, 36, 26, 18, 0, Math.PI), RED, 8, { closed: true });
  },
  stall: (p, t) => {
    for (const x of [-150, 150])
      stroke(
        p,
        [
          [x, -60],
          [x, 184],
        ],
        16,
      );
    shape(p, rectPts(-184, 70, 368, 112), BLU, 12);
    word(p, "CRAB SHACK", 0, 128, 43, { fill: YEL, outline: 9 });
    at(p, 0, 4, 0, 0.42, () => crab(p, t, "wave"));
    for (let k = 0; k < 6; k++) {
      const x = -192 + k * 64;
      p.shape(
        `M${x + 8} -180 L${x + 56} -180 L${x + 64} -84 Q${x + 32} -44 ${x} -84 Z`,
        k % 2 ? PAPER : RED,
        9,
      );
    }
  },
  mega: (p, t) => {
    at(p, -20, 0, -0.18, 1, () => {
      shape(p, rectPts(-130, 40, 44, 104), DARK, 9);
      shape(
        p,
        [
          [-160, -46],
          [-60, -46],
          [110, -140],
          [110, 140],
          [-60, 46],
          [-160, 46],
        ],
        RED,
        12,
      );
      p.over(
        [
          [-160, 6],
          [-60, 6],
          [110, 40],
          [110, 140],
          [-60, 46],
          [-160, 46],
        ],
        { b: 0.45 },
      );
      shape(p, oval(110, 0, 32, 140), YEL, 11);
    });
    for (let k = 0; k < 3; k++) {
      const r = 56 + k * 34 + wave(t, 1.5, 5);
      stroke(p, ellipsePts(104, -18, r, r, 12, -0.7, 0.45), 11);
    }
  },
  quotes: (p) => {
    for (const [x, s] of [
      [-96, 1],
      [96, -1],
    ])
      at(p, x, 0, s === 1 ? 0 : Math.PI, 1, () => {
        for (const d of [-42, 42])
          p.shape(
            `M${d - 32} 10 Q${d - 36} -84 ${d + 32} -104 L${d + 32} -70 Q${d + 4} -56 ${d + 6} -24 L${d + 36} -24 L${d + 36} 44 L${d - 32} 44 Z`,
            s === 1 ? RED : BLU,
            10,
          );
      });
  },
  gear: (p, t) =>
    at(p, 0, 0, t * 0.5, 1, () => {
      const o = [];
      for (let k = 0; k <= 40; k++) {
        const r = k % 4 < 2 ? 172 : 128,
          a = (k * Math.PI) / 20;
        o.push([Math.cos(a) * r, Math.sin(a) * r]);
      }
      shape(p, o, BLU, 12);
      shape(p, oval(0, 0, 62), YEL, 11);
    }),
  loop: (p, t) =>
    at(p, 0, 0, t * 0.9, 1, () => {
      for (const s of [0, Math.PI])
        at(p, 0, 0, s, 1, () => {
          shape(
            p,
            [
              ...ellipsePts(0, 0, 160, 160, 24, 0.35, 2.7),
              ...ellipsePts(0, 0, 96, 96, 24, 2.7, 0.35),
            ],
            s ? RED : YEL,
            11,
          );
          at(p, Math.cos(0.35) * 128, Math.sin(0.35) * 128, 0.35, 1, () =>
            shape(
              p,
              [
                [-72, 8],
                [72, 8],
                [0, -78],
              ],
              s ? RED : YEL,
              11,
            ),
          );
        });
    }),
  trophy: (p) => {
    for (const s of [-1, 1])
      stroke(
        p,
        [
          [s * 96, -110],
          [s * 170, -100],
          [s * 150, -10],
          [s * 70, 16],
        ],
        18,
      );
    p.shape("M-112 -150 L112 -150 Q110 40 0 60 Q-110 40 -112 -150 Z", YEL, 12);
    p.over("M30 -150 L112 -150 Q110 40 0 60 Q40 0 30 -150 Z", { r: 0.5 });
    stroke(
      p,
      [
        [0, 60],
        [0, 116],
      ],
      26,
    );
    shape(p, boxPath(-90, 112, 180, 60, 8), RED, 11);
    word(p, "1", -14, -56, 100);
  },
  jackfruit: (p) => {
    p.shape(
      "M-20 -150 Q140 -150 146 20 Q140 176 0 180 Q-140 176 -146 20 Q-140 -140 -20 -150 Z",
      { y: 1, b: 0.5 },
      12,
    );
    for (let j = -3; j <= 3; j++)
      for (let i = -2; i <= 2; i++) {
        const x = i * 52 + (j % 2) * 26,
          y = 14 + j * 44;
        if ((x / 130) ** 2 + ((y - 14) / 150) ** 2 < 0.92)
          shape(
            p,
            [
              [x - 15, y + 12],
              [x, y - 15],
              [x + 15, y + 12],
            ],
            { y: 1, b: 0.8 },
            5,
          );
      }
    stroke(
      p,
      [
        [-10, -150],
        [10, -192],
      ],
      20,
    );
  },
  keyboard: (p, t) => {
    shape(p, boxPath(-190, -96, 380, 200, 20), { b: 0.3 }, 12);
    const hit = Math.floor(t * 3) % 15;
    for (let j = 0; j < 3; j++)
      for (let i = 0; i < 5; i++) {
        const on = j * 5 + i === (hit * 7) % 15;
        shape(
          p,
          boxPath(-168 + i * 69, -76 + j * 54 + (on ? 5 : 0), 58, 42, 8),
          on ? YEL : PAPER,
          6,
        );
      }
    p.black(boxPath(-90, 84, 180, 10, 4));
  },
  globe: (p, t) => {
    shape(p, oval(0, 0, 168), { b: 0.45 }, 13);
    p.save();
    p.clip(oval(0, 0, 164));
    const s = ((t * 24) % 420) - 210;
    for (const d of [-420, 0, 420]) {
      p.fill(oval(s + d - 60, -50, 78, 54), { y: 1, b: 0.45 });
      p.fill(oval(s + d + 70, 60, 66, 76), { y: 1, b: 0.45 });
    }
    p.restore();
    for (const r of [60, 120]) p.outline(oval(0, 0, r, 168), 6, { closed: true });
    stroke(
      p,
      [
        [-166, 0],
        [166, 0],
      ],
      6,
    );
    p.outline(oval(0, 0, 168), 13, { closed: true });
  },
  snake: (p, t) => {
    const a = [],
      n = 60;
    for (let k = 0; k <= n; k++)
      a.push([-160 + (k / n) * 290, 60 + Math.sin((k / n) * 10 + t * 2) * 62 - (k / n) * 90]);
    p.fill(p.ribbon(a, 76, { taper: 0.25, tmin: 0.25 }), T.black || DARK);
    p.fill(p.ribbon(a, 54, { taper: 0.25, tmin: 0.2 }), { y: 1, b: 0.55 });
    const [x, y] = a[n];
    shape(p, oval(x + 16, y - 6, 56, 44), { y: 1, b: 0.55 }, 10);
    eyes(p, x + 20, y - 26, 22, 14, t);
    stroke(
      p,
      [
        [x + 68, y + 4],
        [x + 100, y + 2],
      ],
      7,
    );
  },
  ask: (p, t) =>
    at(p, 0, 0, wave(t, 0.4, 0.06), 1, () => {
      shape(p, oval(14, 14, 176), BLU, 10);
      shape(p, oval(0, 0, 176), YEL, 13);
      word(p, "?", 0, 12, 270, { fill: RED, outline: 20 });
    }),
  tick: (p) => {
    shape(p, oval(14, 14, 172), BLU, 10);
    shape(p, oval(0, 0, 172), { y: 1, b: 0.5 }, 13);
    shape(
      p,
      [
        [-106, 4],
        [-66, -40],
        [-22, 6],
        [74, -92],
        [112, -52],
        [-22, 84],
      ],
      PAPER,
      11,
    );
  },
  cross: (p) => {
    shape(p, oval(14, 14, 172), BLU, 10);
    shape(p, oval(0, 0, 172), RED, 13);
    at(p, 0, 0, Math.PI / 4, 1, () =>
      shape(
        p,
        [
          [-30, -116],
          [30, -116],
          [30, -30],
          [116, -30],
          [116, 30],
          [30, 30],
          [30, 116],
          [-30, 116],
          [-30, 30],
          [-116, 30],
          [-116, -30],
          [-30, -30],
        ],
        PAPER,
        11,
      ),
    );
  },
  pencil: (p, t) =>
    at(p, 0, 0, -0.75 + wave(t, 0.8, 0.05), 1, () => {
      shape(p, rectPts(-120, -36, 240, 72), YEL, 11);
      p.over(rectPts(-120, 8, 240, 28), { r: 0.55 });
      shape(p, rectPts(120, -36, 48, 72), RED, 11);
      shape(
        p,
        [
          [-120, -36],
          [-196, 0],
          [-120, 36],
        ],
        { r: 0.25, y: 0.5 },
        10,
      );
      p.black([
        [-166, -14],
        [-196, 0],
        [-166, 14],
      ]);
    }),
  cook: (p, t) => {
    person(p, t, PAPER, false);
    p.shape(
      "M-84 -110 Q-130 -150 -84 -184 Q-50 -214 0 -196 Q50 -214 84 -184 Q130 -150 84 -110 Z",
      PAPER,
      11,
    );
    p.over("M10 -110 Q70 -150 60 -196 Q130 -180 84 -110 Z", { b: 0.35 });
  },
  chair: (p) => {
    shape(p, boxPath(-110, -180, 220, 170, 20), RED, 12);
    for (const x of [-60, 0, 60]) shape(p, boxPath(x - 14, -150, 28, 110, 8), PAPER, 7);
    shape(p, boxPath(-130, 0, 260, 42, 12), RED, 12);
    for (const x of [-104, 104])
      stroke(
        p,
        [
          [x, 42],
          [x * 1.12, 190],
        ],
        18,
      );
  },
  sofa: (p) => {
    shape(p, boxPath(-150, -110, 300, 170, 40), RED, 12);
    p.over(boxPath(-150, -40, 300, 100, 30), { b: 0.3 });
    shape(p, boxPath(-110, 10, 108, 70, 16), YEL, 9);
    shape(p, boxPath(2, 10, 108, 70, 16), YEL, 9);
    for (const s of [-1, 1]) shape(p, boxPath(s * 156 - 34, -30, 68, 150, 28), RED, 12);
    for (const x of [-140, 140])
      stroke(
        p,
        [
          [x, 122],
          [x, 158],
        ],
        18,
      );
  },
  bat: (p, t) => {
    at(p, -30, 0, 0.5, 1, () => {
      shape(p, boxPath(-38, -60, 76, 246, 20), { r: 0.35, y: 1 }, 11);
      shape(p, boxPath(-16, -190, 32, 132, 10), BLU, 10);
    });
    shape(p, oval(120, -90 + wave(t, 0.8, 16), 48), RED, 11);
    stroke(p, ellipsePts(120, -90 + wave(t, 0.8, 16), 24, 46, 14, -1.4, 1.4), 6);
  },
  hand: (p, t) =>
    at(p, 0, 0, wave(t, 0.5, 0.05), 1, () => {
      shape(p, oval(0, 0, 176), YEL, 12);
      for (const a of [-0.35, 0.3])
        at(p, 10, 20, a, 1, () => shape(p, boxPath(-22, -150, 44, 160, 22), { r: 0.28 }, 10));
      shape(p, boxPath(-62, -4, 134, 124, 44), { r: 0.28 }, 11);
      for (const y of [32, 66])
        stroke(
          p,
          [
            [20, y],
            [66, y],
          ],
          9,
        );
    }),
  heart: (p, t) =>
    at(p, 0, 0, 0, 1 + wave(t, 1, 0.04), () => {
      p.shape(
        "M0 160 C-220 10 -180 -150 -80 -146 C-30 -144 0 -110 0 -80 C0 -110 30 -144 80 -146 C180 -150 220 10 0 160 Z",
        RED,
        13,
      );
      p.over("M0 160 C220 10 180 -150 120 -140 C140 -40 90 60 0 160 Z", { b: 0.4 });
      p.fill(oval(-92, -76, 26, 34), PAPER);
    }),
  star: (p, t) =>
    at(p, 0, 0, wave(t, 0.3, 0.08), 1, () => {
      const o = burst(5, 78, 184, -Math.PI / 2 + Math.PI / 5);
      p.save();
      p.translate(14, 14);
      p.fill(o, RED);
      p.restore();
      shape(p, o, YEL, 13);
    }),
  hash: (p) => {
    at(p, 0, 0, 0.12, 1, () => {
      for (const d of [-58, 58]) {
        shape(p, rectPts(d - 22, -170, 44, 340), RED, 10);
      }
      for (const d of [-58, 58]) {
        shape(p, rectPts(-170, d - 22, 340, 44), YEL, 10);
      }
    });
  },
  colon: (p) => {
    for (const y of [-84, 84]) {
      p.fill(oval(14, y + 14, 66), BLU);
      shape(p, oval(0, y, 66), RED, 13);
    }
  },
  indent: (p) => {
    [
      [-170, 250, RED],
      [-60, 230, YEL],
      [-60, 170, YEL],
      [-170, 210, BLU],
    ].forEach(([x, w, c], k) => shape(p, boxPath(x, -160 + k * 86, w, 58, 12), c, 10));
    stroke(
      p,
      [
        [-166, -44],
        [-96, -44],
      ],
      10,
    );
    stroke(
      p,
      [
        [-120, -68],
        [-92, -44],
        [-120, -20],
      ],
      10,
    );
  },
  sleep: (p, t) => {
    shape(p, oval(-20, 20, 150), YEL, 12);
    p.fill(oval(50, -20, 128), T.white);
    word(p, "z", 60, 40, 90 + wave(t, 0.6, 8));
    word(p, "Z", 120, -60, 130 + wave(t + 0.4, 0.6, 8));
  },
  hall: (p) => {
    shape(
      p,
      [
        [-186, -40],
        [0, -176],
        [186, -40],
      ],
      RED,
      12,
    );
    shape(p, rectPts(-160, -40, 320, 220), PAPER, 12);
    for (const x of [-110, 0, 110]) {
      shape(p, rectPts(x - 20, -10, 40, 190), { b: 0.25 }, 8);
    }
    shape(p, oval(0, -96, 26), YEL, 8);
  },
  curry: (p, t) => {
    steam(p, 0, -60, t);
    p.shape("M-170 10 Q-150 150 -60 160 L60 160 Q150 150 170 10 Z", BLU, 12);
    shape(p, oval(0, 10, 170, 42), { r: 0.8, y: 1 }, 11);
    for (const [x, y] of [
      [-70, 6],
      [20, 20],
      [80, 0],
    ])
      shape(p, oval(x, y, 24, 12), YEL, 6);
  },
  door: (p) => {
    shape(p, rectPts(-130, -190, 260, 380), YEL, 12);
    p.fill(rectPts(-100, -160, 200, 350), DARK);
    shape(
      p,
      [
        [-100, -160],
        [40, -120],
        [40, 190],
        [-100, 190],
      ],
      RED,
      11,
    );
    shape(p, oval(14, 40, 13), YEL, 6);
  },
  film: (p, t) => {
    at(p, 0, -120, -0.12 + wave(t, 0.3, 0.05), 1, () => {
      shape(p, rectPts(-170, -36, 340, 62), PAPER, 11);
      for (let k = 0; k < 4; k++)
        p.black([
          [-150 + k * 90, -34],
          [-106 + k * 90, -34],
          [-128 + k * 90, 24],
          [-170 + k * 90, 24],
        ]);
    });
    shape(p, rectPts(-170, -70, 340, 230), BLU, 12);
    shape(
      p,
      [
        [-46, -24],
        [-46, 112],
        [70, 44],
      ],
      YEL,
      11,
    );
  },
  pause: (p) => {
    shape(p, oval(14, 14, 172), BLU, 10);
    shape(p, oval(0, 0, 172), RED, 13);
    for (const x of [-46, 46]) shape(p, boxPath(x - 24, -86, 48, 172, 8), PAPER, 10);
  },
  name: (p) => {
    p.fill(boxPath(-166, -106, 352, 232, 20), BLU);
    shape(p, boxPath(-180, -120, 352, 232, 20), RED, 12);
    p.fill(rectPts(-160, -46, 312, 130), PAPER);
    word(p, "HELLO, I AM", -4, -82, 34, { fill: PAPER });
    word(p, "Maria", -4, 20, 88);
  },
  thermo: (p, t) => {
    shape(p, boxPath(-44, -186, 88, 280, 44), PAPER, 12);
    shape(p, oval(0, 120, 74), RED, 12);
    const h = 120 + wave(t, 0.3, 50);
    p.fill(rectPts(-18, 90 - h, 36, h + 20), RED);
    for (let k = 0; k < 5; k++)
      stroke(
        p,
        [
          [56, -140 + k * 44],
          [96, -140 + k * 44],
        ],
        9,
      );
  },
  bars: (p) => {
    [
      [-170, 120, RED],
      [-82, 220, YEL],
      [6, 320, BLU],
      [94, 180, RED],
    ].forEach(([x, h, c]) => shape(p, rectPts(x, 170 - h, 74, h), c, 11));
    stroke(
      p,
      [
        [-192, 172],
        [192, 172],
      ],
      13,
    );
  },
  pile: (p) => {
    [
      [10, 120, -0.05],
      [-8, 62, 0.06],
      [6, 4, -0.03],
      [-4, -56, 0.05],
    ].forEach(([x, y, r], k) =>
      at(p, x, y, r, 1, () => {
        shape(p, rectPts(-130, -56, 260, 112), k % 2 ? PAPER : YEL, 10);
        word(p, `Rs ${[75, 120, 40, 95][k]}`, 0, 2, 50);
      }),
    );
  },
};

/** Draws a picture by its name from the script. */
export const drawArt = (p, name, x, y, size, t, rot = 0) => {
  const draw = ART[name];
  if (!draw) throw new Error(`There is no picture "${name}".`);
  p.save();
  p.translate(x, y);
  if (rot) p.rotate(rot);
  p.scale(size / 400);
  draw(p, t);
  p.restore();
};
