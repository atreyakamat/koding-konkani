/** Finds the graphics card with the most memory, and the video encoder on it. There is no fallback to the processor. */
import { spawnSync } from "node:child_process";
import { fail, nvidiaSmi, POWERSHELL, tool } from "./tools.mts";

export type Gpu = { name: string; gb: number };
export type Encoder = { name: string; args: string[] };

// The registry holds the real memory size. Win32_VideoController stops at 4 GB.
const LIST = String.raw`Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\0*' -ErrorAction SilentlyContinue | Where-Object { $_.'HardwareInformation.qwMemorySize' } | ForEach-Object { '{0}|{1}' -f $_.DriverDesc, $_.'HardwareInformation.qwMemorySize' }`;

export const listGpus = (): Gpu[] => {
  const out: Gpu[] = [];
  if (process.platform === "win32") {
    const r = spawnSync(POWERSHELL, ["-NoProfile", "-NonInteractive", "-Command", LIST], {
      encoding: "utf-8",
    });
    for (const line of (r.stdout ?? "").split(/\r?\n/)) {
      const [name, bytes] = line.split("|");
      if (name && Number(bytes) > 0) out.push({ name: name.trim(), gb: Number(bytes) / 2 ** 30 });
    }
  }
  const smi = nvidiaSmi();
  if (!out.length && smi) {
    const r = spawnSync(smi, ["--query-gpu=name,memory.total", "--format=csv,noheader,nounits"], {
      encoding: "utf-8",
    });
    for (const line of (r.stdout ?? "").trim().split(/\r?\n/)) {
      const [name, mb] = line.split(",");
      if (name && Number(mb) > 0) out.push({ name: name.trim(), gb: Number(mb) / 1024 });
    }
  }
  return out.sort((a, b) => b.gb - a.gb);
};

const COLOUR = "-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv";
// Each of these encoders is a circuit on the graphics card. Without the card, ffmpeg stops with an error.
const ENCODERS: Record<string, string> = {
  h264_nvenc:
    "-preset p5 -tune hq -profile:v high -rc vbr -cq 21 -b:v 0 -maxrate 30M -bufsize 60M -spatial-aq 1 -bf 0 -g 60",
  h264_amf: "-quality quality -profile:v high -rc cqp -qp_i 20 -qp_p 22 -bf 0 -g 60",
  h264_qsv: "-preset slow -profile:v high -global_quality 21 -bf 0 -g 60",
  libx264: "-preset veryfast -crf 20 -bf 0 -g 60", // tests only, see KK_TEST_CPU
};
/** KK_TEST_CPU=1 lets the automatic checks run on a computer with no graphics card. Never use it for the real video. */
export const TEST_CPU = process.env.KK_TEST_CPU === "1";

const encoder = (name: string): Encoder => ({
  name,
  args: ["-c:v", name, ...`${ENCODERS[name]} ${COLOUR}`.split(" ")],
});
const encoderFor = (gpu: string): string => {
  if (/nvidia|geforce|quadro|rtx|gtx/i.test(gpu)) return "h264_nvenc";
  if (/amd|radeon/i.test(gpu)) return "h264_amf";
  if (/intel|arc/i.test(gpu)) return "h264_qsv";
  return fail(`I do not know a hardware video encoder for "${gpu}".`);
};

/** The card, and its encoder after a short real test. Stops when the card cannot encode. */
export const requireGpu = (): { gpu: Gpu; encoder: Encoder } => {
  if (TEST_CPU)
    return { gpu: { name: "TEST ON THE PROCESSOR", gb: 0 }, encoder: encoder("libx264") };
  const gpus = listGpus();
  console.log("Graphics cards on this PC:");
  for (const g of gpus) console.log(`  ${g.name}: ${g.gb.toFixed(1)} GB`);
  const gpu = gpus[0];
  if (!gpu) return fail("no graphics card with its own memory was found.");
  const e = encoder(encoderFor(gpu.name));
  const r = spawnSync(
    tool("ffmpeg"),
    [
      ..."-hide_banner -loglevel error -f lavfi -i testsrc2=s=1920x1080:r=30:d=2".split(" "),
      ...["-pix_fmt", "nv12", ...e.args, "-f", "null", "-"],
    ],
    { encoding: "utf-8" },
  );
  if (r.status !== 0)
    return fail(
      `the encoder ${e.name} on ${gpu.name} does not start. Update the graphics driver and FFmpeg.\n${(r.stderr ?? "").trim().slice(-900)}`,
    );
  console.log(`Use: ${gpu.name}, encoder ${e.name} (tested)`);
  return { gpu, encoder: e };
};

/** True when the browser draws on this card. The browser reports for example "ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 ...)". */
export const drawsOn = (renderer: string, gpu: Gpu): boolean => {
  const plain = (s: string): string =>
    s
      .toLowerCase()
      .replace(/\((r|tm)\)/g, "")
      .replace(/[^a-z0-9]+/g, " ")
      .trim();
  return TEST_CPU || plain(renderer).includes(plain(gpu.name));
};

/** Load of an NVIDIA card right now, in percent, or null for other cards. */
export const gpuLoad = (): { draw: number; encode: number } | null => {
  const smi = TEST_CPU ? null : nvidiaSmi();
  if (!smi) return null;
  const r = spawnSync(
    smi,
    ["--query-gpu=utilization.gpu,utilization.encoder", "--format=csv,noheader,nounits"],
    { encoding: "utf-8", timeout: 5000 },
  );
  const [draw, encode] = (r.stdout ?? "").split(",").map(Number);
  return Number.isFinite(draw) && Number.isFinite(encode) ? { draw, encode } : null;
};
