#!/bin/bash
# Quick Asset Setup Helper for Classroom Fight Game
# This script helps you organize and validate game assets

echo "🎮 Classroom Fight - Asset Setup Helper"
echo "========================================"
echo ""

# Check if we're in the right directory
if [ ! -f "pygame_fighting_game.py" ]; then
    echo "❌ Error: pygame_fighting_game.py not found in current directory"
    echo "Please run this script from the game directory:"
    echo "  cd ~/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources"
    exit 1
fi

echo "✅ Found game file: pygame_fighting_game.py"
echo ""

# Create assets directory if it doesn't exist
if [ ! -d "assets" ]; then
    echo "📁 Creating assets/ directory..."
    mkdir -p assets
    echo "✅ Created assets/ folder"
else
    echo "✅ assets/ directory already exists"
fi

echo ""
echo "📋 Asset Status:"
echo "=================="

# Define required assets
ASSETS=("background.png" "player.png" "enemy.png" "desk.png" "poster.png" "chalkboard.png" "teacher_desk.png")

for asset in "${ASSETS[@]}"; do
    if [ -f "assets/$asset" ]; then
        echo "✅ $asset"
    else
        # Check if asset exists in Downloads
        if [ -f "$HOME/Downloads/$asset" ]; then
            echo "⚠️  $asset (found in ~/Downloads, not in assets/)"
        else
            echo "❌ $asset (missing)"
        fi
    fi
done

echo ""
echo "📁 Quick Copy Instructions:"
echo "=============================="
echo ""
echo "Option 1: Copy all PNGs from Downloads"
echo "  cp ~/Downloads/*.png ./assets/"
echo ""
echo "Option 2: Copy specific files"
echo "  cp ~/Downloads/background.png ./assets/"
echo "  cp ~/Downloads/player.png ./assets/"
echo ""
echo "Option 3: Use the Asset Manager"
echo "  python3 asset_manager_enhanced.py"
echo ""

# Run validation
echo ""
echo "🔍 Running asset validation..."
echo "================================"
python3 asset_manager_enhanced.py 2>/dev/null | head -30

echo ""
echo "✅ Setup helper complete!"
echo ""
echo "To play the game:"
echo "  python3 pygame_fighting_game.py"
