#!/usr/bin/env python3
"""
Generate PNG placeholder assets for game testing
Creates all required assets with proper dimensions
"""

import os
import sys

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("❌ Pillow not installed. Installing...")
    os.system("pip install Pillow -q")
    from PIL import Image, ImageDraw

def create_placeholder_asset(filename, width, height, color_rgb, text="", assets_dir="assets"):
    """Create a placeholder PNG asset"""
    os.makedirs(assets_dir, exist_ok=True)
    
    # Create image with background
    img = Image.new('RGBA', (width, height), color_rgb + (255,))
    draw = ImageDraw.Draw(img)
    
    # Add border
    border_color = (50, 50, 50, 255)
    draw.rectangle([(0, 0), (width-1, height-1)], outline=border_color, width=2)
    
    # Add center text
    if text:
        # Simple text without font
        try:
            from PIL import ImageFont
            font = ImageFont.load_default()
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            x = (width - text_width) // 2
            y = (height - text_height) // 2
            draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
        except:
            pass  # Skip text if font unavailable
    
    filepath = os.path.join(assets_dir, filename)
    img.save(filepath, 'PNG')
    return filepath

def main():
    assets_dir = "assets"
    print("🎨 Generating PNG placeholder assets...\n")
    
    # Asset definitions: (filename, width, height, color_rgb, label)
    assets = [
        ("player.png", 64, 128, (0, 150, 255), "PLAYER"),           # Blue player
        ("enemy.png", 64, 128, (255, 50, 50), "ENEMY"),             # Red enemy
        ("background.png", 1000, 600, (200, 200, 200), "BG"),       # Gray background
        ("poster.png", 80, 50, (255, 200, 0), "POSTER"),            # Yellow poster
        ("chalkboard.png", 200, 90, (50, 100, 50), "BOARD"),        # Green chalkboard
        ("desk.png", 70, 30, (139, 69, 19), "DESK"),                # Brown desk
        ("teacher_desk.png", 90, 40, (139, 69, 19), "T_DESK"),      # Brown teacher desk
    ]
    
    created = 0
    for filename, width, height, color, text in assets:
        try:
            filepath = create_placeholder_asset(filename, width, height, color, text, assets_dir)
            size_kb = os.path.getsize(filepath) / 1024
            print(f"✅ {filename:20s} ({width}x{height}) - {size_kb:.1f} KB")
            created += 1
        except Exception as e:
            print(f"❌ {filename}: {e}")
    
    print(f"\n📊 Created {created}/{len(assets)} assets")
    
    # Verify all assets exist
    print("\n🔍 Verifying assets...\n")
    for filename, _, _, _, _ in assets:
        filepath = os.path.join(assets_dir, filename)
        if os.path.exists(filepath):
            size_kb = os.path.getsize(filepath) / 1024
            print(f"✅ {filepath} - {size_kb:.1f} KB")
        else:
            print(f"❌ {filepath} - MISSING")
    
    return 0 if created == len(assets) else 1

if __name__ == "__main__":
    sys.exit(main())
