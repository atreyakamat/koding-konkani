/**
 * Publish kit for the C++ course: for each episode, a YouTube thumbnail and one upload file with
 * the final chapter times. Nothing is uploaded here; the owner (or a later upload script) does that.
 *
 *   npm run cpp:publish                     all 90 episodes
 *   npm run cpp:publish -- 5 12             episodes 5 to 12
 *   npm run cpp:publish -- 7                episode 7 only
 *   npm run cpp:publish -- --no-thumbs      upload files only (no Remotion still renders)
 *   npm run cpp:publish -- --force-thumbs   render thumbnails again even if they exist
 *
 * For each episode it writes, under out/cpp-epNNN/:
 *   cpp-epNNN-thumb.png   1280x720 thumbnail (Remotion still "Thumbnail", one at a time)
 *   upload.json           everything an upload needs for the long video and its 5 Shorts
 * and, for the whole run:
 *   out/cpp-upload-index.json   every episode's upload.json, in publish order
 *   out/cpp-upload-report.md    one row per episode: ready, or what is missing
 *
 * Chapter times: the Bible's times are plans. When the episode has real narration
 * (audio/voice/cpp-epNNN/manifest.json, not dry-run audio), each chapter moves to the frame
 * where its scene starts in the render (src/lib/chapters.ts, same overlap as LongVideo).
 * Without real narration the planned times are kept and the episode is marked not ready.
 *
 * The upload.json format is described in docs/cpp-bible/PUBLISH.md. Exit code 1 if any episode
 * has a metadata problem (a YouTube rule it would break). Missing renders are not an error.
 */
import { execFileSync } from "node:child_process";
import {
  closeSync,
  existsSync,
  fstatSync,
  mkdirSync,
  openSync,
  readFileSync,
  readSync,
  statSync,
  writeFileSync,
} from "node:fs";
import { join } from "node:path";
import {
  chapterProblems,
  finalChapters,
  formatStamp,
  mergeShortChapters,
  parseStamp,
  sceneStartFrames,
  totalFrames,
  type FinalChapter,
} from "../src/lib/chapters.ts";
import { thumbnailSnippet } from "../src/lib/thumbnail.ts";

const ROOT = new URL("..", import.meta.url).pathname.replace(/^\/([a-zA-Z]:)/, "$1");
const FPS = 30;
const COURSE = "cpp";
const COURSE_LABEL = "C++";
const EPISODE_COUNT = 90;
const EPISODES_DIR = join(ROOT, "episodes-cpp");
const METADATA_DIR = join(ROOT, "docs", "cpp-bible", "metadata");
const OUT = join(ROOT, "out");
const SIGN_OFF = "Keep coding, says Xecxec!";
const COURSE_HASHTAGS = ["#cpp", "#kodingkonkani"];

// YouTube limits (YouTube Data API v3, videos.insert).
const TITLE_MAX = 100;
const DESCRIPTION_MAX = 5000;
const TAGS_MAX_CHARS = 500;
const THUMB_MAX_BYTES = 2 * 1024 * 1024;

const args = process.argv.slice(2);
const flag = (name: string): boolean => {
  const i = args.indexOf(name);
  if (i >= 0) args.splice(i, 1);
  return i >= 0;
};
const noThumbs = flag("--no-thumbs");
const forceThumbs = flag("--force-thumbs");
const langAt = args.indexOf("--lang");
if (langAt >= 0) {
  if (args[langAt + 1] !== COURSE) {
    console.error(`publish_kit only knows the C++ course for now (--lang cpp).`);
    process.exit(1);
  }
  args.splice(langAt, 2);
}
const numbers = args.map(Number);
if (numbers.length > 2 || numbers.some((n) => !Number.isInteger(n) || n < 1 || n > EPISODE_COUNT)) {
  console.error(
    `usage: npm run cpp:publish -- [from [to]] [--no-thumbs] [--force-thumbs]   (episodes 1 to ${EPISODE_COUNT})`,
  );
  process.exit(1);
}
const from = numbers[0] ?? 1;
const to = numbers[1] ?? (numbers.length === 1 ? from : EPISODE_COUNT);

type Scene = {
  id: number;
  template: string;
  startSec: number;
  lengthSec: number;
  narration: string;
  code?: { source: string };
};
type Short = { id: string; title: string; caption: string; hashtags: string[]; lengthSec: number };
type Episode = {
  ep: number;
  title: string;
  module: number;
  lengthSec: number;
  colours: { bg: string; accent: string };
  youtube: {
    title: string;
    description: string;
    chapters: { t: string; label: string }[];
    tags: string[];
    thumbnail: { text: string };
  };
  scenes: Scene[];
  shorts: Short[];
};
type Manifest = { timings: { scene?: number; short?: string; durationSec: number }[] };

const pad3 = (n: number): string => String(n).padStart(3, "0");
const pad2 = (n: number): string => String(n).padStart(2, "0");
const rel = (p: string): string =>
  p
    .slice(ROOT.length)
    .replace(/^[\\/]+/, "")
    .replaceAll("\\", "/");
const readJson = <T,>(p: string): T => JSON.parse(readFileSync(p, "utf-8")) as T;

/** YouTube refuses "<" and ">" in titles, descriptions and tags. Single guillemets look the same in a title. */
const youtubeSafe = (text: string, where: string, notes: string[]): string => {
  if (!/[<>]/.test(text)) return text;
  notes.push(`${where}: replaced < and > with ‹ and › (YouTube refuses angle brackets)`);
  return text.replaceAll("<", "‹").replaceAll(">", "›");
};

/** Characters YouTube counts for a tag list: tags joined by commas, a tag with a space counts its quotes. */
const tagChars = (tags: readonly string[]): number =>
  tags.reduce((sum, t) => sum + t.length + (t.includes(" ") ? 2 : 0), 0) +
  Math.max(0, tags.length - 1);

/**
 * Length of an MP4 in seconds, read from its movie header box (moov > mvhd). Read in Node, so no
 * external program is looked up on PATH. Null if the file has no readable header.
 */
const durationOf = (path: string): number | null => {
  const fd = openSync(path, "r");
  try {
    const size = fstatSync(fd).size;
    const head = Buffer.alloc(16);
    const readAt = (pos: number, len: number): Buffer => {
      const buf = len <= head.length ? head : Buffer.alloc(len);
      readSync(fd, buf, 0, len, pos);
      return buf;
    };
    // Walk the boxes from `start` to `end`; return the first one of `type` as [bodyStart, bodyEnd].
    const find = (type: string, start: number, end: number): [number, number] | null => {
      let pos = start;
      while (pos + 8 <= end) {
        const h = readAt(pos, 16);
        let boxSize = h.readUInt32BE(0);
        let headerLen = 8;
        if (boxSize === 1) {
          boxSize = Number(h.readBigUInt64BE(8));
          headerLen = 16;
        } else if (boxSize === 0) boxSize = end - pos;
        if (boxSize < headerLen) return null;
        if (h.toString("latin1", 4, 8) === type) return [pos + headerLen, pos + boxSize];
        pos += boxSize;
      }
      return null;
    };
    const moov = find("moov", 0, size);
    const mvhd = moov ? find("mvhd", moov[0], moov[1]) : null;
    if (!mvhd) return null;
    const body = readAt(mvhd[0], 32);
    const version = body.readUInt8(0);
    const timescale = version === 1 ? body.readUInt32BE(20) : body.readUInt32BE(12);
    const duration = version === 1 ? Number(body.readBigUInt64BE(24)) : body.readUInt32BE(16);
    return timescale > 0 ? duration / timescale : null;
  } catch {
    return null;
  } finally {
    closeSync(fd);
  }
};

/** Remotion's CLI, run with this Node and no shell, so no file name is ever read by a shell. */
const REMOTION_CLI = join(ROOT, "node_modules", "@remotion", "cli", "remotion-cli.js");

const renderThumbnail = (props: object, propsFile: string, outFile: string): boolean => {
  writeFileSync(propsFile, JSON.stringify(props), "utf-8");
  try {
    execFileSync(
      process.execPath,
      [REMOTION_CLI, "still", "src/index.ts", "Thumbnail", outFile, `--props=${propsFile}`],
      { cwd: ROOT, stdio: "inherit" },
    );
    return existsSync(outFile);
  } catch {
    return false;
  }
};

/** Module names from the C++ metadata export (docs/cpp-bible/metadata/epNNN.json). */
const moduleNameOf = (ep: number): string => {
  const p = join(METADATA_DIR, `ep${pad3(ep)}.json`);
  return existsSync(p) ? (readJson<{ moduleName?: string }>(p).moduleName ?? "") : "";
};

// A Short title that appears in more than one episode ("Pun and challenge") is not a usable title on
// its own: YouTube would list 90 Shorts with the same name. Those get the episode title added.
const allEpisodes = Array.from({ length: EPISODE_COUNT }, (_, i) =>
  readJson<Episode>(join(EPISODES_DIR, `ep${pad3(i + 1)}.json`)),
);
const shortTitleCount = new Map<string, number>();
for (const e of allEpisodes)
  for (const s of e.shorts) shortTitleCount.set(s.title, (shortTitleCount.get(s.title) ?? 0) + 1);

type Row = { ep: number; status: string; note: string };
const rows: Row[] = [];
let problemCount = 0;

for (let n = from; n <= to; n++) {
  const e = allEpisodes[n - 1];
  const id = `${COURSE}-ep${pad3(n)}`;
  const outDir = join(OUT, id);
  mkdirSync(outDir, { recursive: true });
  const notes: string[] = [];
  const problems: string[] = [];
  const missing: string[] = [];
  const yt = e.youtube;

  // --- Chapters: final when real narration exists, planned otherwise.
  const voiceDir = join(ROOT, "audio", "voice", id);
  const manifestPath = join(voiceDir, "manifest.json");
  const realNarration = existsSync(manifestPath) && !existsSync(join(voiceDir, ".fake"));
  let chapters: FinalChapter[];
  let videoSeconds: number;
  if (realNarration) {
    const manifest = readJson<Manifest>(manifestPath);
    const durations = e.scenes.map((s) =>
      Math.round(
        (manifest.timings.find((t) => t.scene === s.id)?.durationSec ?? s.lengthSec) * FPS,
      ),
    );
    const starts = sceneStartFrames(durations);
    const startSecById = new Map(e.scenes.map((s, i) => [s.id, starts[i] / FPS]));
    const moved = finalChapters(yt.chapters, e.scenes, startSecById);
    moved.forEach((c, i) => {
      if (!c) problems.push(`chapter "${yt.chapters[i].label}" matches no scene start`);
    });
    chapters = moved.filter((c): c is FinalChapter => c !== null);
    videoSeconds = totalFrames(durations) / FPS;
  } else {
    missing.push("real narration (chapter times are still the planned ones)");
    chapters = yt.chapters.map((c) => {
      const seconds = parseStamp(c.t);
      const scene = e.scenes.find((s) => s.startSec === seconds);
      return { t: formatStamp(seconds), seconds, label: c.label, sceneId: scene?.id ?? 0 };
    });
    videoSeconds = e.lengthSec;
  }
  const allChapters = chapters;
  chapters = mergeShortChapters(allChapters, videoSeconds);
  if (chapters.length < allChapters.length) {
    const kept = new Set(chapters.map((c) => c.label));
    const joined = allChapters.filter((c) => !kept.has(c.label)).map((c) => `"${c.label}"`);
    notes.push(`chapters under 10 s joined to a neighbour: ${joined.join(", ")}`);
  }
  problems.push(...chapterProblems(chapters, videoSeconds));

  // --- Rendered files.
  const long4k = join(outDir, `${id}-4k.mp4`);
  const long1080 = join(outDir, `${id}-1080.mp4`);
  let longFile: string | null = null;
  if (existsSync(long4k)) longFile = long4k;
  else if (existsSync(long1080)) longFile = long1080;
  if (!longFile) missing.push("long video");
  else if (realNarration) {
    const real = durationOf(longFile);
    if (real !== null && Math.abs(real - videoSeconds) > 1.5) {
      problems.push(
        `long video is ${real.toFixed(1)} s but the narration adds up to ${videoSeconds.toFixed(1)} s: render it again from this narration`,
      );
    }
  }

  // --- Thumbnail.
  const thumbFile = join(outDir, `${id}-thumb.png`);
  if (!noThumbs && (forceThumbs || !existsSync(thumbFile))) {
    const props = {
      ep: n,
      courseLabel: COURSE_LABEL,
      text: yt.thumbnail.text,
      bg: e.colours.bg,
      accent: e.colours.accent,
      snippet: thumbnailSnippet(e.scenes),
    };
    console.log(`\n== ${id}: thumbnail ==`);
    if (!renderThumbnail(props, join(outDir, ".props-thumbnail.json"), thumbFile)) {
      notes.push("thumbnail render failed (see the Remotion error above)");
    }
  }
  if (!existsSync(thumbFile)) missing.push("thumbnail");
  else if (statSync(thumbFile).size > THUMB_MAX_BYTES) {
    problems.push("thumbnail is over 2 MB (YouTube's limit)");
  }

  // --- Long video metadata.
  const intro = yt.description.split(" 0:00 ")[0].trim();
  const title = youtubeSafe(yt.title, "title", notes);
  const description = youtubeSafe(
    [
      intro,
      "",
      ...chapters.map((c) => `${c.t} ${c.label}`),
      "",
      SIGN_OFF,
      "",
      COURSE_HASHTAGS.join(" "),
    ].join("\n"),
    "description",
    notes,
  );
  const tags = yt.tags.map((t) => youtubeSafe(t, `tag "${t}"`, notes));
  if (title.length > TITLE_MAX)
    problems.push(`title is ${title.length} characters (max ${TITLE_MAX})`);
  if (description.length > DESCRIPTION_MAX)
    problems.push(`description is over ${DESCRIPTION_MAX} characters`);
  if (tagChars(tags) > TAGS_MAX_CHARS)
    problems.push(`tags use ${tagChars(tags)} characters (max ${TAGS_MAX_CHARS})`);

  // --- Shorts.
  const shorts = e.shorts.map((s) => {
    const file = join(outDir, `${id}-${s.id}.mp4`);
    if (!existsSync(file)) missing.push(`Short ${s.id}`);
    const base = (shortTitleCount.get(s.title) ?? 0) > 1 ? `${s.title}: ${e.title}` : s.title;
    const shortTitle = youtubeSafe(
      `${base} | ${COURSE_LABEL} EP ${pad2(n)}`,
      `${s.id} title`,
      notes,
    );
    if (shortTitle.length > TITLE_MAX)
      problems.push(`${s.id} title is ${shortTitle.length} characters`);
    const hashtags = [...new Set([...s.hashtags.map((h) => `#${h.replace(/^#/, "")}`), "#shorts"])];
    const caption = s.caption.replace(/([!?.])\.$/, "$1");
    return {
      id: s.id,
      file: rel(file),
      exists: existsSync(file),
      title: shortTitle,
      description: youtubeSafe(
        [
          caption,
          "",
          `Full video: EP ${pad2(n)}, ${title}`,
          "",
          SIGN_OFF,
          "",
          hashtags.join(" "),
        ].join("\n"),
        `${s.id} description`,
        notes,
      ),
      tags: hashtags.map((h) => h.slice(1)),
      lengthSec: s.lengthSec,
      linksToLongVideo: true,
    };
  });

  let status = "ready";
  if (problems.length) status = "problem";
  else if (missing.length) status = "incomplete";
  problemCount += problems.length;

  const moduleName = moduleNameOf(n);
  const playlist = [`${COURSE_LABEL} course, Module ${e.module}`, moduleName]
    .filter(Boolean)
    .join(": ");
  const upload = {
    schemaVersion: 1,
    course: COURSE,
    courseLabel: COURSE_LABEL,
    ep: n,
    episodeId: id,
    publishOrder: n,
    module: e.module,
    moduleName,
    playlist,
    status,
    problems,
    missing,
    notes,
    chaptersFinal: realNarration,
    defaults: {
      categoryId: "27",
      defaultLanguage: "en",
      defaultAudioLanguage: "en",
      madeForKids: false,
      privacyStatus: "private",
    },
    long: {
      file: longFile ? rel(longFile) : null,
      thumbnail: existsSync(thumbFile) ? rel(thumbFile) : null,
      title,
      description,
      tags,
      chapters: chapters.map(({ t, seconds, label }) => ({ t, seconds, label })),
      durationSec: Math.round(videoSeconds * 10) / 10,
    },
    shorts,
  };
  writeFileSync(join(outDir, "upload.json"), JSON.stringify(upload, null, 2) + "\n", "utf-8");

  const note = [...problems, ...missing.map((m) => `missing: ${m}`), ...notes].join("; ");
  rows.push({ ep: n, status, note });
  console.log(note ? `${id}: ${status} (${note})` : `${id}: ${status}`);
}

// The index and the report cover every episode that has an upload file, not only this run, so a
// one-episode run (render_all calls it after each render) keeps the whole course in one place.
type Upload = {
  ep: number;
  status: string;
  problems: string[];
  missing: string[];
  notes: string[];
};
const all: Upload[] = [];
for (let n = 1; n <= EPISODE_COUNT; n++) {
  const p = join(OUT, `${COURSE}-ep${pad3(n)}`, "upload.json");
  if (existsSync(p)) all.push(readJson<Upload>(p));
}
writeFileSync(
  join(OUT, `${COURSE}-upload-index.json`),
  JSON.stringify(all, null, 2) + "\n",
  "utf-8",
);
const count = (status: string): number => all.filter((u) => u.status === status).length;
writeFileSync(
  join(OUT, `${COURSE}-upload-report.md`),
  [
    `# ${COURSE_LABEL} upload report`,
    ``,
    `${all.length} episodes have an upload file: ${count("ready")} ready, ${count("incomplete")} incomplete, ${count("problem")} with a problem.`,
    ``,
    `| Episode | Status | Note |`,
    `| --- | --- | --- |`,
    ...all.map((u) => {
      const note = [...u.problems, ...u.missing.map((m) => `missing: ${m}`), ...u.notes].join("; ");
      return `| ${u.ep} | ${u.status} | ${note.replaceAll("|", "/")} |`;
    }),
    ``,
  ].join("\n"),
  "utf-8",
);
const ready = rows.filter((r) => r.status === "ready").length;
console.log(
  `\n${rows.length} episodes checked, ${ready} ready. Report: out/${COURSE}-upload-report.md. Upload files: out/${COURSE}-epNNN/upload.json`,
);
process.exit(problemCount > 0 ? 1 : 0);
