# Image Compressor

CLI that compresses images to **WebP** in place with Google’s `cwebp` — good defaults for screenshots, AI exports, and app assets.

```bash
imgc ./photos
#  Found 12 image(s) — compress, quality=82, max_dim=2048px
#  ok [1/12] shot.png  4.2 MB → 380.1 KB  (91% saved)
```

## Features

- File or whole folder (recursive)
- Converts JPG / PNG / BMP / TIFF / WebP → WebP
- Caps the longest side (default **2048px**) so huge exports shrink before encode
- Quality knob (`-q`, default **82**)
- Optional `--keep` so originals stay on disk
- `--dry-run` to preview without writing

## Requirements

- Python **3.10+**
- [`cwebp`](https://developers.google.com/speed/webp/docs/cwebp) (`libwebp` tools)

```bash
# Fedora / RHEL
sudo dnf install libwebp-tools

# Debian / Ubuntu
sudo apt install webp

# macOS
brew install webp
```

## Install

```bash
git clone https://github.com/baraa404/image-compressor.git
cd image-compressor
pip install -e .
```

Or run without installing:

```bash
pip install Pillow
python -m imgcompress.cli ./folder
```

## Usage

```bash
# Compress a folder (deletes non-WebP originals after success)
imgc ./exports

# Single file, keep the PNG
imgc shot.png --keep

# Higher quality, larger max size
imgc ./assets -q 90 --max-dim 4096

# Preview only
imgc ./photos --dry-run
```

| Flag | Default | Meaning |
|------|---------|---------|
| `-q` / `--quality` | `82` | WebP quality `0–100` |
| `--max-dim` | `2048` | Max longest side in pixels |
| `--keep` | off | Keep original after convert |
| `--dry-run` | off | List files, write nothing |

### Destructive by design

Without `--keep`, a successful `photo.jpg` → `photo.webp` **deletes** `photo.jpg`. Use `--keep` or `--dry-run` when you’re unsure.

## Supported formats

`.jpg` · `.jpeg` · `.png` · `.webp` · `.bmp` · `.tiff` · `.tif`

## License

MIT
