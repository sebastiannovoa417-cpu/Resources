#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

ICONSET_DIR="$PROJECT_DIR/assets/ZenSamurai.iconset"
ICNS_OUT="$PROJECT_DIR/assets/app_icon.icns"

python3 - <<'PY'
import os
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except Exception as e:
    print("Pillow is required for icon generation. Install with: python3 -m pip install pillow")
    sys.exit(1)

project_dir = Path(os.getcwd()).resolve()
iconset_dir = project_dir / "assets" / "ZenSamurai.iconset"
iconset_dir.mkdir(parents=True, exist_ok=True)

sizes = [16, 32, 64, 128, 256, 512, 1024]

charcoal = (18, 18, 18, 255)
gold = (212, 175, 55, 255)
soft_gold = (180, 150, 80, 255)

# Create base 1024x1024 icon
base_size = 1024
img = Image.new("RGBA", (base_size, base_size), charcoal)
draw = ImageDraw.Draw(img)

# Minimalist zen circle
margin = 140
circle_bbox = (margin, margin, base_size - margin, base_size - margin)
draw.ellipse(circle_bbox, outline=gold, width=28)

# Inner brush stroke line
stroke_y = base_size // 2
stroke_x1 = margin + 120
stroke_x2 = base_size - margin - 120
for w in range(8):
    draw.line((stroke_x1, stroke_y + w, stroke_x2, stroke_y + w), fill=soft_gold, width=4)

# Save all sizes
for size in sizes:
    resized = img.resize((size, size), Image.LANCZOS)
    name = f"icon_{size}x{size}.png"
    resized.save(iconset_dir / name)

# Save @2x sizes
for size in sizes[:-1]:
    size2x = size * 2
    resized = img.resize((size2x, size2x), Image.LANCZOS)
    name = f"icon_{size}x{size}@2x.png"
    resized.save(iconset_dir / name)

print(f"✅ Iconset generated at: {iconset_dir}")
PY

if ! command -v iconutil >/dev/null 2>&1; then
  echo "iconutil not found. This script requires macOS iconutil."
  exit 1
fi

iconutil -c icns "$ICONSET_DIR" -o "$ICNS_OUT"

echo "✅ App icon created: $ICNS_OUT"