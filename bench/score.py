"""Score decoded variants against their sources with SSIMULACRA2.

Higher is better: 90+ is visually lossless, 80+ high quality. Transparent images are judged as
seen, composited on a light and a dark page; the worse score counts.

    pip install ssimulacra2 pillow numpy
    python3 bench/score.py <corpus-dir> [out-dir]

Prints per-variant totals: bytes, share of the source, mean and minimum score.
"""
from __future__ import annotations

import collections
import statistics
import sys
from pathlib import Path

from PIL import Image
from ssimulacra2 import compute_ssimulacra2

PAGES = (((255, 255, 255), "light"), ((24, 24, 27), "dark"))


def flat(path: Path, background: tuple[int, int, int], target: Path) -> None:
    image = Image.open(path).convert("RGBA")
    page = Image.new("RGBA", image.size, background + (255,))
    page.alpha_composite(image)
    page.convert("RGB").save(target)


def main() -> None:
    corpus = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "out"
    work = out / "_score"
    work.mkdir(parents=True, exist_ok=True)
    totals: dict[str, list[tuple[int, int, float]]] = collections.defaultdict(list)
    sources = sorted(p for p in corpus.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    for source in sources:
        for background, tag in PAGES:
            flat(source, background, work / f"ref_{tag}.png")
        for encoded in sorted(out.glob(source.stem + ".*.*")):
            decoded = encoded.with_name(encoded.name + ".png")
            if encoded.suffix not in (".webp", ".avif") or not decoded.exists():
                continue
            scores = []
            for background, tag in PAGES:
                flat(decoded, background, work / "candidate.png")
                scores.append(float(compute_ssimulacra2(str(work / f"ref_{tag}.png"), str(work / "candidate.png"))))
            variant = encoded.name.split(".")[1]
            totals[variant].append((encoded.stat().st_size, source.stat().st_size, min(scores)))
    for variant, rows in sorted(totals.items()):
        size, source_size = sum(r[0] for r in rows), sum(r[1] for r in rows)
        scores = [r[2] for r in rows]
        print(
            f"{variant:20} {len(rows):3} files  {size / 1e6:8.2f} MB  {100 * size / source_size:5.1f}% of source"
            f"  ssimulacra2 mean {statistics.mean(scores):5.1f}  min {min(scores):5.1f}"
        )


if __name__ == "__main__":
    main()
