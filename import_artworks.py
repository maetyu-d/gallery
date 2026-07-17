#!/usr/bin/env python3
"""Create web-ready WebP artwork derivatives and update artworks.json.

Usage:
  python3 import_artworks.py originals/*
  python3 import_artworks.py "some image.png"

Requires Pillow: python3 -m pip install --user Pillow
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps, UnidentifiedImageError

Image.MAX_IMAGE_PIXELS = None

ROOT = Path(__file__).resolve().parent
DISPLAY_DIR = ROOT / "images" / "display"
THUMB_DIR = ROOT / "images" / "thumbnails"
CATALOGUE = ROOT / "artworks.json"
ALLOWED = {".jpg", ".jpeg", ".png", ".webp"}


def bytes_label(size: int) -> str:
    units = ("B", "KB", "MB", "GB")
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{size} B"


def safe_stem(path: Path, used: set[str]) -> str:
    stem = path.stem.lower().strip()
    stem = re.sub(r"[^a-z0-9]+", "-", stem).strip("-") or "artwork"
    candidate, number = stem, 2
    while candidate in used:
        candidate = f"{stem}-{number}"
        number += 1
    used.add(candidate)
    return candidate


def contain_size(size: tuple[int, int], maximum: int) -> tuple[int, int]:
    width, height = size
    scale = min(1.0, maximum / max(width, height))
    return (max(1, round(width * scale)), max(1, round(height * scale)))


def webp(image: Image.Image, destination: Path, maximum: int) -> tuple[int, int]:
    target = contain_size(image.size, maximum)
    if target != image.size:
        image = image.resize(target, Image.Resampling.LANCZOS)
    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
    image.save(destination, "WEBP", quality=88, method=6)
    return target


def resized_source(source: Path, size: tuple[int, int], maximum: int, temporary: Path) -> Path:
    """Let macOS ImageIO downsize exceptionally large originals before Pillow decodes them."""
    if max(size) <= 5000:
        return source
    output = temporary / f"{source.stem}-{maximum}.png"
    result = subprocess.run(["sips", "-Z", str(maximum), str(source), "--out", str(output)], capture_output=True, text=True)
    if result.returncode or not output.exists():
        raise OSError(result.stderr.strip() or result.stdout.strip() or "sips could not resize the source")
    return output


def load_catalogue() -> list[dict[str, Any]]:
    if not CATALOGUE.exists():
        return []
    try:
        data = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Cannot read {CATALOGUE.name}: {error}") from error
    if not isinstance(data, list):
        raise RuntimeError(f"{CATALOGUE.name} must contain a JSON array.")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate web-sized WebP gallery assets.")
    parser.add_argument("sources", nargs="+", type=Path, help="JPEG, PNG, or WebP source files")
    args = parser.parse_args()
    DISPLAY_DIR.mkdir(parents=True, exist_ok=True)
    THUMB_DIR.mkdir(parents=True, exist_ok=True)
    catalogue = load_catalogue()
    by_source = {entry.get("sourceFilename"): entry for entry in catalogue}
    used_ids = {entry.get("id") for entry in catalogue if entry.get("id")}
    created = 0

    for source in args.sources:
        source = source.expanduser().resolve()
        if not source.is_file():
            print(f"ERROR: Source file not found: {source}", file=sys.stderr)
            continue
        if source.suffix.lower() not in ALLOWED:
            print(f"ERROR: Unsupported file type: {source.name} (use JPEG, PNG, or WebP)", file=sys.stderr)
            continue
        try:
            with Image.open(source) as opened:
                original_size = opened.size
            with tempfile.TemporaryDirectory(prefix="gallery-import-") as temp:
                temporary = Path(temp)
                artwork_id = by_source.get(source.name, {}).get("id") or safe_stem(source, used_ids)
                display = DISPLAY_DIR / f"{artwork_id}.webp"
                thumbnail = THUMB_DIR / f"{artwork_id}.webp"
                with Image.open(resized_source(source, original_size, 3500, temporary)) as opened:
                    display_size = webp(ImageOps.exif_transpose(opened), display, 3500)
                with Image.open(resized_source(source, original_size, 600, temporary)) as opened:
                    thumb_size = webp(ImageOps.exif_transpose(opened), thumbnail, 600)
        except (UnidentifiedImageError, OSError, ValueError) as error:
            print(f"ERROR: Could not process '{source.name}': {error}", file=sys.stderr)
            continue

        entry = by_source.get(source.name, {})
        entry.update({
            "id": artwork_id,
            "title": entry.get("title") or source.stem,
            "date": entry.get("date", ""),
            "description": entry.get("description", ""),
            "alt": entry.get("alt") or "TODO: Add descriptive alt text.",
            "category": entry.get("category", ""),
            "sourceFilename": source.name,
            "thumbnail": f"images/thumbnails/{artwork_id}.webp",
            "image": f"images/display/{artwork_id}.webp",
            "width": display_size[0],
            "height": display_size[1],
        })
        if source.name in by_source:
            catalogue[catalogue.index(by_source[source.name])] = entry
        else:
            catalogue.append(entry)
        by_source[source.name] = entry
        print(
            f"{source.name}: original {bytes_label(source.stat().st_size)}; "
            f"display {bytes_label(display.stat().st_size)} ({display_size[0]}×{display_size[1]}); "
            f"thumbnail {bytes_label(thumbnail.stat().st_size)} ({thumb_size[0]}×{thumb_size[1]})"
        , flush=True)
        created += 1

    CATALOGUE.write_text(json.dumps(catalogue, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated {CATALOGUE.name}: {len(catalogue)} artwork(s); processed {created} file(s).")
    return 0 if created == len(args.sources) else 1


if __name__ == "__main__":
    raise SystemExit(main())
