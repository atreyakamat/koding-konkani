"""Generate flat pastel neo-brutalist artwork for C++ episodes using FLUX.1 [schnell].

Runs quantized (4-bit NF4 via bitsandbytes) with CPU offload so it fits in 12 GB VRAM
and 16 GB system RAM. Skips images that already exist.
"""

from __future__ import annotations

import argparse
import gc
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Keep Hugging Face cache on H: (repo drive) rather than C: to avoid filling system drive.
os.environ.setdefault("HF_HOME", str(ROOT / ".cache" / "huggingface"))

import torch  # noqa: E402
from diffusers import FluxPipeline, PipelineQuantizationConfig  # noqa: E402

MODEL_ID = "black-forest-labs/FLUX.1-schnell"
EPISODES_DIR = ROOT / "episodes-cpp"
ART_DIR = ROOT / "audio" / "art" / "cpp"

HEX_NAMES: dict[str, str] = {
    "#FF6F59": "coral tomato red",
    "#FFD8BE": "soft peach",
    "#FFB88A": "warm apricot",
    "#FFE58A": "butter yellow",
    "#FFF4EC": "warm cream",
    "#BFD7FF": "pastel sky blue",
    "#B8F2D0": "fresh mint green",
    "#D9C9FF": "soft lilac",
    "#1E2A4A": "deep navy blue",
    "#111111": "ink black",
    "#FFFFFF": "crisp white",
}


def colour_name(hex_code: str) -> str:
    return HEX_NAMES.get(hex_code.upper(), hex_code)


def build_prompt(ep_data: dict) -> str:
    title = ep_data["title"]
    colours = ep_data.get("colours", {})
    bg = colour_name(colours.get("bg", "#FFD8BE"))
    accent = colour_name(colours.get("accent", "#FF6F59"))
    return (
        f"Flat pastel neo-brutalist geometric illustration representing the C++ programming "
        f"concept '{title}', solid flat colour blocks in {bg} and {accent} with warm cream "
        f"highlights, bold thick black ink outlines, hard offset drop shadows, clean minimal "
        f"abstract shapes, crisp modern editorial graphic design. "
        f"No text, no letters, no numbers, no words, no logos, no people, no characters, "
        f"no gradients, no shading, no photorealism."
    )


def load_pipeline() -> FluxPipeline:
    quant_config = PipelineQuantizationConfig(
        quant_backend="bitsandbytes_4bit",
        quant_kwargs={
            "load_in_4bit": True,
            "bnb_4bit_quant_type": "nf4",
            "bnb_4bit_compute_dtype": torch.bfloat16,
        },
        components_to_quantize=["transformer", "text_encoder_2"],
    )
    pipe = FluxPipeline.from_pretrained(
        MODEL_ID,
        quantization_config=quant_config,
        torch_dtype=torch.bfloat16,
    )
    pipe.enable_model_cpu_offload()
    return pipe


def parse_episodes(args: argparse.Namespace) -> list[int]:
    if args.all:
        return list(range(1, 91))
    if args.episodes:
        return sorted(set(args.episodes))
    return list(range(args.start, args.end + 1))


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate FLUX.1-schnell artwork for C++ episodes.")
    parser.add_argument("--episodes", type=int, nargs="+", help="Specific episode numbers (e.g. 1 13 31)")
    parser.add_argument("--start", type=int, default=1, help="Start episode (inclusive)")
    parser.add_argument("--end", type=int, default=90, help="End episode (inclusive)")
    parser.add_argument("--all", action="store_true", help="Generate for all 90 episodes")
    parser.add_argument("--width", type=int, default=1024)
    parser.add_argument("--height", type=int, default=576)
    parser.add_argument("--steps", type=int, default=4)
    args = parser.parse_args()

    ART_DIR.mkdir(parents=True, exist_ok=True)
    episodes = parse_episodes(args)
    pending = [n for n in episodes if not (ART_DIR / f"ep{n:03d}.png").exists()]

    if not pending:
        print("All requested episode images already exist.")
        return 0

    print(f"Generating {len(pending)} image(s) with {MODEL_ID} (4-bit NF4 + CPU offload)...")
    pipe = load_pipeline()

    for idx, n in enumerate(pending, 1):
        ep_json = EPISODES_DIR / f"ep{n:03d}.json"
        if not ep_json.exists():
            print(f"SKIP ep{n:03d}: {ep_json} not found")
            continue
        ep_data = json.loads(ep_json.read_text(encoding="utf-8"))
        prompt = build_prompt(ep_data)
        seed = 1000 + n
        generator = torch.Generator("cpu").manual_seed(seed)

        print(f"[{idx}/{len(pending)}] EP {n:02d} ({ep_data['title']}) seed={seed}...")
        image = pipe(
            prompt=prompt,
            width=args.width,
            height=args.height,
            num_inference_steps=args.steps,
            guidance_scale=0.0,
            max_sequence_length=256,
            generator=generator,
        ).images[0]

        out_path = ART_DIR / f"ep{n:03d}.png"
        image.save(out_path)
        print(f"  saved -> {out_path.relative_to(ROOT)}")

        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
