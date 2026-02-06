# 🏗️ Game Architecture Guide

## Overview

The game now uses a professional **DrawLayer** system for organizing scene objects with proper depth sorting and visual layering. This allows characters to walk "behind" desks and creates a realistic depth effect.

## Layer System (4 Layers)

```
Layer 0: Background
├── background.png (1000x600) - Main classroom environment
│
Layer 1: Static Decorations
├── chalkboard.png (200x90) - Center-top position
├── poster.png (80x50) - 4 instances on walls
│
Layer 2: Interactive Objects + Characters (DEPTH-SORTED)
├── student_desk.png (70x30) - 10 instances in grid formation
├── teacher_desk.png (90x40) - Boundary marker near chalkboard
├── player.png (64x128) - Player character
├── enemy.png (64x128) - AI opponent
│   └── Sorted by rect.bottom (y-position) for depth effect
│
Layer 3: UI (Always on top)
├── HP bars
├── Round scores
├── Menu screens
└── Winner announcements
```

## Class Hierarchy

### DrawableObject (Base Class)
```python
class DrawableObject:
    def __init__(self, x: float, y: float, layer: int = 2)
    def draw(self, surface: pygame.Surface)  # Abstract
    def get_depth(self) -> float  # Returns rect.bottom for sorting
```

**Purpose**: Base class for all renderable game objects
**Key Feature**: `get_depth()` returns `rect.bottom` for depth sorting

### Desk (Interactive Object)
```python
class Desk(DrawableObject):
    def __init__(self, x: float, y: float, image: pygame.Surface = None)
```

**Features**:
- Collision detection (characters can walk on top, stand behind)
- Depth sorting via `get_depth()`
- Fallback to brown rectangle if asset missing
- Layer 2 (participates in depth sorting with characters)

### StaticDecoration (Environmental Objects)
```python
class StaticDecoration(DrawableObject):
    def __init__(self, x: float, y: float, image: pygame.Surface = None, width: int = 80, height: int = 50)
```

**Features**:
- No collision (purely visual)
- Layer 1 (always renders before characters)
- Used for posters and chalkboard
- Fallback to dark gray rectangle

### Fighter → Player / AI (Characters)
```python
class Fighter(DrawableObject):
    def get_depth(self) -> float  # Returns rect.bottom
```

**Features**:
- Inherits from DrawableObject
- Layer 2 (participates in depth sorting)
- Walking behind desks creates realistic depth effect

## Scene Mapping

### Asset → Class Mapping
| Asset File        | Class            | Dimensions | Purpose                  |
|-------------------|------------------|------------|--------------------------|
| background.png    | Background       | 1000x600   | Main classroom scene     |
| chalkboard.png    | StaticDecoration | 200x90     | Teacher's chalkboard     |
| poster.png        | StaticDecoration | 80x50      | Wall decorations (4x)    |
| student_desk.png  | Desk             | 70x30      | Interactive furniture    |
| teacher_desk.png  | Desk             | 90x40      | Boundary marker          |
| player.png        | Player           | 64x128     | Player character         |
| enemy.png         | AI               | 64x128     | AI opponent              |

### Object Placement

**Chalkboard**: 
- Position: (WIDTH - 260, 60)
- Layer: 1 (static)

**Posters** (4 instances):
- Positions: (60, 40), (240, 40), (420, 40), (600, 40)
- Layer: 1 (static)

**Student Desks** (10 instances):
```python
Grid formation:
Row 1: (120, 430), (260, 430), (400, 430), (540, 430), (680, 430)
Row 2: (180, 480), (320, 480), (460, 480), (600, 480), (740, 480)
```
- Layer: 2 (depth-sorted)
- Collision enabled (characters can stand on top)

**Teacher's Desk**:
- Position: (40, FLOOR_Y - 140)
- Layer: 2 (depth-sorted)
- Acts as boundary marker

## Rendering Pipeline

### 1. Layer 0 (Background)
```python
background.draw(screen)
```
- Renders first (bottom-most)
- Full-screen 1000x600 image or gray fallback

### 2. Layer 1 (Static Decorations)
```python
chalkboard.draw(screen)
for poster in posters:
    poster.draw(screen)
```
- No sorting needed (no occlusion between decorations)
- Renders before all Layer 2 objects

### 3. Layer 2 (Depth-Sorted)
```python
layer2_objects = [teacher_desk, *desks, player, ai]
layer2_objects.sort(key=lambda obj: obj.get_depth())
for obj in layer2_objects:
    obj.draw(screen)
```
- **Critical**: Objects sorted by `rect.bottom` (y-position)
- Creates depth effect: objects further up appear "behind" lower objects
- Characters with lower y-coordinate render first (appear behind)

### 4. Layer 3 (UI)
```python
draw_hp_bar(screen, player, 20, 20, font)
draw_hp_bar(screen, ai, WIDTH - 220, 20, font)
draw_menu() / draw_round_winner_screen() / draw_game_over()
```
- Always renders last (always on top)
- No depth sorting needed

## Depth Sorting Logic

```python
def get_depth(self) -> float:
    return self.rect.bottom  # Y-position of bottom edge
```

**How it works**:
- Objects with **smaller** `rect.bottom` render **first** (appear behind)
- Objects with **larger** `rect.bottom` render **last** (appear in front)
- Characters walking "down" increase `rect.bottom` → render after desks → appear in front
- Characters walking "up" decrease `rect.bottom` → render before desks → appear behind

**Example**:
```
Character at y=400: rect.bottom = 528 (400 + 128)
Desk at y=430: rect.bottom = 460 (430 + 30)

460 < 528, so desk renders BEFORE character
Result: Character appears IN FRONT of desk ✓

Character walks up to y=390: rect.bottom = 518
518 > 460, so desk renders AFTER character
Result: Character appears BEHIND desk ✓
```

## macOS Path Compatibility

All asset loading uses `os.path.join()`:
```python
ASSET_DIR = os.path.join(os.path.dirname(__file__), "assets")
background_img = load_image("background.png", (WIDTH, HEIGHT))

def load_image(filename, scale_to=None):
    path = os.path.join(ASSET_DIR, filename)  # ← macOS compatible
    # ...
```

**Why**: Handles forward slashes (Unix) and backslashes (Windows) automatically

## Performance Optimization

### Single-Load Scaling
```python
# ✅ CORRECT: Scale ONCE at startup
background_img = load_image("background.png", (WIDTH, HEIGHT))

# ❌ WRONG: Scale every frame (lag)
# pygame.transform.scale(background, (WIDTH, HEIGHT))  # Don't do this in loop
```

### Alpha Transparency
```python
image.convert_alpha()  # Enables smooth transparency
```
- Applied once during load
- Supports PNG transparency for character sprites

## Fallback System

All assets gracefully degrade to colored shapes if missing:
```python
if self.image:
    surface.blit(self.image, self.rect)
else:
    pygame.draw.rect(surface, BROWN, self.rect)  # Fallback
```

**Fallback Colors**:
- Background: Gray (sky) + Dark Gray (floor)
- Desks: Brown
- Decorations: Dark Gray
- Player: Blue
- AI: Red

## Collision Detection

### Ground Collision
```python
if self.rect.bottom >= FLOOR_Y:
    self.rect.bottom = FLOOR_Y
    self.vel_y = 0
    self.is_jumping = False
```

### Desk Collision
```python
for desk in desks:
    if self.rect.colliderect(desk.rect) and self.vel_y >= 0:
        self.rect.bottom = desk.rect.top
        self.vel_y = 0
        self.is_jumping = False
```

**Effect**: Characters can jump onto desks and stand on top

## Testing Depth Sorting

To verify depth sorting works:
1. Run game: `python3 pygame_fighting_game.py`
2. Move player behind a desk (walk upward with W)
3. **Expected**: Player sprite should render BEHIND the desk
4. Move player in front of desk (walk downward with S)
5. **Expected**: Player sprite should render IN FRONT of the desk

## Asset Customization

See [ITCH_IO_ASSET_GUIDE.txt](ITCH_IO_ASSET_GUIDE.txt) for:
- Where to find free pixel art assets
- Recommended dimensions and DPI settings
- How to resize/convert assets
- Automated setup scripts

## Troubleshooting

**Problem**: Characters appear always in front or always behind desks
**Solution**: Check `get_depth()` returns `rect.bottom` correctly

**Problem**: Desks not rendering
**Solution**: Verify asset path: `assets/student_desk.png` exists

**Problem**: Lag during gameplay
**Solution**: Ensure images scaled only ONCE at load time, not in game loop

**Problem**: Transparent backgrounds have black/white boxes
**Solution**: Ensure `convert_alpha()` called, not `convert()`

---

**Last Updated**: Scene architecture with DrawLayer system
**Compatibility**: macOS (tested), Windows/Linux (untested but should work)
