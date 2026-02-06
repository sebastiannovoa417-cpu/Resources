# Real-Time Performance Dashboard - Quick Reference

## 🎮 How to Use

### Toggle Dashboard On/Off
- **Press F1** during gameplay to show/hide the dashboard
- Dashboard appears in **top-right corner** of screen
- Works at any time: menu, gameplay, pause

### Reading the Dashboard

```
┌─ PERFORMANCE DASHBOARD ─────┐
│ FPS: 120          Frame Time  │  ← Real-time metrics
│ Memory: 185 MB    GC: Normal  │  
│ Particles: 247    Throwables: 5 │
│                               │
│ [Graph of frame times]        │  ← Scrolling history
│ ─────────────────────────     │  
│ Watchdog: ✓   GC: ✓  Status: ✓ │  ← System health
└─────────────────────────────────┘
```

---

## 📊 Metric Meanings

| Metric | What It Measures | Good Value | Alert |
|--------|------------------|------------|-------|
| **FPS** | Frames per second (target 120) | ≥110 | <60 = patches active |
| **Frame Time** | Milliseconds per frame (8.3ms = 120 FPS) | ≤8.3ms | >12.5ms = spike |
| **Memory** | Process memory usage (MB) | <200 | >300 = GC triggered |
| **Particles** | Active sakura petal effects | <500 | >1000 = auto-culled |
| **Throwables** | Thrown weapons in scene | <50 | >100 = cleanup |
| **Watchdog** | Performance monitor status | ✓ Active | ⚠️ Idle = issue |
| **GC** | Garbage collection activity | ✓ Normal | ⚠️ Triggered = leak |
| **Status** | System coherence | ✓ COHERENT | ⚠️ DEGRADED = fix needed |

---

## 🎨 Color Code

### FPS
- 🟢 **Green** (≥110): Perfect 120 FPS lock maintained
- 🟡 **Orange** (60-109): Acceptable but degraded
- 🔴 **Red** (<60): Critical - optimization patches engaged

### Frame Time
- 🟢 **Green** (≤8.3ms): On target for 120 FPS
- 🟡 **Orange** (8.3-12.5ms): Slightly over target
- 🔴 **Red** (>12.5ms): Significant spike

### Memory
- 🟢 **Green** (<200MB): Optimal memory usage
- 🟡 **Orange** (200-300MB): Higher but acceptable
- 🔴 **Red** (>300MB): High - GC will trigger

### Frame Time Graph
- **Green line**: Frames at 120 FPS (8.3ms or less)
- **Orange line**: Frames slightly over 120 FPS target
- **Red spikes**: Performance drops (>12.5ms frames)

---

## 🔍 What Each Patch Does (Visible on Dashboard)

### 1. **VRAM Pre-Caching** → Affects **Memory**
- Keeps assets in GPU memory
- Stable memory reading = cache working
- Orange/red memory = cache not effective

### 2. **Computational Culling** → Affects **Particles/Throwables**
- Removes objects outside view
- Watch count drop when scrolling fast
- Lower count = less to render = faster FPS

### 3. **Event Loop Throttling** → Affects **Frame Time Consistency**
- Polls input at 240 Hz instead of continuous
- Smooths frame time graph
- Less jitter = more stable FPS

### 4. **Sprite Batching** → Affects **Frame Time/FPS**
- Groups renders into batches
- Consistent 120 FPS = batching working
- Drop from 120 FPS = too many unique renders

### 5. **Frame-Time Leveling** → Affects **Graph Spikes**
- Detects and mitigates >16.67ms frames
- Red spikes trigger auto-reduction
- Returns to 120 FPS quickly

### 6. **Memory Monitor** → Affects **GC Status/Memory**
- Detects memory leaks (5MB+ growth)
- Triggers emergency garbage collection
- Prevents out-of-memory crashes

---

## 🚦 Normal Readings During Gameplay

### Idle Menu
```
FPS: 120    Frame Time: 7.5ms
Memory: 150MB    GC: ✓ Normal
Particles: 0    Throwables: 0
Status: ✓ COHERENT
```

### Light Combat (Few Effects)
```
FPS: 120    Frame Time: 7.9ms
Memory: 180MB    GC: ✓ Normal
Particles: 150    Throwables: 3
Status: ✓ COHERENT
```

### Intense Combat (Many Effects)
```
FPS: 110    Frame Time: 9.1ms
Memory: 220MB    GC: ⚠️ Triggered (just activated)
Particles: 500+ → culling    Throwables: 8
Status: ⚠️ WARNING (auto-mitigating)
```

### After Mitigation
```
FPS: 115    Frame Time: 8.7ms
Memory: 195MB    GC: ✓ Normal
Particles: 250    Throwables: 2
Status: ✓ COHERENT (recovered)
```

---

## ⚠️ What Red Values Mean

### Red FPS (<60)
- Patches are working to reduce rendering load
- Graphics simplified, particles reduced, culling active
- **Normal action**: Continue playing, system stabilizing

### Red Frame Time (>12.5ms)
- Major performance spike detected
- Auto-mitigation activated (disables effects)
- **Expected**: Returns to green within 1-2 frames
- **If persistent**: Check scene complexity or resolution

### Red Memory (>300MB)
- Memory usage critically high
- Garbage collection triggers to free space
- **Expected**: Memory drops back to orange within 1-2 frames
- **If persistent**: Memory leak detected, restart level

### Red Status
- System coherence broken
- Not in expected state or module failed
- **Action**: Check console logs or restart game

---

## 🎯 Performance Optimization Workflow

1. **Monitor**: Open dashboard (F1) during gameplay
2. **Baseline**: Write down metrics when performance is good
3. **Stress**: Run intense scene (many particles, attacks)
4. **Observe**: Watch FPS drop and patches activate
5. **Verify**: Confirm metrics return to green after auto-mitigation
6. **Analyze**:
   - Did particles reduce? → Culling working
   - Did memory stabilize? → GC working  
   - Did frame time level? → Leveling working
   - Did FPS recover? → Batching working

---

## 🐛 Troubleshooting

### Dashboard Won't Show
- **Check**: Is F1 key working? Try other keys first
- **Check**: Are you in the game window? Click window first
- **Try**: Exit and restart game

### Dashboard Shows All Red
- **Check**: Scene has too many objects
- **Check**: Resolution too high for hardware
- **Try**: Reduce resolution in settings (1000x600 → 800x480)
- **Try**: Restart level to reset memory

### FPS Stuck at 60
- **Check**: Is frame time red (>12.5ms)?
- **Check**: Are particles maxed out (>1000)?
- **Try**: Restart game or go to simpler level
- **Try**: Close other apps, free system memory

### Dashboard Flickers
- **Check**: Memory near full (red)?
- **Check**: Too many particles (orange/red)?
- **Expected**: Normal during intense scenes
- **Try**: Press F1 to toggle off during stress test

---

## 📈 Expert Tips

### Patch Effectiveness Verification
1. Note baseline FPS at menu: Should be 120 in green
2. Load intense scene with max particles
3. Watch dashboard response:
   - FPS drops immediately → Watch patch activate
   - Particles reduce → Culling patch working
   - Memory stabilizes → GC patch working
   - Frame time graph shows red spike → Leveling patch active
   - FPS recovers → Batching patch restored capacity
4. All color shifts confirm 6 patches working together

### Finding Performance Bottleneck
1. Note which metric turns orange/red first
2. **FPS red first**: Rendering bottleneck (particles/sprites)
3. **Memory red first**: Memory leak (enable GC monitoring)
4. **Frame time red first**: CPU bottleneck (physics/logic)
5. **All orange**: Balanced stress (normal gameplay)

### Optimization Limit Detection
- Push until **all metrics** stay orange (not red)
- This is the maximum sustainable complexity
- Green = headroom for more effects
- Red = system at limit, mitigation active

---

## 🎓 Educational Use

### For Performance Optimization Learning
1. **Understand FPS**: Watch FPS drop as complexity increases
2. **Understand Memory**: See memory growth and GC collection
3. **Understand Threading**: Watch frame time vary with load
4. **Understand Culling**: See object count drop with view changes
5. **Understand Batching**: See FPS recovery with batch optimization

### For Game Development Study
- Study patch response to different scene loads
- Understand how real games maintain 60/120 FPS
- Learn memory management in game engines
- Analyze performance under different hardware loads

---

## 🔧 Advanced: Customization

### Change Graph Colors
Edit lines 1205-1210 in pygame_fighting_game.py:
```python
if frame_time_ms > 12.5:
    color = (255, 50, 50)      # Red spike
elif frame_time_ms > 8.3:
    color = (255, 200, 50)     # Orange
else:
    color = (100, 200, 100)    # Green
```

### Adjust FPS Threshold
Edit line 1219 in pygame_fighting_game.py:
```python
ft_color = (100, 200, 100) if self.frame_time_ms <= 8.3 else ...
                                                         ^^^
                                    Change this value to adjust
```

### Change Display Position
Edit line 1143 in pygame_fighting_game.py:
```python
self.x = WIDTH - 400 - 15      # Change 400 for width, 15 for margin
self.y = 15                     # Change for vertical position
```

---

## 📞 Support

### Dashboard Not Working
1. Open [DASHBOARD_INTEGRATION_SUMMARY.md](DASHBOARD_INTEGRATION_SUMMARY.md) for technical details
2. Check console output for error messages
3. Verify pygame version (2.6.1 or later)
4. Try restarting game

### Performance Issue Diagnosis
1. Enable dashboard (F1)
2. Note which metrics are red/orange
3. Check corresponding patch section above
4. Follow troubleshooting steps for that metric

---

**Dashboard Version**: 1.0  
**Compatible with**: 120 FPS Premium Engine  
**Last Updated**: Production Release
