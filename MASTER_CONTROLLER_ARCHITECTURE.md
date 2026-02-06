# Master Controller Architecture Overview

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│                         PYGAME GAME ENGINE                             │
│                                                                         │
│  ┌────────────────────────────────────────────────────────────────┐   │
│  │                      MASTER CONTROLLER                         │   │
│  │                                                                │   │
│  │  ┌──────────────────────────────────────────────────────────┐ │   │
│  │  │          COHERENCE VALIDATION LAYER                     │ │   │
│  │  │  ✅ Assets Loaded?     ✅ Controls Mapped?              │ │   │
│  │  │  ✅ Delta Time OK?     ✅ Combat Balanced?              │ │   │
│  │  │  ✅ Particles Ready?   ✅ Watchdog Running?             │ │   │
│  │  └──────────────────────────────────────────────────────────┘ │   │
│  │                           │                                    │   │
│  │                           ▼                                    │   │
│  │  ┌──────────────────────────────────────────────────────────┐ │   │
│  │  │      CROSS-MODULE COMMUNICATION LAYER                   │ │   │
│  │  │                                                          │ │   │
│  │  │  Callback Registry:                                     │ │   │
│  │  │  • 'hit_detected' → Spawn particles                     │ │   │
│  │  │  • 'performance_dip' → Show UI indicator               │ │   │
│  │  │  • 'parameter_change' → Validate override              │ │   │
│  │  │                                                          │ │   │
│  │  │  Event Triggering (Pub/Sub Pattern)                     │ │   │
│  │  └──────────────────────────────────────────────────────────┘ │   │
│  │                           │                                    │   │
│  │          ┌────────────────┼────────────────┐                  │   │
│  │          ▼                ▼                ▼                   │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │   │
│  │  │ Combat Hit   │  │ Performance  │  │ UI Update    │        │   │
│  │  │ Callback     │  │ Callback     │  │ Callback     │        │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘        │   │
│  │                                                                │   │
│  │  ┌──────────────────────────────────────────────────────────┐ │   │
│  │  │         PARAMETER LOCK LAYER (Immutable Values)         │ │   │
│  │  │                                                          │ │   │
│  │  │  SEBASTIAN_BALANCE = {                                  │ │   │
│  │  │    'player_damage': 15    [LOCKED] ← Cannot change      │ │   │
│  │  │    'ai_damage': 5         [LOCKED] ← Cannot change      │ │   │
│  │  │    'target_fps': 120      [LOCKED] ← Cannot change      │ │   │
│  │  │    'delta_time': perf_counter [LOCKED]                 │ │   │
│  │  │    'control_keys': {J,K,L,N} [LOCKED]                 │ │   │
│  │  │  }                                                       │ │   │
│  │  │                                                          │ │   │
│  │  │  Enforcement:                                            │ │   │
│  │  │  • validate_player_damage() → Always returns 15         │ │   │
│  │  │  • validate_ai_damage() → Always returns 5              │ │   │
│  │  │  • enforce_parameter_lock() → Blocks unauthorized changes│ │   │
│  │  └──────────────────────────────────────────────────────────┘ │   │
│  │                                                                │   │
│  │  ┌──────────────────────────────────────────────────────────┐ │   │
│  │  │          THREAD SAFETY LAYER                            │ │   │
│  │  │                                                          │ │   │
│  │  │  RLock for Shared State:                                │ │   │
│  │  │  ┌────────────────────────────────────────────────────┐ │ │   │
│  │  │  │  Main Thread (Render Loop)                         │ │ │   │
│  │  │  │  • 120 FPS rendering                               │ │ │   │
│  │  │  │  • Input handling                                  │ │ │   │
│  │  │  │  • Physics simulation                              │ │ │   │
│  │  │  │  • Game state updates                              │ │ │   │
│  │  │  │  [NEVER BLOCKED]                                   │ │ │   │
│  │  │  └────────────────────────────────────────────────────┘ │ │   │
│  │  │                       │                                  │ │   │
│  │  │                       ▼ (Non-blocking)                  │ │   │
│  │  │  ┌────────────────────────────────────────────────────┐ │ │   │
│  │  │  │  Background Thread (Web Scraper)                   │ │ │   │
│  │  │  │  • Fetch URLs (2-5 second latency)                 │ │ │   │
│  │  │  │  • Download assets                                 │ │ │   │
│  │  │  │  • Parse data                                      │ │ │   │
│  │  │  │  [DAEMON THREAD - Never blocks render]             │ │ │   │
│  │  │  └────────────────────────────────────────────────────┘ │ │   │
│  │  │                                                          │ │   │
│  │  │  setup_web_scraper_thread() handles isolation           │ │   │
│  │  └──────────────────────────────────────────────────────────┘ │   │
│  │                                                                │   │
│  │  ┌──────────────────────────────────────────────────────────┐ │   │
│  │  │         AUTOMATED DEBUG REPORTING LAYER                 │ │   │
│  │  │                                                          │ │   │
│  │  │  CoherenceReport:                                        │ │   │
│  │  │  • Tracks all module status                             │ │   │
│  │  │  • Records issues detected                              │ │   │
│  │  │  • Logs auto-fixes applied                              │ │   │
│  │  │  • Formats console output                               │ │   │
│  │  │                                                          │ │   │
│  │  │  Triggered On:                                           │ │   │
│  │  │  • Startup (always)                                     │ │   │
│  │  │  • Module failure (on error)                            │ │   │
│  │  │  • Manual call (any time)                               │ │   │
│  │  │                                                          │ │   │
│  │  │  Output Format:                                          │ │   │
│  │  │  ════════════════════════════════════════════════════  │ │   │
│  │  │  🔍 COHERENCE REPORT - timestamp                       │ │   │
│  │  │  ════════════════════════════════════════════════════  │ │   │
│  │  │  📊 MODULE STATUS:                                     │ │   │
│  │  │    ✅ assets     [OK]   Details...                     │ │   │
│  │  │    ⚠️  combat     [WARNING] Details...                 │ │   │
│  │  │  ⚠️  ISSUES:                                           │ │   │
│  │  │    • Issue 1                                           │ │   │
│  │  │  ✅ FIXES:                                             │ │   │
│  │  │    • Applied fix 1                                     │ │   │
│  │  │  ════════════════════════════════════════════════════  │ │   │
│  │  └──────────────────────────────────────────────────────────┘ │   │
│  │                                                                │   │
│  │  ┌──────────────────────────────────────────────────────────┐ │   │
│  │  │             MODULE REGISTRY                             │ │   │
│  │  │  {                                                       │ │   │
│  │  │    'assets': {instance, status},                        │ │   │
│  │  │    'combat': {instance, status},                        │ │   │
│  │  │    'particles': {instance, status},                     │ │   │
│  │  │    'watchdog': {instance, status},                      │ │   │
│  │  │    'ui': {instance, status},                            │ │   │
│  │  │    'controls': {instance, status}                       │ │   │
│  │  │  }                                                       │ │   │
│  │  └──────────────────────────────────────────────────────────┘ │   │
│  └────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌────────────────────────────────────────────────────────────────┐   │
│  │                    GAME MODULES                               │   │
│  │                                                                │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │   │
│  │  │   COMBAT     │  │    ASSETS    │  │ PARTICLES    │        │   │
│  │  │              │  │              │  │              │        │   │
│  │  │ handle_      │  │ load_all()   │  │ SakuraPool   │        │   │
│  │  │  attacks()   │  │ get_image()  │  │ create_      │        │   │
│  │  │              │  │ trim_cache() │  │  explosion()  │        │   │
│  │  │ [LINKED TO   │  │              │  │              │        │   │
│  │  │  MASTER      │  │ [VALIDATED   │  │ [AUTO-       │        │   │
│  │  │  CONTROLLER] │  │  AT STARTUP] │  │  TRIGGERED]  │        │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘        │   │
│  │                                                                │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │   │
│  │  │   WATCHDOG   │  │     UI       │  │   CONTROLS   │        │   │
│  │  │              │  │              │  │              │        │   │
│  │  │ record_      │  │ render()     │  │ J/K/L/N      │        │   │
│  │  │  frame_time()│  │ draw_hp_bar()│  │  mapping     │        │   │
│  │  │ cleanup_     │  │ display_     │  │              │        │   │
│  │  │  objects()   │  │  score()     │  │ [LOCKED      │        │   │
│  │  │              │  │              │  │  BY          │        │   │
│  │  │ [LINKED TO   │  │ [LINKED TO   │  │  PARAMETER   │        │   │
│  │  │  MASTER      │  │  MASTER      │  │  LOCKS]      │        │   │
│  │  │  CONTROLLER] │  │  CONTROLLER] │  │              │        │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘        │   │
│  └────────────────────────────────────────────────────────────────┘   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagrams

### Flow 1: Hit Detection → Particle Spawn

```
Player Presses K (Punch)
           │
           ▼
handle_attacks(player, ai, petals, pool)
           │
           ├─ Calculate damage → 15 HP
           │
           ├─ Validate with Master Controller:
           │  master_controller.validate_player_damage(15) → 15 ✅
           │
           ├─ Apply damage to AI
           │
           ▼
master_controller.on_hit_detected(
    attacker=player,
    defender=ai,
    damage=15,
    petals=list,
    pool=SakuraPetalPool
)
           │
           ▼
trigger_event('hit_detected', player, ai, 15)
           │
           ├─ Call registered callback 1: Log hit event
           │
           ├─ Call registered callback 2: on_hit_detected_callback
           │  └─ SakuraExplosion.create_explosion()
           │     └─ Spawn 12 sakura petals at AI center
           │        └─ Reuse petals from pool (0 allocations)
           │
           ▼
[PARTICLE BURST VISIBLE ON SCREEN]
AI takes 15 damage
Combo counter increases
Combat log updated
```

---

### Flow 2: Performance Spike → UI Indicator

```
Main Loop - Every Frame
           │
           ├─ clock.tick(120)
           │
           ├─ dt = perf_counter() - last_frame_time
           │
           ├─ frame_time_ms = dt * 1000.0
           │
           ├─ watchdog.record_frame_time(frame_time_ms)
           │
           ▼
master_controller.on_performance_dip(frame_time_ms)
           │
           ├─ IF frame_time_ms > 8.3:
           │  │
           │  ├─ optimization_active = True
           │  │
           │  └─ trigger_event('performance_dip', frame_time_ms)
           │
           ├─ ELSE IF frame_time_ms <= 8.3:
           │  │
           │  ├─ optimization_active = False
           │  │
           │  └─ trigger_event('performance_recovered', frame_time_ms)
           │
           ▼
Render Loop - UI Section
           │
           ├─ IF master_controller.optimization_active:
           │  │
           │  ▼
           │ [RENDER "🔧 Optimization Active" BADGE]
           │  (Top-right corner, gold text, black background)
           │
           ▼
[VISIBLE ON SCREEN IF FRAME TIME SPIKE]
Auto-disappears when performance normalizes
```

---

### Flow 3: Parameter Override → Lock Enforcement

```
Buggy Add-on Code:
    player.attack_damage = 999  ❌ WRONG!
    ai.attack_damage = 100       ❌ WRONG!
           │
           ▼ (Next hit)
           │
handle_attacks(player, ai, ...)
           │
           ├─ Attempt to use attack_damage
           │
           ▼
master_controller.validate_player_damage(999)
           │
           ├─ CHECK: Is 999 == 15? NO ❌
           │
           ├─ LOG: "⚠️  Combat Balance Override: Damage 999 → 15"
           │
           ├─ RECORD: Override attempt #1
           │
           ▼
RETURN 15 ✅ (Correct value)
           │
           ▼
damage = 15 (Enforced by Master Controller)
defender.take_damage(15)
Damage applied correctly despite malicious override!
```

---

### Flow 4: Web Scraper Isolation

```
Game Startup
           │
           ▼
Start Main Game Loop
           │
           ├─ 120 FPS rendering continues
           │
           ▼
master_controller.setup_web_scraper_thread(
    scraper_fn,
    urls=['https://...']
)
           │
           ├─ Create new Thread (daemon=True)
           │
           ├─ Start thread
           │
           ▼ (Thread runs in background)
           │
           ├─ Main Loop: 120 FPS ✅ [UNINTERRUPTED]
           │
           ├─ Background Thread: Downloading assets... [SEPARATE THREAD]
           │  └─ Fetch URL (2 seconds)
           │  └─ Download file (3 seconds)
           │  └─ Parse data (0.5 seconds)
           │  └─ Cache asset
           │
           ▼ (After 5.5 seconds)
           │
           ├─ Main Loop: Still 120 FPS ✅
           │
           ├─ Background Thread: Complete ✅
           │
           ▼
[NO FRAME DROPS] [ALL ASSETS LOADED] [GAME SMOOTH]
```

---

### Flow 5: Startup Coherence Validation

```
Game Launch
           │
           ▼
pygame.init()
Display Setup (1000x600, VSync=1)
Asset Loading
Watchdog Start
           │
           ▼
master_controller.validate_integration()
           │
           ├─ CHECK: Assets?
           │  └─ PNG/WebP loaded?
           │  └─ Result: ✅ OK or ⚠️  WARNING
           │
           ├─ CHECK: Engine?
           │  └─ perf_counter() available?
           │  └─ Result: ✅ OK or ❌ ERROR
           │
           ├─ CHECK: Controls?
           │  └─ J/K/L/N mapped?
           │  └─ Result: ✅ OK or ⚠️  WARNING
           │
           ├─ CHECK: Combat Balance?
           │  └─ Player damage = 15?
           │  └─ AI damage = 5?
           │  └─ Result: ✅ OK or ⚠️  WARNING
           │
           ├─ CHECK: Particles?
           │  └─ Sakura pool ready?
           │  └─ Result: ✅ OK or ⏳ PENDING
           │
           ├─ CHECK: Watchdog?
           │  └─ Performance monitor running?
           │  └─ Result: ✅ OK or ❌ ERROR
           │
           ▼
[COHERENCE REPORT PRINTED TO CONSOLE]
           │
           ├─ Overall Status: ✅ COHERENT or ⚠️  OUT_OF_SYNC
           │
           ├─ 📊 Module Status (each module)
           │
           ├─ ⚠️  Issues Detected (if any)
           │
           ├─ ✅ Auto-Fixes Applied (if any)
           │
           ▼
[REGISTER CALLBACKS]
[START MAIN LOOP]
[GAME BEGINS]
```

---

## State Machine: Master Controller Lifecycle

```
┌─────────────┐
│ UNINITIALIZED│
│ (At import) │
└────────┬────┘
         │
         │ master_controller = MasterController()
         ▼
┌──────────────────┐
│  READY TO INIT   │
│  (Instance created)
└────────┬─────────┘
         │
         │ validate_integration()
         ▼
┌──────────────────────────────────┐
│  VALIDATING (6-module checks)    │
│ • Assets?                        │
│ • Engine?                        │
│ • Controls?                      │
│ • Combat?                        │
│ • Particles?                     │
│ • Watchdog?                      │
└────────┬─────────────────────────┘
         │
         ├─ If all ✅ OK
         │          │
         │          ▼
         │   ┌──────────────────────┐
         │   │ COHERENT             │
         │   │ (All modules sync)   │
         │   │ Ready for gameplay   │
         │   └──────────┬───────────┘
         │              │
         │              ▼
         │   ┌──────────────────────┐
         │   │ MONITORING           │
         │   │ (During gameplay)    │
         │   │ • Performance OK?    │
         │   │ • Parameters locked? │
         │   │ • Callbacks firing?  │
         │   │ • Threads safe?      │
         │   └──────────┬───────────┘
         │              │
         │              ├─ Hit Detected
         │              │  └─ Spawn particles
         │              │
         │              ├─ Performance Dip
         │              │  └─ Show UI badge
         │              │
         │              ├─ Parameter Change
         │              │  └─ Override to correct value
         │              │
         │              ▼
         │   ┌──────────────────────┐
         │   │ RUNNING              │
         │   │ (Continuous monitoring)
         │   │ No action needed     │
         │   └──────────────────────┘
         │
         ├─ If any ⚠️  WARNING or ❌ ERROR
         │          │
         │          ▼
         │   ┌──────────────────────┐
         │   │ OUT_OF_SYNC          │
         │   │ (Module failure)     │
         │   │ Apply auto-fixes     │
         │   │ Use fallbacks        │
         │   └──────────┬───────────┘
         │              │
         │              ▼
         │   ┌──────────────────────┐
         │   │ DEGRADED MODE        │
         │   │ Game still playable  │
         │   │ with placeholder GFX │
         │   │ or reduced precision │
         │   └──────────┬───────────┘
         │              │
         │              ▼
         │   ┌──────────────────────┐
         │   │ MONITORING (Degraded)│
         │   │ Watching for fix     │
         │   └──────────────────────┘
         │
         └─ If fatal (should not happen)
                     │
                     ▼
            ┌──────────────────────┐
            │ CRITICAL             │
            │ (Should not reach)   │
            │ Graceful shutdown    │
            └──────────────────────┘
```

---

## Module Dependency Graph

```
                 ┌─────────────────┐
                 │ MASTER CONTROLLER│
                 │   (Hub)          │
                 └────────┬─────────┘
                          │
         ┌────────────────┼────────────────┐
         ▼                ▼                ▼
    ┌─────────┐    ┌──────────┐    ┌──────────┐
    │ COMBAT  │    │ WATCHDOG │    │ ASSETS   │
    │         │    │          │    │          │
    │ • Damage│────│ • Perf   │────│ • Load   │
    │ • Hits  │    │ • Memory │    │ • Cache  │
    │ • Combos│    │ • GC     │    │ • Stream │
    └────┬────┘    └────┬─────┘    └────┬─────┘
         │              │              │
         │              │              │
         ▼              ▼              ▼
    ┌─────────┐    ┌──────────┐    ┌──────────┐
    │ PARTICLES│    │ UI       │    │ CONTROLS │
    │          │    │          │    │          │
    │ • Sakura │    │ • HP Bar │    │ • Keys   │
    │ • Bloom  │    │ • Score  │    │ • Input  │
    │ • Pool   │    │ • Badge  │    │ • Mapping│
    └────┬─────┘    └────┬─────┘    └────┬─────┘
         │              │              │
         │◄─────┬───────┘◄─────┬───────┘
         │      │              │
         └──────▼──────────────┘
            (All sync'd via
            Master Controller)
```

---

## Integration Points Summary

| Point | Module | Location | Function |
|-------|--------|----------|----------|
| **1** | Startup | Lines 2780-2800 | `validate_integration()` call |
| **2** | Main Loop | Lines 2990-2995 | `on_performance_dip()` call |
| **3** | Combat | Lines 2010-2030 | `on_hit_detected()` call |
| **4** | UI Render | Lines 3210-3220 | Display optimization badge |

---

## Callback Event Flow

```
                    trigger_event()
                           │
                    ┌──────┴──────┐
                    ▼             ▼
          'hit_detected'   'performance_dip'
                │                 │
        ┌───────┴───────┐        │
        ▼               ▼        │
    callback_1     callback_2    │
    ├─ Log hit    ├─ Show badge │
    │             │             │
    └─────────────┼─────────────┘
                  │
                  ▼
            [GAME UPDATED]
            Particles spawned
            UI indicator shown
            Events fired
```

---

## Thread Safety Model

```
MAIN THREAD (Render Loop)
┌─────────────────────────────────┐
│ • Continuously running          │
│ • 120 FPS target                │
│ • Updates game state            │
│ • Renders frame                 │
│ • Handles input                 │
│ [NEVER BLOCKED]                 │
└────────────────────┬────────────┘
                     │
                     │ Uses RLock
                     │ (Recursive Lock)
                     │
                     ▼
           ┌─────────────────┐
           │ SHARED STATE    │
           │ (Thread-safe)   │
           │ • optimization_ │
           │   active        │
           │ • parameters    │
           │ • module_status │
           └────────────────┬┘
                     ▲
                     │ Uses RLock
                     │
┌────────────────────┴────────────┐
│ BACKGROUND THREAD (Web Scraper) │
│ • Runs independently            │
│ • Daemon thread                 │
│ • Network operations            │
│ • File I/O                      │
│ • Asset downloads               │
│ [NEVER BLOCKS MAIN]             │
└─────────────────────────────────┘
```

---

## Error Recovery Paths

```
ASSET LOADING FAILS
        │
        ▼
Report warning: "PNG not found"
        │
        ├─ Use colored rectangle fallback
        │
        ├─ Add to coherence report
        │
        ├─ Log to console
        │
        └─ Game continues playable ✅

PARAMETER OVERRIDE ATTEMPTED
        │
        ▼
Detect unauthorized value change
        │
        ├─ Log warning
        │
        ├─ Record override attempt
        │
        ├─ Force correct value
        │
        └─ Game balance maintained ✅

PERFORMANCE SPIKE DETECTED
        │
        ▼
Record high frame time
        │
        ├─ Trigger performance callback
        │
        ├─ Show UI optimization indicator
        │
        ├─ Reduce particle count
        │
        ├─ Optimize rendering
        │
        └─ Frame time normalizes ✅

WEB SCRAPER TIMEOUT
        │
        ▼
Thread catches exception
        │
        ├─ Log error
        │
        ├─ Stop background thread
        │
        ├─ Continue with cached assets
        │
        └─ Game continues playable ✅

ALL ERROR PATHS → GRACEFUL DEGRADATION
[Game never crashes, always playable with fallbacks]
```

---

**Last Updated:** 2026-02-05  
**Status:** ✅ Complete & Verified  
**Architecture Version:** 1.0 (Production)

