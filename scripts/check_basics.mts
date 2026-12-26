/**
 * Checks the chapters of the basics video (episodes-basics/) against the real engine code: the zod schema, the props that
 * each scene component gets, and the layout helpers (no wrapped code line, no cut text, no output line dropped).
 * scripts/basics_build.py checks the script itself; this file checks what the build wrote. No browser, no audio.
 *
 * Usage: node scripts/check_basics.mts        Exit code 1 on any problem.
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { EpisodeSchema } from "../src/lib/episode.ts";
import { IllustrationSchema } from "../src/lib/illustration.ts";
import { scenePropsFor } from "../src/compositions/sceneProps.ts";
import { chooseFontSize, layoutRows } from "../src/lib/codeLayout.ts";
import { fitLabels } from "../src/lib/cardFit.ts";
import { layoutOutput, outputPanelHeight } from "../src/lib/outputFit.ts";
import { layoutFrame } from "../src/lib/memoryLayout.ts";
import { fitPun, PUN_MAX_LINES } from "../src/lib/punFit.ts";
import { fitTitle, TITLE_MIN_PX } from "../src/lib/titleFit.ts";
import { hasMarkdown } from "../src/lib/sanitize.ts";

const ROOT = new URL("..", import.meta.url).pathname.replace(/^\/([a-zA-Z]:)/, "$1");
const DIR = join(ROOT, "episodes-basics");

/** The same numbers as src/scenes/CodeExplain.tsx. */
const CODE_WIDTH = 1002;
const CODE_HEIGHT = 720;
const OUTPUT_ROOM = 700 - 96 - 160 - 24 - 90 - 24;
const FULL_ROOM = 790 - 96;
const COLUMN_WIDTH = 1920 - 192 - 48 - CODE_WIDTH;

const problems: string[] = [];
const files = readdirSync(DIR)
  .filter((f) => /^ep\d{3}\.json$/.test(f))
  .sort();

files.forEach((file, i) => {
  const parsed = EpisodeSchema.safeParse(JSON.parse(readFileSync(join(DIR, file), "utf-8")));
  const chapter = `chapter ${i + 1}`;
  if (!parsed.success) {
    for (const issue of parsed.error.issues)
      problems.push(`${chapter}: ${issue.path.join(".")}: ${issue.message}`);
    return;
  }
  const ep = parsed.data;
  if (ep.ep !== i + 1 || ep.lang !== "basics")
    problems.push(`${chapter}: wrong number or lang in ${file}`);
  if (ep.shorts.length > 0) problems.push(`${chapter}: this video has no Shorts`);

  for (const scene of ep.scenes) {
    const where = `${chapter}, scene ${scene.id} (${scene.template})`;
    const props = scenePropsFor(ep, scene) as Record<string, never>;
    const fail = (msg: string): void => {
      problems.push(`${where}: ${msg}`);
    };
    for (const [key, value] of Object.entries(props))
      if (typeof value === "string" && !/Code$|source|output|error/.test(key) && hasMarkdown(value))
        fail(`Markdown marks in "${key}"`);

    if (scene.template === "title-card" && fitTitle(props.title).size <= TITLE_MIN_PX)
      fail("title is too long");
    if (scene.template === "concept-slide") {
      const illustration = props.illustration as unknown;
      if (illustration) {
        const r = IllustrationSchema.safeParse(illustration);
        if (!r.success) fail(`picture: ${r.error.issues[0]?.message}`);
      } else if (!scene.diagram && !(props.lines as string[]).length) fail("nothing to draw");
    }
    if (scene.template === "memory-boxes")
      for (const frame of scene.memory?.frames ?? [])
        if (!layoutFrame(frame).fits) fail(`boxes do not fit: ${frame.label}`);
    if (scene.template === "algorithm-bars" && !scene.trace?.length) fail("no bars");
    if (scene.template === "pun-card" && fitPun(props.pun).lines > PUN_MAX_LINES)
      fail("joke needs too many lines");
    if (scene.template === "code-explain") {
      const source = props.source as string;
      const output = props.output as string | undefined;
      const layout = output ? layoutOutput(output, OUTPUT_ROOM, FULL_ROOM) : undefined;
      if (layout?.dropped) fail(`${layout.dropped} output lines do not fit`);
      if (!layout?.fullColumn) {
        const font = chooseFontSize(source, CODE_WIDTH, CODE_HEIGHT);
        if (layoutRows(source, CODE_WIDTH, font).length > source.split("\n").length)
          fail("a code line wraps");
        const used = layout ? outputPanelHeight(layout) + 24 : 0;
        const room = (output ? FULL_ROOM : 888) - used - 93 - 24; // 93 + 24: one row of tracker chips
        const cut = fitLabels(props.labels, room, COLUMN_WIDTH).cut;
        if (cut.length) fail(`explanation text is cut for lines ${cut.join(", ")}`);
      }
    }
  }
});

for (const p of problems) console.log(`PROBLEM ${p}`);
console.log(`${files.length} chapters, ${problems.length} problems`);
process.exit(problems.length || files.length === 0 ? 1 : 0);
