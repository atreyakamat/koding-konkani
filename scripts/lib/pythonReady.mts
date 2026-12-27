/**
 * Render-readiness rules for one Python episode (used by scripts/check_render_ready.mts --lang python).
 *
 * The Python course gives its scenes explicit data (scripts/py_enrich.py writes scene.props and
 * scene.memory), so its rules differ from the C++ ones, which read points, analogy and diagram on the
 * scene. A scene that has lost this data would fall back to text guessed from its shot description,
 * come out empty, or crash the render. Every rule here is about missing or broken data. How long text
 * fits its card is not checked: look at stills for that (scripts/stills_all.mts).
 */
import { z } from "zod";
import type { Episode, Scene, SceneTemplate } from "../../src/lib/episode.ts";
import { IllustrationSchema, type IllustrationSpec } from "../../src/lib/illustration.ts";

/** Allowed templates per scene. Scene 3 of EP 2 is an install guide, so it has no code. */
const SCENE_SLOTS: readonly (readonly SceneTemplate[])[] = [
  ["title-card"],
  ["concept-slide"],
  ["code-explain", "concept-slide"],
  ["memory-boxes", "concept-slide"],
  ["code-explain"],
  ["terminal"],
  ["concept-slide"],
  ["bug-of-the-day"],
  ["pun-card"],
  ["challenge"],
  ["outro"],
];

const SIGN_OFF = "Keep coding, says Xecxec!";
const Text = z.string().refine((t) => t.trim().length > 0, "is empty");

const ConceptProps = z.object({
  lines: z.array(Text).min(1),
  analogy: z.object({ title: Text, body: Text }).nullish(),
  illustration: IllustrationSchema.optional(),
});
const CodeProps = z.object({ lang: z.literal("python"), command: Text, output: Text });
const TerminalProps = z.object({
  lines: z.array(z.object({ text: z.string().min(1), kind: z.string().optional() })).min(1),
});
const BugProps = z.object({
  wrongCode: Text,
  fixedCode: Text,
  why: Text,
  error: z.string(),
  lang: z.literal("python"),
  errorOverride: z
    .object({
      lines: z.array(z.string()),
      hang: z.boolean().optional(),
      caption: z.string().optional(),
    })
    .optional(),
});

const illustrationProblems = (spec: IllustrationSpec): string[] => {
  const out: string[] = [];
  const ids = new Set(spec.objects.map((o) => o.id));
  const boxIds = new Set(spec.objects.filter((o) => o.shape !== "arrow").map((o) => o.id));
  for (const o of spec.objects) {
    if (o.shape === "arrow") {
      if (!boxIds.has(o.from ?? "") || !boxIds.has(o.to ?? ""))
        out.push(`illustration arrow ${o.id} joins a missing box`);
    } else if ([o.col, o.row, o.w, o.h].includes(undefined)) {
      out.push(`illustration ${o.id} has no position or size`);
    }
    if (!spec.steps.some((s) => s.target === o.id && (s.do === "show" || s.do === "draw")))
      out.push(`illustration ${o.id} is never shown`);
  }
  for (const s of spec.steps)
    if (!ids.has(s.target)) out.push(`illustration step names a missing object (${s.target})`);
  return out;
};

const codeProblems = (scene: Scene): string[] => {
  if (!scene.code?.source.trim()) return ["no code"];
  const lineCount = scene.code.source.split("\n").length;
  const cues = [...scene.narration.matchAll(/\[HL (\d+)\]/g)].map((m) => Number(m[1]));
  if (cues.length === 0) return ["no [HL n] cues"];
  return cues
    .filter((line) => line < 1 || line > lineCount)
    .map((line) => `[HL ${line}] is outside the ${lineCount} code lines`);
};

const conceptProblems = (
  episode: Episode,
  scene: Scene,
  props: z.infer<typeof ConceptProps>,
): string[] => {
  if (props.illustration) return illustrationProblems(props.illustration);
  // Module 0 is written by hand and shows lines here; every later module draws a picture.
  return scene.id === 4 && episode.module > 0 ? ["no illustration"] : [];
};

const terminalProblems = ({ lines }: z.infer<typeof TerminalProps>): string[] => {
  const out: string[] = [];
  if (!lines.some((l) => l.kind === "input" && l.text.startsWith("python ")))
    out.push("terminal shows no python command");
  if (!lines.some((l) => l.kind === "output" && l.text.trim()))
    out.push("terminal shows no program output");
  return out;
};

const bugProblems = ({ error, errorOverride }: z.infer<typeof BugProps>): string[] => {
  // A bug that prints nothing (EP 20, 41) or never ends (EP 16) has an empty message on purpose:
  // the panel then shows its caption or a waiting prompt.
  const panel = errorOverride ?? { lines: [error] };
  const shown = panel.hang || panel.caption?.trim() || panel.lines.join("").trim();
  return shown ? [] : ["the bug panel has no error, no output and no caption"];
};

const outroProblems = (episode: Episode, scene: Scene, total: number): string[] => {
  const { nextEp, nextTitle, finaleLine } = scene.props ?? {};
  const out: string[] = [];
  if (episode.ep < total) {
    if (nextEp !== episode.ep + 1) out.push(`the outro must name EP ${episode.ep + 1}`);
    if (!Text.safeParse(nextTitle).success) out.push("no nextTitle for the outro");
    return out;
  }
  if (nextTitle !== undefined) out.push("the last episode must have no nextTitle");
  if (typeof finaleLine !== "string" || !finaleLine.startsWith(`${total} episodes`))
    out.push(`the outro must say "${total} episodes" (finaleLine is ${String(finaleLine)})`);
  return out;
};

/** Reads the scene's props, then runs `rules` on them. Missing or wrong fields stop there. */
const checkProps = <T,>(
  schema: z.ZodType<T>,
  scene: Scene,
  rules: (props: T) => string[] = () => [],
): string[] => {
  const parsed = schema.safeParse(scene.props ?? {});
  if (parsed.success) return rules(parsed.data);
  return parsed.error.issues.map((issue) => `props.${issue.path.join(".")}: ${issue.message}`);
};

const sceneProblems = (episode: Episode, scene: Scene, total: number): string[] => {
  switch (scene.template) {
    case "concept-slide":
      return checkProps(ConceptProps, scene, (props) => conceptProblems(episode, scene, props));
    case "code-explain":
      return [...checkProps(CodeProps, scene), ...codeProblems(scene)];
    case "memory-boxes":
      return scene.memory ? [] : ["memory-boxes without memory frames"];
    case "terminal":
      return checkProps(TerminalProps, scene, terminalProblems);
    case "bug-of-the-day":
      return checkProps(BugProps, scene, bugProblems);
    case "outro":
      return outroProblems(episode, scene, total);
    default:
      return [];
  }
};

const shortProblems = (episode: Episode): string[] => {
  const problems: string[] = [];
  if (new Set(episode.shorts.map((s) => s.id)).size !== 5 || episode.shorts.length !== 5)
    problems.push(`Shorts are ${episode.shorts.map((s) => s.id).join(", ")} (need S1 to S5)`);
  for (const s of episode.shorts) {
    if (s.lengthSec < 35 || s.lengthSec > 45)
      problems.push(`${s.id}: ${s.lengthSec} s (need 35-45)`);
    if (
      !s.fromScenes.length ||
      !s.fromScenes.every((id) => episode.scenes.some((x) => x.id === id))
    )
      problems.push(`${s.id}: fromScenes is empty or names a missing scene`);
    if (!s.script.includes(SIGN_OFF)) problems.push(`${s.id}: no sign-off`);
  }
  return problems;
};

/** Every problem that would leave a scene or a Short of this episode empty, wrong or crashed. */
export const pythonEpisodeProblems = (episode: Episode, total: number): string[] => {
  const problems: string[] = [];
  if (episode.scenes.length !== SCENE_SLOTS.length)
    problems.push(`${episode.scenes.length} scenes (need ${SCENE_SLOTS.length})`);
  episode.scenes.forEach((scene, i) => {
    const allowed = SCENE_SLOTS[i];
    if (scene.id !== i + 1) problems.push(`scene ${i + 1} has id ${scene.id}`);
    if (allowed && !allowed.includes(scene.template))
      problems.push(`scene ${scene.id} is ${scene.template}, expected ${allowed.join(" or ")}`);
    if (!scene.narration.trim()) problems.push(`scene ${scene.id} has no narration`);
    if (/\[HL:/.test(scene.narration))
      problems.push(`scene ${scene.id}: unresolved [HL: text] anchor`);
    problems.push(...sceneProblems(episode, scene, total).map((p) => `scene ${scene.id}: ${p}`));
  });
  problems.push(...shortProblems(episode));
  return problems;
};
