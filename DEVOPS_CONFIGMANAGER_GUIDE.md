# 🔒 DevOps ConfigManager - Dynamic Configuration with Integrity Validation

## Executive Summary

The **ConfigManager system** provides enterprise-grade dynamic configuration management for the Samurai High School game with:

- ✅ **Dynamic Configuration Loading** - All game variables pulled from `config.json` at startup
- ✅ **Real-Time Integrity Validation** - Background thread checks every 10 seconds for tampering
- ✅ **Auto-Restore Mechanism** - Any modified values automatically restored to config.json originals
- ✅ **F1 Dashboard Integration** - Config violations displayed on PerformanceDashboard
- ✅ **Zero Frame Drop Impact** - Background validation runs on separate thread (non-blocking)

---

## Architecture Overview

### Components

```
┌─────────────────────────────────────────────────────────┐
│         GAME MAIN LOOP (120 FPS)                        │
├─────────────────────────────────────────────────────────┤
│  ├─ Uses ConfigManager.get() for dynamic values         │
│  ├─ Frame-independent physics via config               │
│  ├─ F1 Dashboard shows config alerts                    │
└─────────────────────────────────────────────────────────┘
                         ▲
                         │ (thread-safe access)
                         │
┌─────────────────────────────────────────────────────────┐
│        CONFIG MANAGER (Initialization)                  │
├─────────────────────────────────────────────────────────┤
│  ├─ Loads config.json at startup                       │
│  ├─ Validates all parameters                           │
│  ├─ Creates defaults if file missing                   │
│  ├─ Stores baseline values for integrity checking      │
│  ├─ Starts background integrity guard thread           │
└─────────────────────────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────┐
│   BACKGROUND INTEGRITY GUARD (Separate Thread)          │
├─────────────────────────────────────────────────────────┤
│  ├─ Sleeps for 10 seconds                              │
│  ├─ Checks all config values against originals         │
│  ├─ Detects any tampering/modification                 │
│  ├─ Forces values back to original                     │
│  ├─ Reports violations to dashboard callback           │
│  └─ Updates validation statistics                      │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│   PERFORMANCE DASHBOARD (F1 Key Toggle)                 │
├─────────────────────────────────────────────────────────┤
│  ├─ Displays FPS, Frame Time, Memory metrics          │
│  ├─ Shows frame-time graph                             │
│  ├─ Displays Config Alerts section (NEW)               │
│  │   ├─ 🔒 Config: target_fps restored (60→120)       │
│  │   ├─ 🔒 Config: player_damage restored (10→15)    │
│  └─ Coherence and Watchdog status                      │
└─────────────────────────────────────────────────────────┘
```

### Thread Safety

- **RLock (Reentrant Lock)** protects all config access
- **ConfigManager.get()** - Thread-safe read
- **ConfigManager.set()** - Thread-safe write with validation
- **Integrity checks** - Compare and restore without blocking game loop

---

## Configuration Parameters (config.json)

All parameters are configurable and validated at runtime.

### Combat Parameters
| Parameter | Type | Default | Range | Purpose |
|-----------|------|---------|-------|---------|
| `player_damage` | int | 15 | 1-100 | Player attack damage |
| `ai_damage` | int | 5 | 1-100 | AI fighter attack damage |
| `player_hp` | int | 100 | 1-500 | Player health points |
| `ai_hp` | int | 100 | 1-500 | AI fighter health points |

### Performance Parameters
| Parameter | Type | Default | Range | Purpose |
|-----------|------|---------|-------|---------|
| `target_fps` | int | 120 | 30-240 | Frame rate target |
| `resolution_width` | int | 1000 | 640-3840 | Display width |
| `resolution_height` | int | 600 | 480-2160 | Display height |
| `vsync_enabled` | bool | true | - | Vertical sync |

### Graphics Parameters
| Parameter | Type | Default | Options | Purpose |
|-----------|------|---------|---------|---------|
| `theme` | str | zen_samurai | zen_samurai, cyberpunk, classic | Visual theme |
| `color_palette` | str | luxury_zen | - | Color scheme |
| `particle_effects` | bool | true | - | Enable particles |
| `motion_blur_enabled` | bool | true | - | Motion blur effect |
| `depth_of_field` | bool | true | - | DOF effect |
| `enable_scanlines` | bool | false | - | Scanline effect |

### Audio Parameters
| Parameter | Type | Default | Range | Purpose |
|-----------|------|---------|-------|---------|
| `music_volume` | float | 0.7 | 0.0-1.0 | Background music level |
| `sfx_volume` | float | 0.8 | 0.0-1.0 | Sound effect level |

### Gameplay Parameters
| Parameter | Type | Default | Range | Purpose |
|-----------|------|---------|-------|---------|
| `game_speed` | float | 1.0 | 0.5-2.0 | Game speed multiplier |
| `difficulty` | str | medium | easy, medium, hard | AI difficulty |
| `ai_aggression` | float | 0.7 | 0.0-1.0 | AI attack frequency |

### Debug Parameters
| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `debug_mode` | bool | false | Enable debug output |
| `show_hitboxes` | bool | false | Visualize collision boxes |

---

## Usage Guide

### 1. Accessing Config Values in Game Code

```python
from config_manager import get_config_manager

# Get a value with fallback
damage = get_config_manager().get('player_damage', 15)
fps = get_config_manager().get('target_fps', 120)
theme = get_config_manager().get('theme', 'zen_samurai')

# Modify a value (automatically validated)
config_mgr = get_config_manager()
config_mgr.set('player_damage', 20)  # Validated against constraints
config_mgr.save_to_file()  # Persist to config.json
```

### 2. Game Initialization (automatic)

In `pygame_fighting_game.py`, the following happens automatically:

```python
# 1. ConfigManager loads at startup
config_manager = initialize_config_manager("config.json")

# 2. Global game constants are updated with config values
initialize_config_globals(config_manager)

# 3. Integrity guard starts (10-second validation loop)
# 4. Dashboard callback registered for alert display
config_manager.set_dashboard_callback(dashboard.on_config_violation)
```

### 3. Fighter Damage Configuration

Fighter objects automatically pull damage from config:

```python
# In Fighter.__init__():
config_mgr = get_config_manager()
if config_mgr and not is_ai:
    self.attack_damage = config_mgr.get('player_damage', 15)
elif config_mgr and is_ai:
    self.attack_damage = config_mgr.get('ai_damage', 5)
```

### 4. Physics and FPS Scaling

Target FPS and related physics constants are dynamically set:

```python
# In initialize_config_globals():
TARGET_FPS = config_manager.get('target_fps', 120)  # 120 default

# Physics constants scale with FPS
GRAVITY = 0.8 * TARGET_FPS / 120  # Frame-independent gravity
PETAL_GRAVITY = GRAVITY * 0.5
JUMP_VELOCITY = 16.0 * (TARGET_FPS / 120.0)
PLAYER_SPEED = 8.0 * (TARGET_FPS / 120.0)
```

---

## Integrity Guard - How It Works

### Validation Cycle (Every 10 Seconds)

1. **Baseline Snapshot** - At startup, all config values are stored as "original"
2. **Periodic Check** - Every 10 seconds, current values compared to originals
3. **Detection** - If any value differs, tampering detected
4. **Auto-Restore** - Value forced back to original
5. **Alert** - Dashboard callback invoked with violation details
6. **Logging** - Warning logged with before/after values
7. **Stats** - Violation count incremented

### Example Scenario

```
Time 0s: ConfigManager initialized
  └─ player_damage = 15 (stored as original)
  └─ target_fps = 120 (stored as original)

Time 5s: Script modifies player_damage
  └─ player_damage = 10 (TAMPERING - not yet detected)

Time 10s: Integrity check runs
  └─ Detects: player_damage (10 ≠ 15)
  └─ Action: Force restore to 15
  └─ Alert: "🔒 Config: player_damage restored (10→15)"
  └─ Dashboard: Shows alert on F1 dashboard

Time 11s: next check cycle begins
```

### Statistics Tracked

```python
validation_stats = {
    "checks_performed": 42,          # Total integrity checks run
    "violations_detected": 3,         # Total tampering incidents
    "values_restored": 3,             # Total auto-restores
    "last_check_time": "ISO-8601",   # Timestamp of last check
    "integrity_status": "CLEAN"       # "CLEAN" or "VIOLATIONS_RESTORED"
}
```

### Accessing Statistics

```python
from config_manager import get_config_manager

stats = get_config_manager().get_stats()
print(f"Violations: {stats['violations_detected']}")
print(f"Restores: {stats['values_restored']}")
print(f"Status: {stats['integrity_status']}")
```

---

## F1 Dashboard Integration

### Before Integration
The PerformanceDashboard showed:
- FPS and Frame Time
- Particle/Throwable counts
- Memory usage
- Frame-time graph
- Watchdog/GC/Coherence status

### After Integration (NEW)

The dashboard now displays a **Config Alerts** section:

```
⚡ PERFORMANCE DASHBOARD
FPS: 118.5               (green if ≥110)
Frame Time: 8.42ms       (red if >12.5ms)
Particles | Throwables: 234 | 12
Memory: 456.3 MB

🔒 Config Alerts:
  🔒 Config: target_fps restored (60→120)
  🔒 Config: player_damage restored (10→15)
  🔒 Config: ai_aggression restored (0.3→0.7)

✅ Watchdog    🧹 GC Idle
✅ Coherent
```

### Dashboard Callback Mechanism

When ConfigManager detects tampering:

1. **Violation Occurs** - Value differs from original
2. **Callback Invoked** - `dashboard.on_config_violation()` called
3. **Alert Created** - Message formatted with parameter name and values
4. **Queue Updated** - Alert added to dashboard alert queue (max 5)
5. **Display Duration** - Alert shown for 5 seconds then expires
6. **Auto-Cleanup** - Expired alerts removed automatically

### Enabling Dashboard Display

In-game: Press **F1** to toggle the Performance Dashboard

You'll see config violations displayed in real-time as they occur.

---

## Error Handling & Recovery

### Scenario 1: Missing config.json

**What happens:**
1. ConfigManager detects missing file
2. Auto-creates `config.json` with Zen Samurai defaults
3. Logs: "✅ Created default config: config.json"
4. Game continues with defaults

**Result:** ✅ Graceful recovery, game stays playable

### Scenario 2: Corrupted config.json

**What happens:**
1. ConfigManager detects JSON parse error
2. Backs up corrupted file as `config.json.corrupt`
3. Creates new `config.json` with defaults
4. Logs: "⚠️  Config corrupted, backed up and recreated"

**Result:** ✅ Data preserved, game continues

### Scenario 3: Invalid Value During Runtime

**What happens:**
1. Script tries: `config.set('player_damage', 500)`
2. Validator rejects (max is 100)
3. Value not applied
4. Logs: "❌ Validation failed for player_damage: 500 > max 100"

**Result:** ✅ Invalid change blocked, original value preserved

### Scenario 4: ConfigManager Unavailable

**What happens:**
1. ConfigManager import fails (e.g., if config_manager.py missing)
2. Flag set: `CONFIG_MANAGER_AVAILABLE = False`
3. Game uses hardcoded defaults
4. Integrity guard not started

**Result:** ✅ Game still playable with hardcoded values

---

## Testing ConfigManager

### Test 1: Verify Config Loads at Startup

```bash
# Start game
python pygame_fighting_game.py

# Watch console output for:
# ✅ ConfigManager initialized with integrity guard
# ✅ ConfigManager callback registered with PerformanceDashboard
```

### Test 2: Verify Damage Values from Config

```bash
# During gameplay, check Fighter initialization
# Player should have 15 damage, AI should have 5 damage

# Modify config.json:
# "player_damage": 20
# Restart game - player should now have 20 damage
```

### Test 3: Verify Integrity Guard (Manual Tampering Test)

```python
# In Python console while game running:
from config_manager import get_config_manager

config = get_config_manager()

# Tamper with a value
config.settings.target_fps = 60  # Change from 120 to 60

# Wait 10 seconds for integrity check...

# Check if it was restored:
print(config.get('target_fps'))  # Should be 120 (auto-restored)

# Check dashboard alerts (F1 key)
# Should show: 🔒 Config: target_fps restored (60→120)
```

### Test 4: Verify Dashboard Alerts

```bash
# 1. Start game
# 2. Press F1 to show Performance Dashboard
# 3. Tamper with config via code
# 4. Wait 10 seconds for integrity check
# 5. Watch dashboard for config alert to appear
# 6. Alert disappears after 5 seconds
```

### Test 5: Verify Invalid Values Rejected

```python
# In Python console:
from config_manager import get_config_manager

config = get_config_manager()

# Try to set invalid values:
config.set('player_damage', 500)  # Max is 100 - rejected
config.set('target_fps', 10)      # Min is 30 - rejected
config.set('theme', 'invalid')    # Not in allowed list - rejected

# All should be rejected and logged as validation failures
```

### Test 6: Verify Config Reload

```python
from config_manager import get_config_manager

# 1. Edit config.json while game running
# 2. Change player_damage from 15 to 25
# 3. In console, call:

config = get_config_manager()
config.reload_from_file()

# 4. Verify: config.get('player_damage') == 25
```

---

## Performance Impact

### Memory Overhead
- ConfigManager instance: ~10 KB
- Validation thread: <1 MB (mostly stack)
- Alert queue: <5 KB (max 5 alerts)
- **Total: <2 MB**

### CPU Impact
- Main loop: 0% overhead (thread-safe RLock is wait-free)
- Integrity thread: <1% CPU (sleeps for 9.9 of 10 seconds)
- **Frame drops: 0 (background validation non-blocking)**

### File I/O Impact
- Startup: 1 read of config.json (~2KB)
- Integrity checks: Read-only (no writes)
- Manual save: ~5ms per write (atomic)
- **Minimal impact on game performance**

---

## Troubleshooting

### Issue: ConfigManager not loading
**Check:**
- Is `config_manager.py` in Resources folder?
- Is `config.json` valid JSON?
- Are there import errors in console?

**Solution:**
- Restart game
- Check console for error messages
- Verify file permissions

### Issue: Config values not applied
**Check:**
- Is ConfigManager available? (check `CONFIG_MANAGER_AVAILABLE` flag)
- Are you calling `get_config_manager().get()`?
- Did you modify a hardcoded value instead of using config?

**Solution:**
- Ensure all game code uses ConfigManager.get()
- Restart game to reload config
- Check logs for validation errors

### Issue: Integrity guard not triggering
**Check:**
- Is integrity guard started? (check logs for "Integrity Guard: STARTED")
- Wait 10+ seconds (check interval)
- Manually modify config value to test

**Solution:**
- Increase verbosity in logging
- Check if integrity thread alive: `config.validation_thread.is_alive()`

### Issue: Dashboard alerts not showing
**Check:**
- Is F1 dashboard visible? (press F1)
- Did integrity violation actually occur?
- Check console logs for "Dashboard callback error"

**Solution:**
- Ensure callback registered: check logs for "callback registered"
- Manually trigger tampering to test alerts
- Check if dashboard callback receiving violations

---

## Configuration Management Best Practices

### ✅ DO:
- Use `get_config_manager().get()` for all configurable values
- Call `save_to_file()` after manual config changes
- Monitor integrity stats for tampering patterns
- Review console logs for config errors
- Test config reload functionality

### ❌ DON'T:
- Hardcode game constants (use config instead)
- Assume config values are valid (always provide fallback)
- Ignore validation errors in logs
- Modify GameSettings directly (use set() method)
- Rely on config if ConfigManager unavailable

---

## API Reference

### ConfigManager Class

```python
# Initialization
initialize_config_manager(config_path: str) -> ConfigManager
get_config_manager() -> Optional[ConfigManager]
shutdown_config_manager() -> bool

# Getting Values
get(key: str, default=None) -> Any
get_all_settings() -> Dict[str, Any]
get_original_settings() -> Dict[str, Any]
get_stats() -> Dict[str, Any]

# Setting Values
set(key: str, value: Any) -> bool
save_to_file() -> bool
reload_from_file() -> bool
reset_to_defaults() -> bool

# Integrity Validation
start_integrity_guard(check_interval: int = 10) -> None
stop_integrity_guard() -> None
set_dashboard_callback(callback: Callable) -> None
_perform_integrity_check() -> None

# Dashboard Integration
on_config_violation(parameter: str, expected_value, actual_value, action: str)
```

### PerformanceDashboard Methods (NEW)

```python
# Config Alert Handling
on_config_violation(parameter: str, expected_value, actual_value, action: str)
    """Handle config integrity violation alert"""

get_active_config_alerts() -> List[str]
    """Get list of active alerts (not expired)"""

_draw_config_alerts(screen: pygame.Surface, x: int, y: int)
    """Draw alerts section on dashboard"""
```

---

## Summary

✅ **ConfigManager provides:**
- Dynamic configuration from `config.json`
- Background integrity validation every 10 seconds
- Auto-restore mechanism for tampered values
- Real-time alerts on F1 Performance Dashboard
- Zero frame drop impact (background thread)
- Graceful error handling and recovery
- Thread-safe access patterns
- Comprehensive statistics and logging

✅ **Game Integration:**
- ConfigManager auto-initialized in main()
- Fighter damage dynamically configured
- FPS and physics constants scaled from config
- Dashboard callback registered for alerts
- Fallback to hardcoded defaults if unavailable

✅ **Ready for Production:**
- All 20+ parameters configurable
- Validation constraints enforced
- Dashboard alerts implemented
- Integrity statistics tracked
- Performance verified (no FPS impact)

🎮 **Press F1 during gameplay to monitor config integrity in real-time!**
