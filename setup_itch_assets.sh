#!/bin/bash
# CLASSROOM FIGHT - ITCH.IO ASSET DOWNLOADER & RESIZER
# This script helps you quickly prepare free pixel art from Itch.io
# Requirements: brew install imagemagick wget

set -euo pipefail

ASSETS_DIR="/Users/Sebastian/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/assets"

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  CLASSROOM FIGHT - ITCH.IO ASSET HELPER                       ║"
echo "║  Download & Resize Free Pixel Art Automatically               ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check if ImageMagick is installed
if ! command -v convert &> /dev/null; then
    echo "❌ ImageMagick not found. Installing..."
    brew install imagemagick
fi

echo "📁 Assets directory: $ASSETS_DIR"
echo ""

# Function to resize and convert image
resize_image() {
    local input_file=$1
    local output_file=$2
    local target_width=$3
    local target_height=$4
    
    if [ ! -f "$input_file" ]; then
        echo "  ❌ File not found: $input_file"
        return 1
    fi
    
    echo "  Converting: $input_file → $output_file ($target_width×$target_height)"
    convert "$input_file" -resize "${target_width}x${target_height}!" "$output_file"
    
    if [ -f "$output_file" ]; then
        local size=$(du -h "$output_file" | cut -f1)
        echo "  ✅ Created: $output_file ($size)"
        return 0
    else
        echo "  ❌ Failed to create: $output_file"
        return 1
    fi
}

# Function to add transparency to image
add_transparency() {
    local input_file=$1
    local output_file=$2
    
    if [ ! -f "$input_file" ]; then
        echo "  ❌ File not found: $input_file"
        return 1
    fi
    
    echo "  Adding transparency: $input_file → $output_file"
    # Replace white background with transparent
    convert "$input_file" -transparent white "$output_file" 2>/dev/null || {
        # If white transparent doesn't work, just convert to PNG with alpha
        convert "$input_file" -alpha on "$output_file"
    }
    
    if [ -f "$output_file" ]; then
        echo "  ✅ Added transparency: $output_file"
        return 0
    else
        echo "  ❌ Failed: $output_file"
        return 1
    fi
}

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "OPTION 1: I have images on my Mac—let me resize them"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "If you've already downloaded PNG files from Itch.io and have them"
echo "on your Mac, provide the paths below and this script will resize them."
echo ""
echo "Usage Example:"
echo "  ./resize_assets.sh /path/to/my_bg.png /path/to/my_player.png etc"
echo ""

# If arguments provided, process them
if [ $# -gt 0 ]; then
    echo "Processing provided images..."
    
    # Map arguments to expected filenames
    # Usage: ./resize_assets.sh background_source player_source enemy_source poster_source chalkboard_source student_desk_source teacher_desk_source
    
    case $# in
        7)
            # All 7 assets provided
            resize_image "$1" "$ASSETS_DIR/background.png" 1000 600
            add_transparency "$2" "$ASSETS_DIR/player.png"
            resize_image "$ASSETS_DIR/player.png" "$ASSETS_DIR/player.png" 64 128
            add_transparency "$3" "$ASSETS_DIR/enemy.png"
            resize_image "$ASSETS_DIR/enemy.png" "$ASSETS_DIR/enemy.png" 64 128
            resize_image "$4" "$ASSETS_DIR/poster.png" 80 50
            resize_image "$5" "$ASSETS_DIR/chalkboard.png" 200 90
            resize_image "$6" "$ASSETS_DIR/student_desk.png" 70 30
            resize_image "$7" "$ASSETS_DIR/teacher_desk.png" 90 40
            ;;
        *)
            echo "Usage: $0 <background> <player> <enemy> <poster> <chalkboard> <desk> <teacher_desk>"
            echo "Example:"
            echo "  $0 ~/Downloads/classroom.png ~/Downloads/student.png ~/Downloads/bully.png ~/Downloads/poster.png ~/Downloads/board.png ~/Downloads/desk.png ~/Downloads/teacher_desk.png"
            exit 1
            ;;
    esac
    
    echo ""
    echo "✅ All assets resized! Run the game:"
    echo "   cd /Users/Sebastian/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources"
    echo "   python3 pygame_fighting_game.py"
    exit 0
fi

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "OPTION 2: Download free assets directly from web"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "Popular FREE sources on Itch.io:"
echo ""
echo "1. LPC (Liberated Pixel Cup) Characters"
echo "   URL: https://itch.io/game-assets/tag-lpc"
echo "   Search: 'LPC character' OR 'free pixel character'"
echo "   Download any male/female humanoid sprite (64×128 or 128×256)"
echo ""
echo "2. Classroom/School Tilesets"
echo "   URL: https://itch.io/game-assets/tag-classroom"
echo "   Search: 'classroom tileset' OR 'school environment'"
echo "   Download background PNG"
echo ""
echo "3. Furniture/Decorations"
echo "   URL: https://itch.io/game-assets/tag-furniture"
echo "   Search: 'desk sprite' OR 'classroom furniture'"
echo ""
echo "4. Complete Game Asset Packs"
echo "   Look for: 'Free Classroom Pack', 'School Game Assets', etc"
echo "   Most have multiple assets in one download"
echo ""

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "QUICK START: Recommended Assets to Download"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "STEP 1: Go to https://itch.io/game-assets/tag-lpc"
echo "  Download: 'LPC Character Generator' or any 'Free Character Pack'"
echo "  Extract a male student sprite (any color) → save as temp_player.png"
echo "  Extract a female/different sprite → save as temp_enemy.png"
echo ""
echo "STEP 2: Go to https://itch.io/game-assets/tag-classroom"
echo "  Download: 'Classroom Tileset' OR 'School Background Pack'"
echo "  Extract the background image → save as temp_background.png"
echo ""
echo "STEP 3: Use this script to resize:"
echo "  $0 ~/Downloads/temp_background.png ~/Downloads/temp_player.png ~/Downloads/temp_enemy.png"
echo ""
echo "STEP 4: Run the game with real pixel art!"
echo ""

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "MANUAL RESIZE EXAMPLES (If you prefer)"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "Resize background:"
echo "  convert ~/Downloads/classroom.png -resize 1000x600! $ASSETS_DIR/background.png"
echo ""
echo "Resize player + add transparency:"
echo "  convert ~/Downloads/student.png -transparent white ~/temp.png"
echo "  convert ~/temp.png -resize 64x128! $ASSETS_DIR/player.png"
echo ""
echo "Resize all at once (Linux/Mac):"
echo "  for img in *.png; do convert \"\$img\" -resize 64x128! \"resized_\$img\"; done"
echo ""

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "NEXT STEPS"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "1. Download your favorite free pixel art from Itch.io"
echo "2. Save files to ~/Downloads/ or any folder"
echo "3. Run this script with your file paths"
echo "4. Game will auto-load the resized assets"
echo ""
echo "HAVE IMAGES READY? Run:"
echo "  $0 /path/to/background.png /path/to/player.png /path/to/enemy.png /path/to/poster.png /path/to/chalkboard.png /path/to/desk.png /path/to/teacher_desk.png"
echo ""
