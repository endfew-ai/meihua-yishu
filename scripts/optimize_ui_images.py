from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "static" / "img"
OUTPUT_DIR = SOURCE_DIR / "optimized"


@dataclass(frozen=True)
class ImageJob:
    source: str
    slug: str
    widths: tuple[int, ...]
    quality: int = 82


JOBS = (
    ImageJob(
        source="automation-ui-hero-20260513.png",
        slug="automation-ui-hero-20260513",
        widths=(1920, 1280, 768),
        quality=82,
    ),
    ImageJob(
        source="ink-trigram-brush.png",
        slug="ink-trigram-brush",
        widths=(960, 640),
        quality=78,
    ),
    ImageJob(
        source="mhys-hero-brush-20260513.png",
        slug="mhys-hero-brush-20260513",
        widths=(960, 640),
        quality=78,
    ),
)


def open_rgb(path: Path) -> Image.Image:
    image = Image.open(path)
    if image.mode in {"RGBA", "LA"}:
        background = Image.new("RGBA", image.size, (7, 17, 31, 255))
        background.alpha_composite(image.convert("RGBA"))
        return background.convert("RGB")
    return image.convert("RGB")


def resize_to_width(image: Image.Image, width: int) -> Image.Image:
    if image.width <= width:
        return image.copy()
    height = round(image.height * (width / image.width))
    return image.resize((width, height), Image.Resampling.LANCZOS)


def optimize() -> list[tuple[Path, int]]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs: list[tuple[Path, int]] = []

    for job in JOBS:
        source = SOURCE_DIR / job.source
        if not source.exists():
            raise FileNotFoundError(f"Missing source image: {source}")

        with open_rgb(source) as image:
            for width in job.widths:
                resized = resize_to_width(image, width)
                output = OUTPUT_DIR / f"{job.slug}-{width}.webp"
                resized.save(output, "WEBP", quality=job.quality, method=6)
                outputs.append((output, output.stat().st_size))

    return outputs


def main() -> None:
    for output, size in optimize():
        print(f"{output.relative_to(ROOT)}\t{size:,} bytes")


if __name__ == "__main__":
    main()
