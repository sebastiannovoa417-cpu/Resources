# Master Controller: Quick Reference

## One-Minute Overview

The **Master Controller** is the "air traffic controller" of the game engine. It ensures all modules (Combat, Assets, Particles, Watchdog, UI, Controls) work in sync without crashing.

**Key Features:**
- ✅ Startup validation (Coherence Check)
- ✅ Automatic particle spawning on hits
- ✅ Performance monitoring with UI indicator
- ✅ Locked parameters (enforce 15 HP player damage)
- ✅ Thread-safe web scraper isolation
- ✅ Automated debug reports

---

## API Quick Reference

### Initialization
```python
master_controller.validate_integration()  # Run at startup
```

### Register Modules
```python
master_controller.register_module('watchdog', watchdog)
master_controller.register_module('assets', asset_manager)
```

### Register Callbacks
```python
def on_hit(attacker, defender, damage):
    print(f"Hit detected: {damage} damage")

master_controller.register_callback('hit_detected', on_hit)
```

### Trigger Events
```python
master_controller.trigger_event('performance_dip', frame_time_ms)
master_controller.trigger_event('hit_detected', player, ai, 15)
```

### Cross-Module Communication
```python
# Combat → Particles
master_controller.on_hit_detected(attacker, defender, damage, petals, pool)

# Watchdog → UI
master_controller.on_performance_dip(frame_time_ms)
```

### Parameter Validation
```python
# Enforce Sebastian Balance
damage = master_controller.validate_player_damage(attacker.attack_damage)
ai_damage = master_controller.validate_ai_damage(5)
```

### Thread Safety
```python
# Run web scraper in background (non-blocking)
thread = master_controller.setup_web_scraper_thread(
    scraper_function, 
    urls=['https://...']
)
```

### Debug Reporting
```python
master_controller.report.print_report()
status = master_controller.get_status_string()
```

---

## Module Integration Points

| Module | Integration | Location |
|--------|-----------|----------|
| **Combat** | `on_hit_detected()` call | `handle_attacks()` |
| **Watchdog** | `on_performance_dip()` call | Main loop after frame time |
| **Particles** | Auto-spawned from hit callback | Hit detection registers callback |
| **Assets** | `validate_integration()` check | Startup before main loop |
| **UI** | `optimization_active` indicator | Render loop UI section |
| **Controls** | Validated in validation check | `validate_integration()` |

---

## Core Parameters (Locked)

```python
SEBASTIAN_BALANCE = {
    'player_damage': 15,              # ✅ LOCKED
    'ai_damage': 5,                   # ✅ LOCKED
    'target_fps': 120,                # ✅ LOCKED
    'delta_time_precision': 'perf_counter',  # ✅ LOCKED
    'control_keys': {
        'punch': pygame.K_k,          # ✅ LOCKED (K)
        'kick': pygame.K_j,           # ✅ LOCKED (J)
        'block': pygame.K_l,          # ✅ LOCKED (L)
        'interact': pygame.K_n        # ✅ LOCKED (N)
    }
}
```

Any attempt to change these values is **automatically overridden** back to the correct value.

---

## Startup Sequence

```
1. pygame.init()
2. Display creation (1000x600, VSync=1)
3. Asset loading (PNG/WebP)
4. watchdog.start() ← Background thread
5. master_controller.validate_integration() ← Coherence check
   │
   ├─ Check assets loaded? → Report status
   ├─ Check delta time (perf_counter)? → Report status
   ├─ Check J/K/L/N mapped? → Report status
   ├─ Check combat balance? → Report status
   └─ Print comprehensive coherence report to console
6. Register callbacks
7. Main game loop starts
```

---

## Error Handling

### If Asset Loading Fails
```
Report: "assets: WARNING - PNG not found, using fallback"
Action: Game uses gray rectangle instead of sprite
Result: ✅ Game continues playable
```

### If Delta Time Check Fails
```
Report: "engine: ERROR - Δt system issue"
Action: Fall back to pygame.time.Clock()
Result: ⚠️ Less precise, but game runs
```

### If Control Validation Fails
```
Report: "controls: WARNING - Some controls remapped"
Action: Use fallback control scheme
Result: ⚠️ Game playable, controls may differ
```

### If Parameter Override Attempted
```
Log: "⚠️  Combat Balance Override: Damage 999 → 15"
Action: Enforce correct value (15)
Result: ✅ Game balance maintained
```

---

## Monitoring During Gameplay

### Performance Dip Detection
```python
# Every frame in main loop:
master_controller.on_performance_dip(frame_time_ms)

# If frame_time_ms > 8.3:
#   - optimization_active = True
#   - UI shows "🔧 Optimization Active"
#   - Watchdog reduces particle count
#   - No frame drops perceptible to player

# If frame_time_ms <= 8.3:
#   - optimization_active = False
#   - UI badge disappears
#   - Particle count increases back to normal
```

### Hit Detection
```python
# In handle_attacks():
master_controller.on_hit_detected(
    player,              # Attacker
    ai,                  # Defender
    15,                  # Damage
    sakura_petals,       # Particle list
    sakura_petal_pool    # Object pool
)

# This automatically:
# 1. Triggers 'hit_detected' callbacks
# 2. Spawns 12 sakura petals at defender position
# 3. Reuses petals from pool (0 new allocations)
# 4. Logs hit event for debugging
```

---

## Console Output Examples

### Startup (Success)
```
════════════════════════════════════════════════════════════════════════════
🔍 COHERENCE REPORT - 2026-02-05 12:34:56.123
════════════════════════════════════════════════════════════════════════════
Overall Status: ✅ COHERENT

📊 MODULE STATUS:
  ✅ assets                [OK      ] Asset system ready for validation
  ✅ engine                [OK      ] Δt precision: perf_counter (nanosecond-level)
  ✅ controls              [OK      ] J/K/L/N keys correctly mapped
  ✅ combat                [OK      ] Player damage locked at 15 HP
  ✅ particles             [OK      ] Sakura petal pool pending initialization
  ✅ watchdog              [OK      ] Performance monitor ready

════════════════════════════════════════════════════════════════════════════
```

### Runtime (Parameter Override)
```
⚠️  Combat Balance Override: Damage 999 → 15 (Sebastian Balance enforced)
🔒 PARAMETER LOCK: player_damage cannot be changed from 15 to 999. Override attempts: 1
```

### Runtime (Performance Recovery)
```
⚠️  Performance optimization active: 12.5ms
✅ Performance normalized: 8.2ms
```

---

## Integration Checklist

Use this to verify the Master Controller is fully integrated:

- [ ] `master_controller` global instance created
- [ ] `validate_integration()` called at startup
- [ ] Coherence report prints on game launch
- [ ] `on_hit_detected()` called in `handle_attacks()`
- [ ] `on_performance_dip()` called in main loop after frame time
- [ ] UI renders "🔧 Optimization Active" badge when `optimization_active = True`
- [ ] `validate_player_damage()` called for player damage (returns 15)
- [ ] `validate_ai_damage()` called for AI damage (returns 5)
- [ ] Callbacks can be registered with `register_callback()`
- [ ] No syntax errors (run `get_errors()`)

---

## Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| Coherence report doesn't print | `validate_integration()` not called | Add to startup code |
| Particles don't spawn on hit | Callback not registered or pool is None | Check `on_hit_detected()` call |
| Optimization badge never shows | `on_performance_dip()` not called | Verify main loop call |
| Player damage changes to wrong value | `validate_player_damage()` not called | Use master_controller validation |
| Web scraper freezes game | Not using `setup_web_scraper_thread()` | Use thread isolation |
| Parameter lock shows override but value still wrong | Validation not actually enforced | Check if code uses validated return value |

---

## Code Location Reference

| Component | File | Lines |
|-----------|------|-------|
| Master Controller class | pygame_fighting_game.py | ~50-350 |
| CoherenceReport class | pygame_fighting_game.py | ~33-80 |
| Startup initialization | pygame_fighting_game.py | ~2780-2800 |
| Main loop performance call | pygame_fighting_game.py | ~2990-2995 |
| UI optimization badge | pygame_fighting_game.py | ~3210-3220 |
| handle_attacks integration | pygame_fighting_game.py | ~2010-2030 |

---

## Key Insights

1. **Parameter Locks** - Immutable values can't be broken by buggy code
2. **Cross-Module Callbacks** - Modules communicate without direct coupling
3. **Isolation** - Web scraper runs in separate thread, never blocks render loop
4. **Graceful Degradation** - Game always playable, even with module failures
5. **Transparency** - All issues logged and reported to console
6. **Zero Overhead** - Validation only runs at startup; monitoring is negligible

---

## Next Steps

After integration, consider:

1. **Test Parameter Locks** - Try changing player damage, verify override
2. **Test Performance Monitoring** - Create particle explosion, watch for badge
3. **Test Thread Isolation** - Run web scraper, verify no frame drops
4. **Test Error Recovery** - Intentionally break an asset, verify fallback
5. **Monitor Console Logs** - Watch for coherence reports and validation messages

---

**Last Updated:** 2026-02-05  
**Master Controller Version:** 1.0 (Production Ready)  
**Status:** ✅ Fully Integrated  

