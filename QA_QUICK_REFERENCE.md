# 🔧 QA System Quick Reference

**Quick access guide for developers working with the error handling system**

---

## 🚨 Common Error Scenarios

### **Scenario 1: Image Load Failure**

```python
# ❌ OLD WAY (crashes if file missing):
enemy_img = pygame.image.load("assets/enemy.png")

# ✅ NEW WAY (auto-fallback to colored rectangle):
enemy_img = SelfHealing.safe_load_image(
    "assets/enemy.png", 
    fallback_size=(64, 128), 
    fallback_color=(255, 0, 0)  # Red rectangle
)
```

**Result**: Game continues with red rectangle placeholder instead of crashing.

---

### **Scenario 2: NoneType Attribute Access**

```python
# ❌ OLD WAY (crashes if player.hp is None):
current_hp = player.hp

# ✅ NEW WAY (returns default if None):
current_hp = SelfHealing.safe_get_attr(
    player, 
    "hp", 
    default=150, 
    context="Player HP check"
)
```

**Result**: Logs the error, returns 150, game continues.

---

### **Scenario 3: Manual Error Logging**

```python
# Log a custom error:
error_logger.log_error(
    error_type="ValidationError",
    error_message="Player speed exceeded max (actual: 15, max: 10)",
    line_number=245,
    is_fatal=False
)
```

**Result**: 
- Writes to `debug_log.txt`
- Shows orange panel on screen (5 seconds)
- Logs include timestamp and line number

---

### **Scenario 4: Exception Handling with Logging**

```python
try:
    risky_operation()
except Exception as e:
    # Log with context:
    error_logger.log_exception(e, context="Risky operation in game loop")
    # Game continues...
```

**Result**: Full stack trace logged to `debug_log.txt` with context.

---

## 📋 ErrorLogger Methods

```python
# Initialize (already done globally):
error_logger = ErrorLogger()

# Log a simple error:
error_logger.log_error("TypeError", "Invalid health value", line_number=100)

# Log an exception:
try:
    # code...
except Exception as e:
    error_logger.log_exception(e, "Loading assets")

# Get recent errors (for debugging):
recent = error_logger.get_recent_errors(max_age=10.0)  # Last 10 seconds
print(f"Errors in last 10s: {len(recent)}")

# Draw errors on screen (done automatically in main loop):
error_logger.draw_errors(screen, small_font)
```

---

## 🔄 SelfHealing Methods

```python
# Safe attribute access:
value = SelfHealing.safe_get_attr(object, "attribute_name", default=0)

# Safe image loading:
img = SelfHealing.safe_load_image("path.png", (64, 64), (255, 0, 0))

# Reset player/AI to defaults:
SelfHealing.safe_reset_player(player, ai, default_hp=150)

# Clean up sprite groups:
SelfHealing.safe_sprite_cleanup([sprite_group1, sprite_group2])
```

---

## 🧪 Running Tests

```bash
# Full test suite:
python3 test_qa_enhancements.py

# Expected output:
# 🎉 ALL TESTS PASSED! QA enhancements are ready!
# Result: 6/6 tests passed
```

---

## 📂 File Locations

| File | Purpose |
|------|---------|
| `pygame_fighting_game.py` | Main game with QA features |
| `debug_log.txt` | All errors logged here (auto-created) |
| `test_qa_enhancements.py` | Test suite (6 tests) |
| `QA_ENHANCEMENTS.md` | Full documentation (this file) |
| `QA_QUICK_REFERENCE.md` | This quick reference |

---

## 🐛 Debugging Checklist

**When something goes wrong:**

1. ✅ Check `debug_log.txt` (has timestamp + line number)
2. ✅ Look for on-screen error panels (orange = non-fatal)
3. ✅ Check console output for self-healing messages
4. ✅ Run test suite: `python3 test_qa_enhancements.py`
5. ✅ Verify FPS is 60 (not 1000+)

---

## 📊 Debug Log Format

```
2026-02-04 23:30:31 [ERROR] [2026-02-04 23:30:31.347] [NON-FATAL] TestError: This is a test error message (Line 123)
```

**Structure**:
- Timestamp (YYYY-MM-DD HH:MM:SS)
- Severity (ERROR, INFO, DEBUG)
- Error Type (e.g., TestError, NoneTypeError)
- Message (truncated to 50 chars on screen)
- Line Number (where it occurred)

---

## ⚡ Performance Tips

1. **Memory Cleanup**: Runs every 10 seconds automatically
2. **FPS Lock**: Set to 60 (prevents CPU spikes)
3. **Error Display**: Only shows errors from last 5 seconds
4. **Log File**: Grows over time (manually clear if > 1MB)

---

## 🚀 Adding New Error Recovery

**To add a new self-healing method:**

1. Open `pygame_fighting_game.py`
2. Find the `SelfHealing` class (~line 195)
3. Add your method:

```python
@staticmethod
def safe_new_operation(param1, param2, default_value):
    """
    Your self-healing logic here.
    
    Returns default_value if operation fails.
    Logs error to debug_log.txt.
    """
    try:
        # Your risky code here
        result = risky_function(param1, param2)
        return result
    except Exception as e:
        error_logger.log_exception(e, "New operation")
        return default_value
```

4. Run tests: `python3 test_qa_enhancements.py`

---

## ✅ Verification

**Is QA system active?**

```python
# Check if global error logger exists:
print(error_logger)  # Should print: <ErrorLogger instance>

# Check if debug log is created:
import os
print(os.path.exists("debug_log.txt"))  # Should print: True
```

---

## 🎯 Key Metrics

| Metric | Target | How to Verify |
|--------|--------|---------------|
| FPS | 60 | Watch on-screen FPS counter |
| Crash Rate | 0% | Play for 10 minutes |
| Memory Cleanup | Every 10s | Check debug_log.txt |
| Test Pass Rate | 6/6 | Run `test_qa_enhancements.py` |
| Error Display | 5s fadeout | Trigger test error, count seconds |

---

## 📞 Need Help?

1. Read [QA_ENHANCEMENTS.md](QA_ENHANCEMENTS.md) (full docs)
2. Check `debug_log.txt` (all errors logged here)
3. Run `python3 test_qa_enhancements.py` (verify system health)

---

**Last Updated**: February 2026  
**System Status**: ✅ ACTIVE (6/6 tests passing)
