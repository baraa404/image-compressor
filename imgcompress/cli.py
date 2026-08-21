#!/usr/bin/env python3
"""Compress images to WebP in place using Google's cwebp."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}


def require_cwebp() -> None:
    if shutil.which("cwebp"):
        return
    print(
        "cwebp not found.\n"
        "  Fedora/RHEL:  sudo dnf install libwebp-tools\n"
        "  Debian/Ubuntu: sudo apt install webp\n"
        "  macOS:         brew install webp",
        file=sys.stderr,
    )
    sys.exit(1)


def format_size(nbytes: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if nbytes < 1024:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1024
    return f"{nbytes:.1f} TB"


def collect_images(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in SUPPORTED else []
    return sorted(
        f for f in target.rglob("*") if f.is_file() and f.suffix.lower() in SUPPORTED
    )


def compress_image(
    path: Path,
    *,
    quality: int,
    max_dim: int,
    keep_original: bool,
    dry_run: bool,
) -> tuple[int, int]:
    original_size = path.stat().st_size
    out_path = path if path.suffix.lower() == ".webp" else path.with_suffix(".webp")

    with Image.open(path) as img:
        width, height = img.size

    cmd = ["cwebp", "-q", str(quality), "-mt", "-quiet", str(path), "-o", str(out_path)]
    if width > max_dim or height > max_dim:
        # Keep aspect ratio; cwebp treats 0 as "auto" on the other axis.
        cmd = [
            "cwebp",
            "-q",
            str(quality),
            "-resize",
            str(max_dim),
            "0",
            "-mt",
            "-quiet",
            str(path),
            "-o",
            str(out_path),
        ]

    if dry_run:
        return original_size, original_size

    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0:
        err = result.stderr.decode(errors="replace").strip() or "cwebp failed"
        raise RuntimeError(err)

    if not keep_original and path != out_path and path.exists():
        path.unlink()

    return original_size, out_path.stat().st_size


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="imgc",
        description="Compress images to WebP in place using cwebp.",
        epilog="By default, non-WebP originals are deleted after a successful convert. Pass --keep to keep them.",
    )
    parser.add_argument("target", help="Image file or folder to compress")
    parser.add_argument(
        "-q",
        "--quality",
        type=int,
        default=82,
        metavar="N",
        help="WebP quality 0–100 (default: 82)",
    )
    parser.add_argument(
        "--max-dim",
        type=int,
        default=2048,
        metavar="PX",
        help="Longest side after resize (default: 2048)",
    )
    parser.add_argument(
        "--keep",
        action="store_true",
        help="Keep original files after converting to WebP",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List what would be compressed without writing files",
    )
    return parser


def main() -> None:
    require_cwebp()
    args = build_parser().parse_args()

    if not 0 <= args.quality <= 100:
        print("quality must be between 0 and 100", file=sys.stderr)
        sys.exit(1)

    target = Path(args.target).expanduser().resolve()
    if not target.exists():
        print(f"Path not found: {target}", file=sys.stderr)
        sys.exit(1)

    files = collect_images(target)
    if not files:
        print("No supported images found.")
        return

    mode = "dry-run" if args.dry_run else "compress"
    print(
        f"Found {len(files)} image(s) — {mode}, "
        f"quality={args.quality}, max_dim={args.max_dim}px\n"
    )

    total_orig = total_new = errors = 0
    for index, path in enumerate(files, 1):
        try:
            orig, new = compress_image(
                path,
                quality=args.quality,
                max_dim=args.max_dim,
                keep_original=args.keep,
                dry_run=args.dry_run,
            )
            total_orig += orig
            total_new += new
            saved = round((1 - new / orig) * 100) if orig and not args.dry_run else 0
            if args.dry_run:
                print(f"  [{index}/{len(files)}] {path.name}  {format_size(orig)}")
            else:
                mark = "ok" if new < orig else "=="
                print(
                    f"  {mark} [{index}/{len(files)}] {path.name}  "
                    f"{format_size(orig)} → {format_size(new)}  ({saved}% saved)"
                )
        except Exception as exc:  # noqa: BLE001 — report per-file and continue
            errors += 1
            print(f"  xx [{index}/{len(files)}] {path.name}  ERROR: {exc}")

    if args.dry_run:
        print(f"\nWould process {len(files)} file(s). Re-run without --dry-run to write.")
        return

    saved_bytes = total_orig - total_new
    pct = round((1 - total_new / total_orig) * 100) if total_orig else 0
    print(
        f"\n{'-' * 50}\n"
        f"  Total:  {format_size(total_orig)} → {format_size(total_new)}\n"
        f"  Saved:  {format_size(saved_bytes)} ({pct}%)"
    )
    if errors:
        print(f"  Errors: {errors}")
    print("-" * 50)

    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
