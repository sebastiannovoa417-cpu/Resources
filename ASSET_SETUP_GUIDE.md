# Game Setup & Asset Management Guide

## 🎮 New Features Implemented

### 1. **Combat Balance - "Sebastian Balance"** ⚔️
- **Player Damage**: 15 HP per hit (strong)
- **AI Damage**: 5 HP per hit (weaker)
- **Result**: Player has significant advantage, easier to win rounds
- **Code**: Automatically applies in `handle_attacks()` function

### 2. **Enhanced Asset Manager** 🖼️
Smart system that handles asset discovery and validation:
- ✅ **Automatic PNG Validation** - Checks format integrity
- ✅ **Smart Discovery** - Searches ~/Downloads, ~/Desktop, ~/Pictures, ~/Documents
- ✅ **Auto-Conversion** - Converts JPG→PNG automatically
- ✅ **Dimension Checking** - Verifies correct image sizes (±10% tolerance)
- ✅ **Auto-Resize** - Resizes oversized images to correct dimensions
- ✅ **Error Recovery** - Helpful error messages with suggested locations
- ✅ **No Security Bypasses** - Uses standard urllib, no firewall manipulation

### 3. **Error Logging & User Guidance** 📋
- Game startup shows which assets are missing
- Detailed suggestions for where to place asset files
- Asset names and required dimensions clearly listed
- Interactive setup prompt guides manual placement

---

## 📁 Asset Setup Instructions

### Quick Start (Easiest Method)

1. **Gather your game assets** (PNG format recommended):
   - 1000×600px background image
   - 64×128px player character sprite
   - 64×128px enemy character sprite
   - 70×30px desk/furniture sprite
   - 80×50px poster image
   - 200×90px chalkboard image
   - 90×40px teacher's desk image

2. **Name them exactly as follows** and place in one location:
   ```
   background.png
   player.png
   enemy.png
   desk.png
   poster.png
   chalkboard.png
   teacher_desk.png
   ```

3. **Choose any of these locations**:
   - `~/Downloads/` (easiest if you downloaded images)
   - `~/Desktop/`
   - `~/Pictures/`
   - `./assets/` (same folder as the game)
   - Any custom folder

4. **Run the asset validator**:
   ```bash
   python3 asset_manager_enhanced.py
   ```
   - Shows which assets are valid
   - Offers to help fix missing/wrong-sized assets
   - Auto-converts JPG → PNG if needed

5. **Run the game**:
   ```bash
   python3 pygame_fighting_game.py
   ```
   - Game will display any missing assets on startup
   - Game still runs with fallback colored rectangles if assets missing

---

## 🎨 Asset Format Details

### Supported Formats
- **PNG** ✅ (recommended, preserves transparency)
- **JPG/JPEG** ✅ (auto-converts to PNG)
- **BMP** ✅ (auto-converts to PNG)
- **GIF** ❌ (not supported, will fail)

### Dimension Requirements
| Asset | Size | Notes |
|-------|------|-------|
| background.png | 1000×600px | Game screen background |
| player.png | 64×128px | Player character sprite |
| enemy.png | 64×128px | AI opponent sprite |
| desk.png | 70×30px | Furniture in classroom |
| poster.png | 80×50px | Wall decorations (4 used) |
| chalkboard.png | 200×90px | Classroom chalkboard |
| teacher_desk.png | 90×40px | Teacher's desk prop |

**Note**: ±10% dimension tolerance (e.g., 63-72px width for 70px target). Asset manager auto-resizes if slightly off.

---

## 🔍 How Asset Discovery Works

When you run the game:

1. **First Priority**: Check `./assets/` folder in game directory
2. **Second Priority**: Search these folders:
   - ~/Downloads/
   - ~/Desktop/
   - ~/Pictures/
   - ~/Documents/
   - Game directory
3. **Validation**: Check each file is valid PNG
4. **Dimensions**: Verify correct size (auto-resize if needed)
5. **Fallback**: Use colored rectangles if any asset missing

---

## 🛠️ Troubleshooting

### "Asset not found: background.png"
**Solution**: 
- Make sure you named the file exactly `background.png`
- Place it in ~/Downloads/ or ./assets/
- Run the asset validator to check status

### "Invalid PNG" or dimension errors
**Solution**:
- Make sure the file is actually a PNG (not just renamed)
- If it's a JPG, delete it and place the JPG in the folder instead
- Run the asset validator - it will auto-convert

### Game runs but shows colored rectangles instead of images
**Solution**:
- Some assets are missing
- Check the console output at game startup
- Follow the suggested file locations
- Re-run the asset validator

### File was converted but still shows error
**Solution**:
- The auto-conversion or resize might have failed
- Try manually converting the image using an image editor
- Ensure exact dimensions: width×height in pixels

---

## 🎮 Testing with Assets

Once assets are set up:

1. **Launch the game**: `python3 pygame_fighting_game.py`
2. **Menu**: Click "Start New Game"
3. **Combat** (with new balance):
   - **Your attacks**: 15 damage each
   - **AI attacks**: 5 damage each
   - **Result**: You have 3x damage advantage!
4. **Win conditions**:
   - Win 3 rounds to become Champion
   - Easier with the Sebastian Balance

---

## 📊 Combat Balance Changes

### Old Balance (Before)
- Player: 15 damage
- AI: 15 damage
- Result: Evenly matched

### New Balance (After - "Sebastian Balance")
- Player: 15 damage
- AI: 5 damage
- Result: Player 3x stronger ⚡

### Why This Balance?
- Single-player experience favors the human player
- AI still provides challenge but feels fair
- Encourages progressing through all 3 rounds
- Better for testing/demonstration

---

## 🔧 Advanced: Manual Asset Placement

### Using macOS Finder (Easiest)
1. Open Finder
2. Go to Downloads (or your image folder)
3. Drag images to: `~/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/assets/`
4. Run `python3 asset_manager_enhanced.py` to validate

### Using Terminal
```bash
# Copy assets to game folder
cp ~/Downloads/player.png ~/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/assets/

# Or, create assets folder and copy all
mkdir -p ~/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/assets/
cp ~/Downloads/*.png ~/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/assets/
```

---

## 📝 File Locations Summary

**Game File**: 
```
~/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/pygame_fighting_game.py
```

**Asset Manager**:
```
~/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/asset_manager_enhanced.py
```

**Assets Folder**:
```
~/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/assets/
```

**Search Locations** (in order):
```
1. ~/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/assets/
2. ~/Downloads/
3. ~/Desktop/
4. ~/Pictures/
5. ~/Documents/
6. Current game directory
```

---

## ✅ Verification Checklist

Before reporting issues:

- [ ] All 7 PNG files have correct names (exact case)
- [ ] Images are in one of the search locations above
- [ ] Ran `python3 asset_manager_enhanced.py` and saw ✅ marks
- [ ] Game starts with `python3 pygame_fighting_game.py`
- [ ] Startup shows asset validation messages

---

## 🎯 Summary

**What's New**:
1. ✅ Combat balance: Player 15 dmg, AI 5 dmg (3x advantage)
2. ✅ Smart asset discovery (searches common folders)
3. ✅ Automatic PNG validation (checks format & size)
4. ✅ Auto-conversion (JPG → PNG)
5. ✅ Helpful error messages (no silent failures)
6. ✅ Safe & secure (no firewall bypasses needed)

**How to Use**:
1. Place PNG files in ~/Downloads/ or ./assets/
2. Run `asset_manager_enhanced.py` to validate
3. Run `pygame_fighting_game.py` to play
4. Enjoy the "Sebastian Balance" advantage! ⚡
