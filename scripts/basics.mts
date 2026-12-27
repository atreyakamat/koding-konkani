/**
 * The 2-hour "Programming basics" video: check, render chapter by chapter, join.
 *
 *   npm run basics:check              build the chapters from docs/basics-course/ and check them (no render)
 *   npm run basics:render -- 1        narration + video for chapter 1
 *   npm run basics:render -- 2 17     chapters 2 to 17, one at a time
 *   npm run basics:join               join all chapters, make the thumbnail and out/basics/upload.md
 *
 * Safe to stop and start again. A chapter is made again only when its text or the voice speed changed. An old video is
 * renamed to *.old-<time>.mp4, never deleted. Everything goes to out/. Nothing is uploaded.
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
import { delimiter, isAbsolute, join, resolve } from "node:path";
import { chapterProblems, formatStamp } from "../src/lib/chapters.ts";

const ROOT = new URL("..", import.meta.url).pathname.replace(/^\/([a-zA-Z]:)/, "$1");
const PYTHON = process.env.KK_PYTHON ?? join(ROOT, ".venv", "Scripts", "python.exe");
const EPISODES = join(ROOT, "episodes-basics");
const FINAL_DIR = join(ROOT, "out", "basics");
const FINAL_VIDEO = join(FINAL_DIR, "programming-basics-1080.mp4");

type ChapterFile = {
  ep: number;
  title: string;
  youtube: { title: string };
  scenes: { narration: string }[];
};

const fail = (message: string): never => {
  console.error(`\nSTOPPED: ${message}`);
  process.exit(1);
};
const run = (cmd: string, args: string[]): boolean =>
  spawnSync(cmd, args, { cwd: ROOT, stdio: "inherit" }).status === 0;
const sha = (text: string): string => createHash("sha256").update(text).digest("hex");
const readText = (path: string): string | null =>
  existsSync(path) ? readFileSync(path, "utf-8").trim() : null;

const chapterCount = (): number =>
  existsSync(EPISODES) ? readdirSync(EPISODES).filter((f) => /^ep\d{3}\.json$/.test(f)).length : 0;
const jsonText = (n: number): string =>
  readFileSync(join(EPISODES, `ep${String(n).padStart(3, "0")}.json`), "utf-8").replaceAll(
    "\r\n",
    "\n",
  );
const idOf = (n: number): string => `basics-ep${String(n).padStart(3, "0")}`;
const videoOf = (n: number): string => join(ROOT, "out", idOf(n), `${idOf(n)}-1080.mp4`);
const videoHashFile = (n: number): string => join(ROOT, "out", idOf(n), ".source-hash");

/** Voice settings that change the audio. */
const pacing = (): string => {
  const cfg = JSON.parse(readFileSync(join(ROOT, "config", "voice.json"), "utf-8"));
  return JSON.stringify([cfg.voice, cfg.pacing, cfg.pacingOverrides.basics]);
};
const narrationHash = (n: number): string =>
  sha(
    pacing() +
      JSON.stringify((JSON.parse(jsonText(n)) as ChapterFile).scenes.map((s) => s.narration)),
  );
const videoHash = (n: number): string => sha(narrationHash(n) + jsonText(n));

/** Moves an old file out of the way. Nothing is deleted. */
const keepOld = (path: string): void => {
  if (!existsSync(path)) return;
  const old = path.replace(/\.mp4$/, `.old-${Date.now()}.mp4`);
  renameSync(path, old);
  console.log(`Kept the old video as ${old}`);
};

/**
 * The full path of ffmpeg or ffprobe, or null. Starting a program by its bare name lets Windows also look in the current
 * folder, so a stray ffmpeg.exe there could run instead. Only full folder paths outside this project count.
 */
const findTool = (name: "ffmpeg" | "ffprobe"): string | null => {
  const file = process.platform === "win32" ? `${name}.exe` : name;
  const project = resolve(ROOT);
  for (const entry of (process.env.PATH ?? "").split(delimiter)) {
    const dir = entry.replaceAll('"', "").trim();
    if (!isAbsolute(dir) || resolve(dir) === project) continue;
    const path = join(dir, file);
    if (existsSync(path) && statSync(path).isFile()) return path;
  }
  return null;
};
const tool = (name: "ffmpeg" | "ffprobe"): string =>
  findTool(name) ?? fail(`${name} was not found. Install FFmpeg and add its folder to PATH.`);

const seconds = (path: string): number => {
  const r = spawnSync(
    tool("ffprobe"),
    ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
    { encoding: "utf-8" },
  );
  return Number(r.stdout?.trim() || Number.NaN);
};

const check = (): void => {
  console.log("== Script, code samples and timing ==");
  if (!run(PYTHON, ["scripts/basics_build.py"]))
    fail("the script has problems. Send the PROBLEM lines to Claude.");
  console.log("\n== Engine data ==");
  if (!run(process.execPath, ["scripts/check_basics.mts"]))
    fail("the engine data has problems. Send the PROBLEM lines to Claude.");
};

const tools = (): void => {
  const model = JSON.parse(readFileSync(join(ROOT, "config", "voice.json"), "utf-8")).model;
  const missing = [
    !existsSync(join(ROOT, "node_modules", "remotion")) && "node_modules (run: npm ci)",
    !existsSync(PYTHON) && ".venv (see docs/LESSONS-LEARNED.md)",
    !existsSync(join(ROOT, model)) && `the voice file ${model}`,
    ...(["ffmpeg", "ffprobe"] as const).map((t) => {
      const path = findTool(t);
      const works = path && spawnSync(path, ["-version"], { stdio: "ignore" }).status === 0;
      return !works && `${t} on PATH`;
    }),
  ].filter(Boolean);
  if (missing.length) fail(`missing: ${missing.join("; ")}`);
};

const render = (from: number, to: number): void => {
  tools();
  check();
  const failed: number[] = [];
  for (let n = from; n <= to; n++) {
    console.log(`\n== Chapter ${n} of ${chapterCount()} (${idOf(n)}) ==`);
    if (existsSync(videoOf(n)) && readText(videoHashFile(n)) === videoHash(n)) {
      console.log("Already done, and the script did not change. Skipped.");
      continue;
    }
    const voice = join(ROOT, "audio", "voice", idOf(n));
    const voiceHashFile = join(voice, ".narration-hash");
    if (
      !existsSync(join(voice, "manifest.json")) ||
      existsSync(join(voice, ".fake")) ||
      readText(voiceHashFile) !== narrationHash(n)
    ) {
      if (!run(PYTHON, ["scripts/render_episode_audio.py", String(n), "--lang", "basics"])) {
        console.error(`Chapter ${n}: the narration failed.`);
        failed.push(n);
        continue;
      }
      writeFileSync(voiceHashFile, narrationHash(n), "utf-8");
    }
    keepOld(videoOf(n));
    run(process.execPath, ["scripts/render_queue.mts", "--lang", "basics", "--1080", String(n)]);
    // render_queue logs a failed render and goes on, so look at the result itself.
    const qa = readText(join(ROOT, "out", idOf(n), "qa.md")) ?? "";
    if (!existsSync(videoOf(n))) {
      console.error(`Chapter ${n}: no video. See out/render-queue.log`);
      failed.push(n);
      continue;
    }
    writeFileSync(videoHashFile(n), videoHash(n), "utf-8");
    if (/\| FAIL \|/.test(qa)) {
      console.error(
        `Chapter ${n}: made, but the quality check says FAIL. See out/${idOf(n)}/qa.md`,
      );
      failed.push(n);
    }
  }
  if (failed.length) fail(`chapters with a problem: ${failed.join(", ")}`);
  console.log(`\nDONE: chapters ${from} to ${to} are ready in out/`);
};

type Upload = {
  title: string;
  otherTitles: string[];
  description: string[];
  tags: string[];
  thumbnail: {
    text: string;
    sticker: string;
    chip: string;
    bg: string;
    accent: string;
    snippet: string;
  };
};

const joinAll = (): void => {
  const count = chapterCount();
  const all = Array.from({ length: count }, (_, i) => i + 1);
  const missing = all.filter((n) => !existsSync(videoOf(n)));
  if (count === 0 || missing.length) fail(`not rendered yet: chapters ${missing.join(", ")}`);
  const changed = all.filter((n) => readText(videoHashFile(n)) !== videoHash(n));
  if (changed.length)
    fail(
      `the script changed after the render of chapters ${changed.join(", ")}. Render them again first.`,
    );

  mkdirSync(FINAL_DIR, { recursive: true });
  const list = join(FINAL_DIR, "chapters.txt");
  writeFileSync(
    list,
    all
      .map((n) => `file '${videoOf(n).replaceAll("\\", "/").replaceAll("'", "'\\''")}'`)
      .join("\n") + "\n",
    "utf-8",
  );
  const part = join(FINAL_DIR, "joining.mp4");
  console.log("Joining the chapters. The picture is copied, so this takes only a few minutes.");
  // The picture is not encoded again. The sound is, so that the small gaps between two AAC files cannot add up.
  const ok = run(tool("ffmpeg"), [
    ..."-hide_banner -loglevel warning -stats -y -f concat -safe 0 -i".split(" "),
    list,
    ..."-c:v copy -af aresample=async=1:first_pts=0 -c:a aac -b:a 256k".split(" "),
    ..."-movflags +faststart".split(" "),
    part,
  ]);
  if (!ok) fail("ffmpeg could not join the chapters.");
  const lengths = all.map((n) => seconds(videoOf(n)));
  const total = lengths.reduce((a, b) => a + b, 0);
  const real = seconds(part);
  if (!(Math.abs(real - total) < 2))
    fail(
      `the joined video is ${real.toFixed(1)} s, but the chapters add up to ${total.toFixed(1)} s`,
    );
  keepOld(FINAL_VIDEO);
  renameSync(part, FINAL_VIDEO);

  // Upload text with the real chapter times.
  const up = JSON.parse(
    readFileSync(join(ROOT, "docs", "basics-course", "youtube.json"), "utf-8"),
  ) as Upload;
  let at = 0;
  const chapters = all.map((n, i) => {
    const c = { seconds: at, label: (JSON.parse(jsonText(n)) as ChapterFile).youtube.title };
    at += lengths[i];
    return c;
  });
  const stamps = chapters.map((c) => `${formatStamp(c.seconds)} ${c.label}`);
  const description = up.description.join("\n").replace("{{CHAPTERS}}", stamps.join("\n"));
  const problems = [
    ...chapterProblems(chapters, total),
    ...(up.title.length > 100 ? ["title is over 100 characters"] : []),
    ...(description.length > 5000 ? ["description is over 5000 characters"] : []),
    ...(/[<>]/.test(up.title + description) ? ["YouTube does not allow < or >"] : []),
    ...(up.tags.join(",").length > 450 ? ["too many tags"] : []),
  ];
  writeFileSync(
    join(FINAL_DIR, "upload.md"),
    [
      `# Upload text (length ${formatStamp(total)})`,
      `## Title`,
      up.title,
      `## Other titles to test`,
      ...up.otherTitles.map((t) => `- ${t}`),
      `## Description`,
      "```text",
      description,
      "```",
      `## Tags`,
      up.tags.join(", "),
      `## Problems`,
      problems.length ? problems.map((p) => `- ${p}`).join("\n") : "None",
      "",
    ].join("\n\n"),
    "utf-8",
  );

  const t = up.thumbnail;
  const props = join(FINAL_DIR, "thumbnail-props.json");
  writeFileSync(
    props,
    JSON.stringify({
      ep: 1,
      courseLabel: t.chip,
      sticker: t.sticker,
      text: t.text,
      bg: t.bg,
      accent: t.accent,
      snippet: t.snippet,
    }),
    "utf-8",
  );
  const cli = join(ROOT, "node_modules", "@remotion", "cli", "remotion-cli.js");
  const thumb = join(FINAL_DIR, "thumbnail.png");
  if (
    !run(process.execPath, [
      cli,
      "still",
      "src/index.ts",
      "Thumbnail",
      thumb,
      `--props=${props}`,
      "--timeout=120000",
    ])
  )
    problems.push("the thumbnail failed");

  console.log(`\n${stamps.join("\n")}`);
  console.log(
    `\nDONE: ${FINAL_VIDEO} (${formatStamp(real)}, ${(statSync(FINAL_VIDEO).size / 1e9).toFixed(1)} GB)`,
  );
  if (problems.length) fail(problems.join("; "));
};

const [command, ...rest] = process.argv.slice(2);
if (command === "check") check();
else if (command === "join") joinAll();
else if (command === "render") {
  const [from, to = from] = rest.map(Number);
  const max = chapterCount();
  if (!Number.isInteger(from) || !Number.isInteger(to) || from < 1 || to > max || from > to)
    fail(`use: npm run basics:render -- <first> [last]   (chapters 1 to ${max})`);
  render(from, to);
} else fail("use: node scripts/basics.mts check | render <first> [last] | join");
