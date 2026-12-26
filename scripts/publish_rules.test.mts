/**
 * Tests for the publish kit's pure rules: YouTube chapters and thumbnail text size.
 * Needs no packages and renders nothing.  Usage: node --test scripts/publish_rules.test.mts
 */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { chapterProblems, formatStamp, mergeShortChapters } from "../src/lib/chapters.ts";
import { fitThumbText, THUMB_TEXT_BOX } from "../src/lib/thumbnail.ts";

const make = (...rows: [number, string][]) =>
  rows.map(([seconds, label]) => ({ t: formatStamp(seconds), seconds, label }));
const brief = (chapters: { t: string; label: string }[]) =>
  chapters.map((c) => `${c.t} ${c.label}`);

test("a short intro and a short outro are joined to their neighbours", () => {
  const merged = mergeShortChapters(
    make([0, "Intro"], [7, "Topic"], [60, "Program"], [200, "Challenge"], [235, "Next episode"]),
    240.5,
  );
  assert.deepEqual(brief(merged), ["0:00 Topic", "1:00 Program", "3:20 Challenge"]);
  assert.deepEqual(chapterProblems(merged, 240.5), []);
});

test("a short middle chapter joins the one before it", () => {
  const merged = mergeShortChapters(make([0, "A"], [30, "B"], [36, "C"], [90, "D"]), 120);
  assert.deepEqual(brief(merged), ["0:00 A", "0:36 C", "1:30 D"]);
});

test("chapters of exactly 10 seconds or more are not changed", () => {
  const chapters = make([0, "Intro"], [10, "Topic"], [60, "Next episode"]);
  assert.deepEqual(mergeShortChapters(chapters, 70), chapters);
});

test("too few chapters left is still reported", () => {
  const merged = mergeShortChapters(make([0, "Intro"], [5, "Topic"], [60, "End"]), 120);
  assert.deepEqual(chapterProblems(merged, 120), ["2 chapters (YouTube needs 3 or more)"]);
});

test("no word of a C++ thumbnail is wider than the text box", () => {
  for (let n = 1; n <= 90; n++) {
    const file = new URL(`../episodes-cpp/ep${String(n).padStart(3, "0")}.json`, import.meta.url);
    const text: string = JSON.parse(readFileSync(file, "utf-8")).youtube.thumbnail.text;
    const longest = Math.max(...text.split(/\s+/).map((w) => w.length));
    assert.ok(longest * fitThumbText(text) * 0.8 <= THUMB_TEXT_BOX.width, `EP ${n}: ${text}`);
  }
});
