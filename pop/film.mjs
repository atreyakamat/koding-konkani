// The film: which scene shows at a frame, the change from one poster to the next, and the camera.
import { ellipsePts, rectPts } from "./print.mjs";
import { FPS, TRANSITION } from "./timing.mjs";
import { drawScene } from "./scenes.mjs";

const ease = (x) => 1 - (1 - Math.min(1, Math.max(0, x))) ** 3;

/** chapters: [{ ep, title, scenes: schedule(...) }]. Draws a frame on the three layers; the caller prints it. */
export const drawFrame = (pop, chapter, frame) => {
  const { scenes } = chapter;
  const k = Math.max(
      0,
      scenes.findLastIndex((s) => frame >= s.start),
    ),
    s = scenes[k],
    t = (frame - s.start) / FPS;
  const cam = { x: 960, y: 540, zoom: 1 };
  if (s.kind === "title" && t < 1.3) {
    // from a few big dots back to the whole poster
    const q = ease(t / 1.3),
      zoom = Math.exp(Math.log(11) * (1 - q));
    cam.zoom = zoom;
    cam.x = 960 + 440 * (1 - 1 / zoom) * (zoom > 1 ? 1 : 0);
    cam.y = 540 + 60 * (1 - 1 / zoom);
  }
  pop.begin(cam, { desk: null });
  if (k === 0 || t >= TRANSITION) {
    drawScene(pop, chapters(chapter, s), s, t);
    return;
  }
  const prev = scenes[k - 1],
    q = ease(t / TRANSITION);
  drawScene(pop, chapters(chapter, prev), prev, prev.dur - 1 / FPS);
  pop.save();
  if (k % 3 === 2) {
    // through a round hole
    const r = 20 + q * 1150,
      hole = ellipsePts(960, 540, r, r, 60);
    pop.black(ellipsePts(960, 540, r + 26, r + 26, 60));
    pop.clip(hole);
  } else {
    // the next print slides over the last one
    const [dx, dy] = k % 3 ? [0, 1080 * (1 - q)] : [1920 * (1 - q), 0];
    pop.black(dx ? rectPts(dx - 22, 0, 22, 1080) : rectPts(0, dy - 22, 1920, 22));
    pop.translate(dx, dy);
    pop.clip(rectPts(0, 0, 1920, 1080));
  }
  drawScene(pop, chapters(chapter, s), s, t);
  pop.restore();
};
/** The sample takes scenes from several chapters; such a scene carries its own chapter. */
const chapters = (chapter, scene) => scene.chapter ?? chapter;
export const frameCount = (chapter) => {
  const s = chapter.scenes.at(-1);
  return s.start + s.count;
};
