// The render page. It asks scripts/lib/render_server.mts for work, draws the frames on the graphics card and sends them
// back as NV12 pictures, in order. It runs in Edge or Chrome, opened by scripts/basics.mts.
import { createLayers, createPrinter } from "./print.mjs";
import { drawFrame } from "./film.mjs";
import { schedule } from "./timing.mjs";

const BATCH = 6; // frames in one message
const state = document.getElementById("state");
const post = async (path, body) => {
  const r = await fetch(path, { method: "POST", body });
  if (!r.ok) throw new Error(`${path}: ${await r.text()}`);
  return r;
};

const run = async () => {
  for (const font of [
    '400 40px "Archivo Black"',
    '700 40px "Space Grotesk"',
    '700 40px "JetBrains Mono"',
  ]) {
    if (!(await document.fonts.load(font)).length)
      throw new Error(`The font ${font} did not load.`);
  }
  const printer = createPrinter(document.getElementById("screen"));
  await post("/hello", printer.renderer);
  const pop = createLayers((width, height) =>
    Object.assign(document.createElement("canvas"), { width, height }),
  );
  const buffers = [0, 1].map(() => new Uint8Array(printer.bytes * BATCH));

  for (;;) {
    const job = await (await fetch("/job")).json();
    if (job.done) {
      state.textContent = "Done";
      return;
    }
    const chapter = { ...job.chapter, scenes: schedule(job.chapter.scenes) };
    let sending = Promise.resolve(),
      which = 0,
      filled = 0,
      sent = 0;
    const flush = async () => {
      if (!filled) return;
      await sending; // one message on its way at a time keeps the order
      sending = post(
        `/frames?job=${job.id}&first=${sent}`,
        buffers[which].subarray(0, filled * printer.bytes),
      );
      sending.catch(() => {}); // the next `await sending` reports it
      sent += filled;
      filled = 0;
      which = 1 - which;
    };
    const collect = async () => {
      if (filled === BATCH) await flush();
      // flush switched to the other buffer, which is free once the message before the last one has arrived
      await printer.collect(buffers[which], filled * printer.bytes);
      filled += 1;
    };
    for (let f = job.from; f < job.to; f++) {
      if (printer.full()) await collect();
      drawFrame(pop, chapter, f);
      printer.submit(pop, {});
      if (f % 30 === 0) state.textContent = `${job.name}: ${f} of ${job.to}`;
    }
    while (printer.pending()) await collect();
    await flush();
    await sending;
    await post(`/end?job=${job.id}`, "");
  }
};
run().catch((e) => {
  state.textContent = String(e);
  return fetch("/error", { method: "POST", body: String(e?.stack ?? e) });
});
