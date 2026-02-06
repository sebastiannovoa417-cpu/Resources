Pixel Art Asset Guide for Classroom Fight Game

REQUIRED IMAGE FILES:
Place these files in the assets/ folder using the EXACT filenames:

1. background.png       - Classroom floor environment
                         - Will be scaled to 1000x600 at startup (no runtime scaling)
                         - Recommended source size: 1000x600 or larger

2. player.png          - Humanoid student character sprite
                         - Will be scaled to 64x128 at startup (no runtime scaling)
                         - MUST have transparent background (PNG format)
                         - Recommended source size: 64x128 or 128x256

3. enemy.png           - AI opponent character sprite
                         - Will be scaled to 64x128 at startup (no runtime scaling)
                         - MUST have transparent background (PNG format)
                         - Recommended source size: 64x128 or 128x256

4. poster.png          - WW2 poster wall decoration (optional)
5. chalkboard.png      - Classroom chalkboard (optional)
6. student_desk.png    - Student desk, 10 total (optional)
7. teacher_desk.png    - Teacher's desk (optional)

TECHNICAL SPECIFICATIONS:

✅ Path Safety:
   - Code uses import os and os.path.join() for macOS compatibility
   - Works on any macOS version (10.13+)

✅ Asset Loading:
   - Uses pygame.image.load().convert_alpha() for hardware-accelerated transparency
   - All scaling done ONCE at startup (not in game loop) for optimal performance

✅ Dynamic Scaling:
   - background.png scaled to exactly 1000x600 at load time
   - player.png and enemy.png scaled to 64x128 humanoid dimensions at load time
   - No per-frame scaling = zero lag during gameplay

✅ Hitbox Alignment:
   - Character rect set to 64x128, matching scaled sprite dimensions
   - Collision detection and combat remain accurate

✅ Robust Error Handling:
   - If any image file is missing, code prints a warning message
   - Game automatically falls back to colored rectangles
   - Game continues to run—no crashes

FALLBACK BEHAVIOR:
If a file is missing, you'll see:
   ⚠️  WARNING: Asset not found: /path/to/file.png
   Game will use colored rectangles as fallback.

Then the game uses:
   - Colored rectangles for missing characters
   - Brown rectangles for missing desks
   - Gray/Green rectangles for missing environment
   - Gameplay is fully functional with these fallbacks

FREE ASSET SOURCES:
- Itch.io: Search "free pixel art classroom", "pixel character sprite"
- OpenGameArt: Search "classroom tileset", "humanoid character"
- LPC (Liberated Pixel Cup): Great for humanoid 64x128 sprites

CREATING YOUR OWN:
- Use Aseprite, Piskel, or GIMP
- Export as PNG to preserve transparency
- For characters, 64x128 pixels is ideal (matches scaled size)


