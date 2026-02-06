# 🎮 Samurai High School - Quick Start Guide

## Launch the Game

```bash
cd ~/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources
python3 pygame_fighting_game.py
```

## Main Menu (Use Arrow Keys!)

```
SAMURAI HIGH SCHOOL
DOJO CHAMPIONSHIP

  ► Start Game ◄      ← Press UP/DOWN to navigate
    Training Mode       Press ENTER to select
    Quit
```

### Menu Options

| Option | What It Does |
|--------|-------------|
| **Start Game** | Begin a normal duel vs AI (AI will attack back) |
| **Training Mode** | Practice against frozen AI (no attacks) |
| **Quit** | Exit the game |

---

## Combat Controls

| Key | Action |
|-----|--------|
| **W** | Jump |
| **A** | Move Left |
| **D** | Move Right |
| **K** | Punch (medium damage, fast) |
| **J** | Kick (high damage, slow) |
| **L** | Block (reduces damage taken) |
| **N** | Pick up / Throw furniture |
| **F3** | Toggle hitbox viewer (for debugging) |

---

## How to Win

1. **Reduce opponent HP to 0** before they reduce yours
2. **Win 3 rounds** to become the Dojo Champion
3. Each round = one person reaches 0 HP
4. Rounds auto-reset → go again!

---

## Game Features

### Easy Mode (For You!)
- ✅ **You have 100 HP** (vs AI's 50 HP)
- ✅ **AI attacks are slow** (0.5 second delay before attack)
- ✅ **AI telegraphs attacks** (flashes white before hitting you)
- ✅ **Cherry blossoms** burst when you land hits
- ✅ **Combo counter** shows your hit streak

### Combat Display
- **Top Left**: Your HP bar (labeled SAMURAI)
- **Top Right**: AI HP bar (labeled RONIN)  
- **Top Center**: Current round number
- **Below Round**: Score (e.g., "SAMURAI: 2 - 0 :RONIN")
- **Center Top**: Combo counter (shows when combo >= 2)

### Visual Effects
- 🌸 **Pink sakura petals** burst when you hit the enemy
- ⚔️ **White slash effect** appears during kick attacks
- 🔴 **White flash** appears on AI before it attacks (your warning!)

---

## Strategy Tips

### Defensive Play
1. **Watch for the white flash** on the AI - that's your warning to block!
2. **Press L** when you see the flash to block incoming attacks
3. **Blocking reduces damage** by 80%+ (very strong)

### Offensive Play  
1. **Build combos** with fast punches (K key) → each hit adds to combo counter
2. **Finish with a kick** (J key) for heavy damage
3. **Throw furniture** with N key for extra damage when nearby desks
4. **Jump away** with W key to create distance and avoid attacks

### Balanced Play
1. **Mix offense and defense** - don't just attack
2. **Use the 0.5s AI delay** to plan your moves
3. **Aim for 3 hits** to get the combo bonus
4. **Block when you see the white flash** appearing on AI

---

## Game States

### Menu Screen
- Use **↑ ↓** to select option
- Press **ENTER** to confirm
- Press **Escape** or quit to exit

### Game Playing
- HP bars at top show both characters' health
- Round counter in center
- Combo counter appears when you hit 2+ times in a row
- Sakura petals show when hits land

### Round Over Screen
- Shows who won that round
- Displays updated score
- Press **ENTER** to continue to next round

### Game Over Screen  
- Shows final champion
- Displays final score
- Press **ENTER** to return to menu

---

## Samurai Theme Terminology

| Game Term | Samurai Meaning |
|-----------|-----------------|
| **Player** | "Samurai" (honorable warrior) |
| **AI** | "Ronin" (wandering warrior) |
| **Bokken** | Wooden practice sword (what player holds) |
| **Dojo** | Training hall / gymnasium |
| **Sakura** | Cherry blossom (Japanese symbol) |

---

## Troubleshooting

### Game won't start
```
Make sure pygame is installed:
python3 -m pip install pygame
```

### Slow performance
- Game automatically generates missing assets
- First run may be slower
- Subsequent runs will be faster (assets cached)

### Controls not responding
- Make sure pygame window is active (click on it)
- Check that Caps Lock isn't interfering
- F3 shows hitboxes if unsure where to click

### How to quit
- Press Escape while in game, OR
- Close the window, OR
- Select "Quit" from menu

---

## Performance Notes

- **Target**: 60 FPS (frames per second)
- **CPU**: Uses one core at ~40% during gameplay
- **Memory**: ~150 MB
- **Resolution**: 1000 x 600 pixels
- **Min System**: Mac with Python 3.9+

---

## What's Special About This Version

🆕 **New Features in Samurai Edition**:
1. ✨ **Samurai High School theme** - Japanese aesthetic
2. 🎯 **Easy Mode combat** - AI is slower and telegraphs attacks
3. ⌨️ **Keyboard menu** - Arrow keys to navigate
4. 💥 **Sakura effects** - Pink petals burst on hits
5. ⚔️ **Slash effects** - White line during kicks
6. 📊 **Combo counter** - Track your hit streaks

---

## Have Fun! 🎮⚔️

Become the **Dojo Champion** by winning 3 rounds!

Remember:
- **Watch for the white flash** (AI warning)
- **Block with L** when threatened
- **Build combos** with K (punch) then J (kick)
- **Mix offense and defense** for victory

Good luck, Samurai! ⚔️✨
