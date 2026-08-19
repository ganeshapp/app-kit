#!/usr/bin/env bash
# Rasterize an app's brand SVGs into the PNG masters flutter_launcher_icons
# consumes, then:
#   dart run flutter_launcher_icons
#
# Usage:
#   ./tool/raster_brand.sh brand/<name>_icon.svg brand/<name>_foreground.svg [outdir]
#
# rsvg-convert is the rasteriser because it is the one that is actually
# installed (no ImageMagick, no Inkscape, no cairosvg):
#   brew install librsvg
set -euo pipefail

ICON="${1:?usage: raster_brand.sh <icon.svg> <foreground.svg> [outdir]}"
FOREGROUND="${2:?missing foreground svg}"
OUT="${3:-assets/brand}"
MONO="${ICON%_icon.svg}_monochrome.svg"
MARK="${ICON%_icon.svg}_mark.svg"

command -v rsvg-convert >/dev/null || {
  echo "rsvg-convert not found. brew install librsvg" >&2; exit 1; }

mkdir -p "$OUT"
BASE=$(basename "${ICON%_icon.svg}")

# -a keeps the aspect ratio; without it a non-square viewBox silently stretches.
# -b none preserves alpha - never pass -b to a layer that must be transparent,
# it collapses the output to opaque RGB.
rsvg-convert -w 1024 -h 1024 -a         "$ICON"       -o "$OUT/${BASE}_icon_1024.png"
rsvg-convert -w 1024 -h 1024 -a -b none "$FOREGROUND" -o "$OUT/${BASE}_foreground_1024.png"
rsvg-convert -w  512 -h  512 -a         "$ICON"       -o "$OUT/${BASE}_playstore_512.png"
[ -f "$MONO" ] && rsvg-convert -w 1024 -h 1024 -a -b none "$MONO" -o "$OUT/${BASE}_monochrome_1024.png"
[ -f "$MARK" ] && rsvg-convert -w  512 -h  512 -a -b none "$MARK" -o "$OUT/${BASE}_mark.png"

echo "Wrote:"
ls -la "$OUT"

cat <<'NOTE'

Add to pubspec.yaml (adaptive_icon_background is the kit's dark surface):

flutter_launcher_icons:
  android: true
  ios: false
  image_path: "assets/brand/<name>_icon_1024.png"
  adaptive_icon_background: "#0E0F11"
  adaptive_icon_foreground: "assets/brand/<name>_foreground_1024.png"
  adaptive_icon_monochrome: "assets/brand/<name>_monochrome_1024.png"
NOTE
