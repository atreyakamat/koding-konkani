/** Finds the programs that the basics video needs, always by their full path. */
import { existsSync, statSync } from "node:fs";
import { delimiter, isAbsolute, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = fileURLToPath(new URL("../..", import.meta.url));
const WINDOWS = process.platform === "win32";

export const fail = (message: string): never => {
  console.error(`\nSTOPPED: ${message}`);
  process.exit(1);
};

/**
 * The full path of a program on PATH, or null. Starting a program by its bare name lets Windows also look in the current
 * folder, so a stray ffmpeg.exe there could run instead. Only full folder paths outside this project count.
 */
export const findTool = (name: string): string | null => {
  const file = WINDOWS ? `${name}.exe` : name;
  for (const entry of (process.env.PATH ?? "").split(delimiter)) {
    const dir = entry.replaceAll('"', "").trim();
    if (!isAbsolute(dir) || resolve(dir) === resolve(ROOT)) continue;
    const path = join(dir, file);
    if (existsSync(path) && statSync(path).isFile()) return path;
  }
  return null;
};
export const tool = (name: "ffmpeg" | "ffprobe"): string =>
  findTool(name) ?? fail(`${name} was not found. Install FFmpeg and add its folder to PATH.`);

const system32 = (...parts: string[]): string =>
  join(process.env.SystemRoot ?? String.raw`C:\Windows`, "System32", ...parts);
export const POWERSHELL = system32("WindowsPowerShell", "v1.0", "powershell.exe");
export const nvidiaSmi = (): string | null =>
  [system32("nvidia-smi.exe")].find((p) => WINDOWS && existsSync(p)) ?? findTool("nvidia-smi");

/** Edge is on every Windows 11 PC; Chrome works as well. KK_BROWSER picks another one. */
export const findBrowser = (): string => {
  if (process.env.KK_BROWSER) return process.env.KK_BROWSER;
  const bases = [
    process.env.ProgramFiles,
    process.env["ProgramFiles(x86)"],
    process.env.LOCALAPPDATA,
  ];
  const places = [
    ["Google", "Chrome", "Application", "chrome.exe"],
    ["Microsoft", "Edge", "Application", "msedge.exe"],
  ];
  for (const place of places) {
    for (const base of bases) {
      if (base && existsSync(join(base, ...place))) return join(base, ...place);
    }
  }
  return fail("Google Chrome or Microsoft Edge was not found.");
};
