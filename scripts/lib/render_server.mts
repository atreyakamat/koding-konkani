/**
 * Renders chapters: a small local web server gives work to the page in pop/, which draws on the graphics card. The
 * frames come back here and go straight into ffmpeg, which encodes them on the graphics card.
 */
import { spawn, spawnSync, type ChildProcess } from "node:child_process";
import { once } from "node:events";
import { createReadStream, existsSync, mkdirSync } from "node:fs";
import { createServer, type IncomingMessage, type Server, type ServerResponse } from "node:http";
import type { AddressInfo } from "node:net";
import { extname, join } from "node:path";
import { drawsOn, gpuLoad, type Encoder, type Gpu } from "./gpu.mts";
import { findBrowser, ROOT, tool } from "./tools.mts";

export const FPS = 30;
const FRAME_BYTES = 1920 * 1080 * 1.5;
const TYPES: Record<string, string> = {
  ".html": "text/html",
  ".mjs": "text/javascript",
  ".woff2": "font/woff2",
};
const FILES = /^\/(pop\/[a-z]+\.(?:html|mjs)|audio\/fonts\/[A-Za-z-]+\.woff2)$/;

export type Job = {
  name: string;
  /** Chapter data for the page, before schedule(). */
  chapter: unknown;
  from: number;
  to: number;
  out: string;
  /** Makes one 1280 x 720 JPG (the YouTube thumbnail) in place of a video. */
  still?: boolean;
};
export type Result = { name: string; frames: number; seconds: number };
export type Load = { draw: number; encode: number; count: number };

const clock = (sec: number): string =>
  sec >= 3600
    ? `${Math.floor(sec / 3600)} h ${Math.round((sec % 3600) / 60)} min`
    : `${Math.floor(sec / 60)} min ${Math.round(sec % 60)} s`;

const startEncoder = (
  job: Job,
  encoder: Encoder,
): { child: ChildProcess; errors: () => string } => {
  const input = `-hide_banner -loglevel error -y -f rawvideo -pix_fmt nv12 -s 1920x1080 -r ${FPS} -color_range tv -colorspace bt709 -i -`;
  const output = job.still
    ? ["-frames:v", "1", "-vf", "scale=1280:720:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc", "-q:v", "2"]
    : encoder.args;
  const child = spawn(tool("ffmpeg"), [...input.split(" "), ...output, job.out], {
    stdio: ["pipe", "ignore", "pipe"],
  });
  let text = "";
  child.stderr?.on("data", (d) => (text = (text + d).slice(-2000)));
  child.stdin?.on("error", () => {}); // the exit code and the text say why
  return { child, errors: () => text };
};

const openBrowser = (url: string, show: boolean): ChildProcess => {
  const profile = join(ROOT, "out", "basics", ".browser");
  mkdirSync(profile, { recursive: true });
  const flags = [
    `--user-data-dir=${profile}`,
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-extensions",
    "--disable-sync",
    "--mute-audio",
    // draw on the strong card, and stop when there is none: no software drawing
    "--force_high_performance_gpu",
    "--ignore-gpu-blocklist",
    "--enable-gpu-rasterization",
    "--disable-software-rasterizer",
    ...(process.platform === "win32" ? ["--use-angle=d3d11"] : []),
    // full speed in the background
    "--disable-background-timer-throttling",
    "--disable-renderer-backgrounding",
    "--disable-backgrounding-occluded-windows",
    ...(show ? ["--window-size=1280,800", `--app=${url}`] : ["--headless=new", url]),
  ];
  return spawn(findBrowser(), flags, { stdio: "ignore" });
};

export const renderJobs = async (
  jobs: Job[],
  {
    gpu,
    encoder,
    show = false,
    onDone,
  }: { gpu: Gpu; encoder: Encoder; show?: boolean; onDone?: (r: Result) => void },
): Promise<{ results: Result[]; load: Load | null }> => {
  const results: Result[] = [];
  const total = jobs.reduce((a, j) => a + j.to - j.from, 0);
  let current: {
    job: Job;
    id: number;
    frames: number;
    t0: number;
    enc: ReturnType<typeof startEncoder>;
  } | null = null;
  let next = 0;
  let made = 0;
  let lastSign = Date.now();
  let firstFrame = 0;
  let browser: ChildProcess | null = null;
  const load = { draw: 0, encode: 0, count: 0 };
  let finish: (e?: Error) => void = () => {};
  const finished = new Promise<void>((ok, no) => (finish = (e) => (e ? no(e) : ok())));

  const body = async (req: IncomingMessage): Promise<string> => {
    let s = "";
    for await (const d of req) s += d;
    return s;
  };
  const nextJob = (): string => {
    if (current) throw new Error("the page asked for new work too early");
    const job = jobs[next];
    if (!job) {
      finish();
      return JSON.stringify({ done: true });
    }
    console.log(`\n${job.name}: ${job.to - job.from} frames (${clock((job.to - job.from) / FPS)})`);
    current = { job, id: next++, frames: 0, t0: Date.now(), enc: startEncoder(job, encoder) };
    return JSON.stringify({ ...job, id: current.id, out: undefined });
  };
  const frames = async (req: IncomingMessage, at: URLSearchParams): Promise<void> => {
    if (
      !current ||
      Number(at.get("job")) !== current.id ||
      Number(at.get("first")) !== current.frames
    )
      throw new Error("frames came in the wrong order");
    const { stdin } = current.enc.child;
    const gone = once(current.enc.child, "close");
    let bytes = 0;
    for await (const chunk of req) {
      bytes += chunk.length;
      if (!stdin?.write(chunk)) await Promise.race([once(stdin!, "drain"), gone]);
      if (current.enc.child.exitCode !== null)
        throw new Error(`the encoder stopped: ${current.enc.errors()}`);
    }
    if (bytes % FRAME_BYTES) throw new Error("half a frame came in");
    firstFrame ||= Date.now();
    current.frames += bytes / FRAME_BYTES;
    made += bytes / FRAME_BYTES;
  };
  const end = async (): Promise<void> => {
    if (!current) throw new Error("no work is open");
    const { job, enc } = current;
    const closed = once(enc.child, "close");
    enc.child.stdin?.end();
    const [code] = await closed;
    if (code !== 0) throw new Error(`the encoder stopped: ${enc.errors()}`);
    if (current.frames !== job.to - job.from)
      throw new Error(`${job.name}: some frames are missing`);
    const result = {
      name: job.name,
      frames: current.frames,
      seconds: (Date.now() - current.t0) / 1000,
    };
    results.push(result);
    current = null;
    console.log(
      `${job.name}: done in ${clock(result.seconds)}, ${(result.frames / result.seconds).toFixed(0)} frames a second`,
    );
    onDone?.(result);
  };

  const answer = async (req: IncomingMessage, res: ServerResponse): Promise<void> => {
    lastSign = Date.now();
    const url = new URL(req.url ?? "/", "http://127.0.0.1");
    if (req.method === "POST") {
      if (url.pathname === "/hello") {
        const renderer = await body(req);
        console.log(`The browser draws with: ${renderer}`);
        if (!drawsOn(renderer, gpu))
          throw new Error(
            `The browser does not draw on ${gpu.name}. In Windows open Settings, System, Display, Graphics. Add ${findBrowser()} and choose High performance. Then run the command again.`,
          );
      } else if (url.pathname === "/frames") await frames(req, url.searchParams);
      else if (url.pathname === "/end") await end();
      else if (url.pathname === "/error") throw new Error(`the page stopped: ${await body(req)}`);
      res.end("ok");
      return;
    }
    if (url.pathname === "/job") {
      res.setHeader("content-type", "application/json").end(nextJob());
      return;
    }
    const file = FILES.exec(url.pathname)?.[1];
    if (!file || !existsSync(join(ROOT, file))) {
      res.writeHead(404).end();
      return;
    }
    res.writeHead(200, { "content-type": TYPES[extname(file)], "cache-control": "no-store" });
    createReadStream(join(ROOT, file)).pipe(res);
  };
  const server: Server = createServer((req, res) => {
    answer(req, res).catch((e: Error) => {
      if (!res.headersSent) res.writeHead(500);
      res.end(e.message);
      finish(e);
    });
  });
  server.requestTimeout = 0;
  server.listen(0, "127.0.0.1");
  await once(server, "listening");

  const timer = setInterval(() => {
    if (Date.now() - lastSign > 180_000)
      finish(
        new Error(
          "the page gave no sign for 3 minutes. Run the command again with --show to see it.",
        ),
      );
    if (!current || !made) return;
    const now = gpuLoad();
    if (now) {
      load.draw += now.draw;
      load.encode += now.encode;
      load.count += 1;
    }
    const speed = made / ((Date.now() - firstFrame) / 1000 || 1);
    console.log(
      `  ${((100 * made) / total).toFixed(1)}%  ${speed.toFixed(0)} frames a second  ${clock((total - made) / speed)} left${now ? `  card: drawing ${now.draw}%, encoding ${now.encode}%` : ""}`,
    );
  }, 10_000);
  const stop = (): void => {
    if (browser?.pid && process.platform === "win32")
      spawnSync(
        join(process.env.SystemRoot ?? String.raw`C:\Windows`, "System32", "taskkill.exe"),
        ["/PID", String(browser.pid), "/T", "/F"],
        { stdio: "ignore" },
      );
    else browser?.kill();
    current?.enc.child.kill();
  };
  const interrupted = (): void => {
    stop();
    process.exit(130);
  };
  process.once("SIGINT", interrupted);
  try {
    browser = openBrowser(
      `http://127.0.0.1:${(server.address() as AddressInfo).port}/pop/index.html`,
      show,
    );
    browser.on("error", (e) => finish(new Error(`the browser does not start: ${e.message}`)));
    browser.on("exit", () =>
      setTimeout(() => finish(new Error("the browser closed before the work was done")), 3000),
    );
    await finished;
  } finally {
    clearInterval(timer);
    process.off("SIGINT", interrupted);
    stop();
    server.close();
    server.closeAllConnections();
  }
  return {
    results,
    load: load.count
      ? { draw: load.draw / load.count, encode: load.encode / load.count, count: load.count }
      : null,
  };
};
