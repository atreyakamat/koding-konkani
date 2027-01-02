/**
 * The 2-hour "Programming basics" video in pop art style. One video file, drawn and encoded on the graphics card.
 *
 *   npm run basics:check               build the chapters from docs/basics-course/ and check them (no video)
 *   npm run basics:gpu                 show the graphics card and test that the browser and the encoder use it
 *   npm run basics:sample              a sample of about 3 minutes: look, voice, speed
 *   npm run basics:all                 everything: voice, picture, sound, one video file, thumbnail, upload text
 *   npm run basics:render -- 3 [5]     only these chapters
 *   npm run basics:join                only the last step
 *
 * The long video is made in 17 parts inside one run, so a power cut costs one part and not the whole night. Run the same
 * command again to go on. A part is made again only when its text, voice or look changed. Old videos are renamed to
 * *.old-<time>.mp4, never deleted. Everything goes to out/basics/. Nothing is uploaded.
 *
 * Add --show to see the browser window.
 */
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import {
  existsSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  renameSync,
  statSync,
  writeFileSync,
} from "node:fs";
import { isAbsolute, join } from "node:path";
import { loadChapter, scriptPath, voiceDir } from "../pop/data.mjs";
import { captions, schedule } from "../pop/timing.mjs";
import { chapterProblems, formatStamp } from "../src/lib/chapters.ts";
import { requireGpu, type Encoder } from "./lib/gpu.mts";
import { FPS, renderJobs, type Job, type Load } from "./lib/render_server.mts";
import { fail, findBrowser, ROOT, tool } from "./lib/tools.mts";

const PYTHON = process.env.KK_PYTHON ?? join(ROOT, ".venv", "Scripts", "python.exe");
const OUT = join(ROOT, "out", "basics");
const PARTS = join(OUT, "parts");
const FINAL = join(OUT, "programming-basics-1080.mp4");
const SAMPLES_PER_FRAME = 48000 / FPS;
/** Scenes of the sample: [chapter, scene numbers]. Two chapters, so that the voice is ready quickly. */
const SAMPLE: [number, number[]][] = [
  [1, [1, 2, 6, 9]],
  [9, [3, 6]],
];

type Scene = {
  start: number;
  count: number;
  id: number;
  kind: string;
  chapter?: { ep: number };
  plan: { events: { t: number; name: string; gain: number }[] };
};
type Chapter = { ep: number; title: string; youtube: string; scenes: unknown[] };
type Upload = {
  title: string;
  otherTitles: string[];
  description: string[];
  tags: string[];
  thumbnail: { text: string; chip: string; sticker: string };
};

const show = process.argv.includes("--show");
const [command, ...rest] = process.argv.slice(2).filter((a) => a !== "--show");
const pad = (n: number): string => String(n).padStart(2, "0");
const sha = (...parts: (string | Buffer)[]): string => {
  const h = createHash("sha256");
  for (const p of parts) h.update(p);
  return h.digest("hex");
};
const read = (path: string): string | null =>
  existsSync(path) ? readFileSync(path, "utf-8").trim() : null;
const run = (cmd: string, args: string[]): boolean =>
  spawnSync(cmd, args, { cwd: ROOT, stdio: "inherit" }).status === 0;
const chapterCount = (): number =>
  readdirSync(join(ROOT, "episodes-basics")).filter((f) => /^ep\d{3}\.json$/.test(f)).length;
const everyChapter = (): number[] => Array.from({ length: chapterCount() }, (_, k) => k + 1);

/** Moves an old file out of the way. Nothing is deleted. */
const keepOld = (path: string): void => {
  if (!existsSync(path)) return;
  const old = path.replace(/(\.\w+)$/, `.old-${Date.now()}$1`);
  renameSync(path, old);
  console.log(`Kept the old file as ${old}`);
};
const seconds = (path: string): number => {
  const args = ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path];
  const r = spawnSync(tool("ffprobe"), args, { encoding: "utf-8" });
  return Number(r.stdout?.trim() || Number.NaN);
};

// ---------------------------------------------------------------- check

const check = (): void => {
  console.log("== Script, code samples and timing ==");
  if (isAbsolute(PYTHON) && !existsSync(PYTHON))
    fail(`the Python setup is missing: ${PYTHON} (see docs/LESSONS-LEARNED.md).`);
  if (!run(PYTHON, ["scripts/basics_build.py"]))
    fail("the script has problems. Send the PROBLEM lines to Claude.");
  const art = readFileSync(join(ROOT, "pop", "art.mjs"), "utf-8");
  const problems: string[] = [];
  let scenes = 0;
  for (const n of everyChapter()) {
    const { scenes: list } = loadChapter(n, { fake: true });
    for (const s of schedule(list) as (Scene & { art?: string; stations?: { art: string }[] })[]) {
      scenes += 1;
      for (const name of [s.art, ...(s.stations ?? []).map((x) => x.art)]) {
        if (name && !new RegExp(`^  (.*, )?${name}: \\(p`, "m").test(art))
          problems.push(`chapter ${n} scene ${s.id}: pop/art.mjs has no picture "${name}"`);
      }
    }
  }
  for (const p of problems) console.log(`PROBLEM ${p}`);
  console.log(`${chapterCount()} chapters, ${scenes} scenes, ${problems.length} problems`);
  if (problems.length) fail("fix the PROBLEM lines first.");
};

const ready = (): void => {
  const model = JSON.parse(readFileSync(join(ROOT, "config", "voice.json"), "utf-8")).model;
  const missing = [
    !existsSync(PYTHON) && PYTHON !== "python3" && ".venv (see docs/LESSONS-LEARNED.md)",
    !existsSync(join(ROOT, model)) && !process.env.KK_TEST_CPU && `the voice file ${model}`,
  ].filter(Boolean);
  if (missing.length) fail(`missing: ${missing.join("; ")}`);
  tool("ffmpeg");
  tool("ffprobe");
  findBrowser();
};

// ---------------------------------------------------------------- voice (processor)

const voiceHash = (n: number): string => {
  const cfg = JSON.parse(readFileSync(join(ROOT, "config", "voice.json"), "utf-8"));
  const c = JSON.parse(readFileSync(scriptPath(n), "utf-8")) as { scenes: { narration: string }[] };
  return sha(
    JSON.stringify([cfg.voice, cfg.pacing, cfg.pacingOverrides.basics]),
    JSON.stringify(c.scenes.map((s) => s.narration)),
  );
};
const narrate = (chapters: number[]): void => {
  for (const n of chapters) {
    const dir = voiceDir(n);
    const mark = join(dir, ".narration-hash");
    const silent = existsSync(join(dir, ".fake")) && !process.env.KK_TEST_CPU;
    if (existsSync(join(dir, "manifest.json")) && !silent && read(mark) === voiceHash(n)) continue;
    console.log(`\n== Voice of chapter ${n} ==`);
    const args = ["scripts/render_episode_audio.py", String(n), "--lang", "basics"];
    if (process.env.KK_TEST_CPU) args.push("--fake-voice");
    if (!run(PYTHON, args)) fail(`the voice of chapter ${n} failed.`);
    writeFileSync(mark, voiceHash(n), "utf-8");
  }
};

// ---------------------------------------------------------------- parts

type Part = {
  name: string;
  chapter: Chapter;
  video: string;
  sound: string;
  frames: number;
  hash: string;
};

const LOOK = ["print", "art", "scenes", "timing", "film", "page"].map((f) =>
  join("pop", `${f}.mjs`),
);
const part = (name: string, chapter: Chapter, encoder: Encoder): Part => {
  const last = (schedule(chapter.scenes) as Scene[]).at(-1)!;
  const files = [...LOOK, join("scripts", "pop_mix.py")].map((f) => readFileSync(join(ROOT, f)));
  return {
    name,
    chapter,
    video: join(PARTS, `${name}.mp4`),
    sound: join(PARTS, `${name}.wav`),
    frames: last.start + last.count,
    hash: sha(JSON.stringify(chapter), encoder.args.join(" "), ...files),
  };
};
const hashFile = (p: Part): string => join(PARTS, `${p.name}.hash`);
const isDone = (p: Part): boolean =>
  existsSync(p.video) && existsSync(p.sound) && read(hashFile(p)) === p.hash;

const mix = (p: Part): void => {
  const scenes = schedule(p.chapter.scenes) as Scene[];
  const plan = {
    samples: p.frames * SAMPLES_PER_FRAME,
    scenes: scenes.map((s) => ({
      chapter: s.chapter?.ep ?? p.chapter.ep,
      id: s.id,
      at: s.start * SAMPLES_PER_FRAME,
      quiet: s.kind === "bug" ? s.count * SAMPLES_PER_FRAME : 0,
    })),
    events: scenes.flatMap((s) =>
      s.plan.events.map((e) => ({
        ...e,
        at: s.start * SAMPLES_PER_FRAME + Math.round(e.t * 48000),
      })),
    ),
  };
  writeFileSync(join(PARTS, `${p.name}.json`), JSON.stringify(plan), "utf-8");
  if (!run(PYTHON, ["scripts/pop_mix.py", p.name])) fail(`the sound of ${p.name} failed.`);
};

/** Renders the parts that are not done yet. */
const renderParts = async (
  parts: Part[],
  setup: ReturnType<typeof requireGpu>,
): Promise<Load | null> => {
  mkdirSync(PARTS, { recursive: true });
  const todo = parts.filter((p) => !isDone(p));
  for (const p of parts) if (!todo.includes(p)) console.log(`${p.name}: already done, skipped`);
  if (!todo.length) return null;
  for (const p of todo) {
    console.log(`Sound of ${p.name}`);
    mix(p);
    keepOld(p.video);
  }
  const jobs: Job[] = todo.map((p) => ({
    name: p.name,
    chapter: p.chapter,
    from: 0,
    to: p.frames,
    out: p.video,
  }));
  const { load } = await renderJobs(jobs, {
    ...setup,
    show,
    onDone: ({ name }) => {
      const p = todo.find((x) => x.name === name)!;
      if (Math.abs(seconds(p.video) - p.frames / FPS) > 0.2)
        throw new Error(`${name} has the wrong length`);
      writeFileSync(hashFile(p), p.hash, "utf-8");
    },
  });
  return load;
};

/** Joins parts into one file. The picture is copied. The sound is made once for the whole video, so it has no gaps. */
const joinParts = (parts: Part[], out: string): number => {
  const listOf = (kind: "video" | "sound"): string => {
    const file = join(PARTS, `${kind}.txt`);
    const lines = parts.map(
      (p) => `file '${p[kind].replaceAll("\\", "/").replaceAll("'", String.raw`'\''`)}'`,
    );
    writeFileSync(file, `${lines.join("\n")}\n`, "utf-8");
    return file;
  };
  const sound = ["-f", "concat", "-safe", "0", "-i", listOf("sound")];
  const target = "loudnorm=I=-16:TP=-1.5:LRA=11";
  console.log("Measuring the loudness of the whole video");
  const m = spawnSync(
    tool("ffmpeg"),
    ["-hide_banner", "-nostats", ...sound, "-af", `${target}:print_format=json`, "-f", "null", "-"],
    { encoding: "utf-8" },
  );
  const found = /\{[^{}]*"input_i"[^{}]*\}/.exec(m.stderr ?? "")?.[0];
  if (!found) fail("the loudness could not be measured.");
  const v = JSON.parse(found!) as Record<string, string>;
  const silent = !Number.isFinite(Number(v.input_i));
  const second = `${target}:measured_I=${v.input_i}:measured_TP=${v.input_tp}:measured_LRA=${v.input_lra}:measured_thresh=${v.input_thresh}:offset=${v.target_offset}:linear=true`;
  const temp = out.replace(/\.mp4$/, ".joining.mp4");
  console.log("Joining everything into one video file");
  const ok = run(tool("ffmpeg"), [
    ..."-hide_banner -loglevel warning -stats -y -f concat -safe 0 -i".split(" "),
    listOf("video"),
    ...sound,
    ..."-map 0:v -map 1:a -c:v copy".split(" "),
    ...(silent ? [] : ["-af", second]),
    ..."-ar 48000 -ac 2 -c:a aac -b:a 192k -movflags +faststart".split(" "),
    temp,
  ]);
  if (!ok) fail("ffmpeg could not join the parts.");
  const want = parts.reduce((a, p) => a + p.frames, 0) / FPS;
  const real = seconds(temp);
  if (Number.isNaN(real) || Math.abs(real - want) >= 1)
    fail(`the joined video is ${real.toFixed(1)} s, but the parts add up to ${want.toFixed(1)} s`);
  keepOld(out);
  renameSync(temp, out);
  return real;
};

const loadText = (load: Load | null): string =>
  load
    ? `card load on average: drawing ${load.draw.toFixed(0)}%, encoding ${load.encode.toFixed(0)}%`
    : "card load: see Task Manager, Performance, GPU";

// ---------------------------------------------------------------- commands

const sample = async (): Promise<void> => {
  ready();
  const setup = requireGpu();
  check();
  narrate(SAMPLE.map(([n]) => n));
  const scenes = SAMPLE.flatMap(([n, ids]) => {
    const { scenes: list, ...chapter } = loadChapter(n) as Chapter;
    return ids.map((id) => ({ ...(list as Scene[])[id - 1], chapter }));
  });
  const p = part("sample", { ep: 1, title: "Sample", youtube: "", scenes }, setup.encoder);
  const t0 = Date.now();
  const skipped = isDone(p);
  const load = await renderParts([p], setup);
  const speed = p.frames / ((Date.now() - t0) / 1000);
  const real = joinParts([p], join(OUT, "sample.mp4"));
  console.log(`\nDONE: ${join(OUT, "sample.mp4")} (${formatStamp(real)})`);
  if (!skipped) {
    const whole = everyChapter().reduce(
      (a, n) => a + JSON.parse(readFileSync(scriptPath(n), "utf-8")).lengthSec,
      0,
    );
    console.log(`${setup.gpu.name}: ${speed.toFixed(0)} frames a second, ${loadText(load)}`);
    console.log(
      `At this speed the picture of the 2-hour video takes about ${((whole * FPS) / speed / 60).toFixed(0)} minutes, plus the voice.`,
    );
  }
};

const gpuTest = async (): Promise<void> => {
  const setup = requireGpu();
  check();
  mkdirSync(OUT, { recursive: true });
  const chapter = loadChapter(1, { fake: true });
  const out = join(OUT, "gpu-test.mp4");
  const { results, load } = await renderJobs(
    [{ name: "gpu-test", chapter, from: 0, to: FPS * 40, out }],
    { ...setup, show },
  );
  console.log(
    `\nDONE: the picture is drawn and encoded on ${setup.gpu.name}, ${(results[0].frames / results[0].seconds).toFixed(0)} frames a second, ${loadText(load)}`,
  );
};

const srtTime = (t: number): string =>
  new Date(Math.round(t * 1000)).toISOString().slice(11, 23).replace(".", ",");

const finish = async (setup: ReturnType<typeof requireGpu>): Promise<void> => {
  const parts = everyChapter().map((n) =>
    part(`ch${pad(n)}`, loadChapter(n) as Chapter, setup.encoder),
  );
  const missing = parts.filter((p) => !isDone(p)).map((p) => p.name);
  if (missing.length) fail(`not ready yet: ${missing.join(", ")}. Run: npm run basics:all`);
  // joined already from exactly these parts: keep that file
  const mark = join(PARTS, "film.hash"),
    whole = sha(...parts.map((p) => p.hash));
  const real = existsSync(FINAL) && read(mark) === whole ? seconds(FINAL) : joinParts(parts, FINAL);
  writeFileSync(mark, whole, "utf-8");

  const up = JSON.parse(
    readFileSync(join(ROOT, "docs", "basics-course", "youtube.json"), "utf-8"),
  ) as Upload;
  let at = 0;
  const lines: string[] = [];
  const chapters = parts.map((p) => {
    for (const s of schedule(p.chapter.scenes) as (Scene & { words: unknown[] })[])
      for (const c of captions(s.words as never[]) as {
        words: { text: string }[];
        s: number;
        until: number;
        e: number;
      }[]) {
        const t = at + s.start / FPS;
        lines.push(
          `${lines.length + 1}\n${srtTime(t + c.s)} --> ${srtTime(t + Math.min(c.until, c.e + 0.9))}\n${c.words.map((w) => w.text).join(" ")}\n`,
        );
      }
    const c = { seconds: at, label: p.chapter.youtube };
    at += p.frames / FPS;
    return c;
  });
  writeFileSync(join(OUT, "programming-basics.srt"), lines.join("\n"), "utf-8");
  const stamps = chapters.map((c) => `${formatStamp(c.seconds)} ${c.label}`);
  const description = up.description.join("\n").replace("{{CHAPTERS}}", stamps.join("\n"));
  const problems = [
    ...chapterProblems(chapters, at),
    ...(up.title.length > 100 ? ["title is over 100 characters"] : []),
    ...(description.length > 5000 ? ["description is over 5000 characters"] : []),
    ...(/[<>]/.test(up.title + description) ? ["YouTube does not allow < or >"] : []),
    ...(up.tags.join(",").length > 450 ? ["too many tags"] : []),
  ];
  const text = [
    `# Upload text (length ${formatStamp(real)})`,
    ...["## Title", up.title, "## Other titles to test", ...up.otherTitles.map((t) => `- ${t}`)],
    ...["## Description", "```text", description, "```", "## Tags", up.tags.join(", ")],
    ...["## Problems", problems.length ? problems.map((p) => `- ${p}`).join("\n") : "None", ""],
  ];
  writeFileSync(join(OUT, "upload.md"), text.join("\n\n"), "utf-8");

  const thumb = { kind: "thumb", dur: 1, words: [], cues: [], ...up.thumbnail };
  const out = join(OUT, "thumbnail.jpg");
  await renderJobs(
    [{ name: "thumbnail", chapter: { ep: 1, scenes: [thumb] }, from: 0, to: 1, out, still: true }],
    { ...setup, show },
  );

  console.log(`\n${stamps.join("\n")}`);
  console.log(
    `\nDONE: ${FINAL} (${formatStamp(real)}, ${(statSync(FINAL).size / 1e9).toFixed(1)} GB)`,
  );
  if (problems.length) fail(problems.join("; "));
};

const render = async (pick: () => number[], whole: boolean): Promise<void> => {
  ready();
  const setup = requireGpu();
  check(); // writes the chapters, so count them after it
  const chapters = pick();
  narrate(chapters);
  const parts = chapters.map((n) => part(`ch${pad(n)}`, loadChapter(n) as Chapter, setup.encoder));
  const load = await renderParts(parts, setup);
  console.log(`\nPicture: ${setup.gpu.name}, ${loadText(load)}`);
  if (whole) await finish(setup);
  else console.log(`DONE: ${parts.map((p) => p.name).join(", ")} in ${PARTS}`);
};

const main = async (): Promise<void> => {
  if (command === "check") return check();
  if (command === "gpu") return gpuTest();
  if (command === "sample") return sample();
  if (command === "all") return render(everyChapter, true);
  if (command === "join") return finish(requireGpu());
  if (command === "render") {
    const [from, to = from] = rest.map(Number);
    const max = chapterCount();
    if (!Number.isInteger(from) || !Number.isInteger(to) || from < 1 || to > max || from > to)
      fail(`use: npm run basics:render -- <first> [last]   (chapters 1 to ${max})`);
    return render(() => everyChapter().filter((n) => n >= from && n <= to), false);
  }
  fail("use: node scripts/basics.mts check | gpu | sample | all | render <first> [last] | join");
};
main().catch((e: Error) => fail(e.message));
