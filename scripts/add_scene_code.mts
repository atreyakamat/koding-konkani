/**
 * Fix pass 4, item 1. Adds ONLY `scene.code` to code-explain scenes that have none, taking the
 * source and output from the episode's own `codeFiles` (parsed from the Bible's "Code shown"
 * blocks, which are unlabelled in these episodes, so the parser could not match them to scenes).
 * The mapping below is explicit: scene -> Nth Bible code block, in the order the scenes name them.
 * Nothing else in the JSON changes (CRLF and 2-space layout kept). Every added source is also
 * compiled with gcc (-Wall -Wextra -fsyntax-only) here.
 *
 * Usage: node scripts/add_scene_code.mts [--write]   (dry run without --write)
 */
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const ROOT = new URL("..", import.meta.url).pathname.replace(/^\/([a-zA-Z]:)/, "$1");
const WRITE = process.argv.includes("--write");

type CodeFile = { file: string; source: string; output?: string };
type Scene = { id: number; template: string; narration: string; code?: CodeFile; [k: string]: unknown };
type Ep = { scenes: Scene[]; codeFiles: CodeFile[]; challengeAnswer: string };

/** [episode, scene, Bible code block number (1-based) | "ep27-answer", file name shown on the panel] */
const MAP: [number, number, number | "ep27-answer", string][] = [
  [26, 5, 1, "sorry.c"], [26, 8, 2, "double.c"],
  [28, 1, "ep27-answer", "table.c"], [28, 3, 1, "once.c"], [28, 4, 2, "dowhile.c"], [28, 6, 3, "menu.c"],
  [29, 5, 1, "brk.c"], [29, 8, 2, "skip3.c"],
  [30, 4, 1, "nested.c"], [30, 6, 2, "times.c"],
  [31, 4, 1, "tri.c"], [31, 5, 2, "invtri.c"], [31, 7, 3, "rt4.c"],
  [32, 4, 1, "pyr.c"], [32, 5, 2, "diamond.c"], [32, 7, 3, "floyd.c"],
  [41, 5, 1, "ep41_arrays.c"],
  [44, 6, 1, "ep44_swap.c"],
  [59, 5, 1, "double.c"],
  [61, 7, 2, "ep61copy.c"],
  [69, 6, 1, "write.c"], [69, 9, 2, "append.c"],
  [70, 4, 1, "readlines.c"], [70, 6, 2, "marks.c"],
  [71, 4, 1, "binwrite.c"], [71, 5, 2, "binread.c"], [71, 7, 2, "binread.c"], [71, 8, 3, "update.c"],
];

const path = (n: number): string => join(ROOT, "episodes", `ep${String(n).padStart(3, "0")}.json`);
const tmp = mkdtempSync(join(tmpdir(), "addcode-"));

/** The EP27 challenge answer is a bare snippet; wrapped in a main() so it is a whole program. */
const wrapSnippet = (snippet: string): string => {
  const body = snippet.replace(/^\(worked example\)\n/, "").trimEnd();
  const inner = body.split("\n").map((l) => `    ${l}`).join("\n");
  return `#include <stdio.h>\n\nint main(void) {\n${inner}\n    return 0;\n}`;
};

const gccOk = (name: string, source: string): string => {
  const f = join(tmp, name);
  writeFileSync(f, source.replace(/\r\n/g, "\n"));
  try {
    execFileSync("gcc", ["-Wall", "-Wextra", "-fsyntax-only", f], { stdio: "pipe" });
    return "ok";
  } catch (e) {
    return "FAIL " + String((e as { stderr?: Buffer }).stderr ?? e).split("\n").slice(0, 2).join(" ");
  }
};

const rows: string[] = ["| Episode | Scene | File shown | Source | gcc |", "|---|---|---|---|---|"];
const byEp = new Map<number, typeof MAP>();
for (const m of MAP) byEp.set(m[0], [...(byEp.get(m[0]) ?? []), m]);

for (const [n, items] of byEp) {
  const raw = readFileSync(path(n), "utf-8");
  const ep = JSON.parse(raw) as Ep;
  for (const [, sceneId, block, file] of items) {
    const idx = ep.scenes.findIndex((s) => s.id === sceneId);
    const scene = ep.scenes[idx];
    if (!scene || scene.template !== "code-explain") throw new Error(`ep${n} s${sceneId} not code-explain`);
    if (scene.code) throw new Error(`ep${n} s${sceneId} already has code`);
    let code: CodeFile;
    let source: string;
    if (block === "ep27-answer") {
      const prev = JSON.parse(readFileSync(path(27), "utf-8")) as Ep;
      code = { file, source: wrapSnippet(prev.challengeAnswer) };
      source = "EP27 challenge answer in docs/bible (wrapped in main)";
    } else {
      const cf = ep.codeFiles[block - 1];
      if (!cf) throw new Error(`ep${n}: no Bible code block ${block}`);
      code = { file, source: cf.source, ...(cf.output ? { output: cf.output } : {}) };
      source = `Code shown, block ${block} (${cf.file})`;
    }
    // Insert `code` right after `narration`, the way bible_to_json.py orders it.
    const entries = Object.entries(scene).flatMap(([k, v]) => (k === "narration" ? [[k, v], ["code", code]] : [[k, v]]));
    ep.scenes[idx] = Object.fromEntries(entries) as Scene;
    rows.push(`| EP${n} | ${sceneId} | \`${file}\` | ${source} | ${gccOk(`ep${n}_s${sceneId}.c`, code.source)} |`);
  }
  if (WRITE) writeFileSync(path(n), (JSON.stringify(ep, null, 2) + "\n").replace(/\n/g, "\r\n"), "utf-8");
}
console.log(rows.join("\n"));
console.log(WRITE ? "written" : "dry run (use --write)");
