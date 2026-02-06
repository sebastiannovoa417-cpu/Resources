"""
DevOps Lead: ConfigManager Module

Purpose: Dynamic configuration management with runtime integrity validation
Features:
  ✅ Load config.json at startup
  ✅ Dynamic scaling - all vars pulled from config
  ✅ Integrity Guard - validates every 10 seconds
  ✅ Auto-restore - forces runtime changes back to config values
  ✅ Error Reporting - recreates missing config with defaults
  ✅ F1 Dashboard logging for alerts
"""

import os
import json
import logging
import threading
import time
from typing import Any, Dict, Optional, Tuple
from dataclasses import dataclass, asdict, field
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class GameSettings:
    """Game configuration data class"""
    # Combat Settings
    player_damage: int = 15
    ai_damage: int = 5
    player_hp: int = 100
    ai_hp: int = 100
    
    # Performance Settings
    target_fps: int = 120
    resolution_width: int = 1000
    resolution_height: int = 600
    vsync_enabled: bool = True
    enable_scanlines: bool = False
    
    # Graphics Settings
    theme: str = "zen_samurai"
    color_palette: str = "luxury_zen"
    particle_effects: bool = True
    motion_blur_enabled: bool = True
    depth_of_field: bool = True
    
    # Audio Settings
    music_volume: float = 0.7
    sfx_volume: float = 0.8
    
    # Gameplay Settings
    game_speed: float = 1.0
    difficulty: str = "medium"
    ai_aggression: float = 0.7
    
    # Debug Settings
    debug_mode: bool = False
    show_hitboxes: bool = False
    
    # Meta
    config_version: str = "1.0.0"
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())


class ConfigValidator:
    """Validates configuration values against constraints"""
    
    CONSTRAINTS = {
        # Combat: Reasonable damage values
        'player_damage': {'min': 1, 'max': 100, 'type': int},
        'ai_damage': {'min': 1, 'max': 100, 'type': int},
        'player_hp': {'min': 1, 'max': 500, 'type': int},
        'ai_hp': {'min': 1, 'max': 500, 'type': int},
        
        # Performance: FPS bounds
        'target_fps': {'min': 30, 'max': 240, 'type': int},
        'resolution_width': {'min': 640, 'max': 3840, 'type': int},
        'resolution_height': {'min': 480, 'max': 2160, 'type': int},
        
        # Game speed: 0.5x to 2.0x
        'game_speed': {'min': 0.5, 'max': 2.0, 'type': float},
        
        # Volumes: 0 to 1
        'music_volume': {'min': 0.0, 'max': 1.0, 'type': float},
        'sfx_volume': {'min': 0.0, 'max': 1.0, 'type': float},
        
        # AI aggression: 0 to 1
        'ai_aggression': {'min': 0.0, 'max': 1.0, 'type': float},
        
        # Boolean settings
        'vsync_enabled': {'type': bool},
        'enable_scanlines': {'type': bool},
        'particle_effects': {'type': bool},
        'motion_blur_enabled': {'type': bool},
        'depth_of_field': {'type': bool},
        'debug_mode': {'type': bool},
        'show_hitboxes': {'type': bool},
        
        # String settings
        'theme': {'type': str, 'allowed': ['zen_samurai', 'cyberpunk', 'classic']},
        'color_palette': {'type': str, 'allowed': ['luxury_zen', 'neon', 'retro']},
        'difficulty': {'type': str, 'allowed': ['easy', 'medium', 'hard', 'extreme']},
    }
    
    @classmethod
    def validate(cls, key: str, value: Any) -> Tuple[bool, Optional[str]]:
        """
        Validate a config value
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if key not in cls.CONSTRAINTS:
            return False, f"Unknown config key: {key}"
        
        constraint = cls.CONSTRAINTS[key]
        expected_type = constraint.get('type')
        
        # Type check
        if not isinstance(value, expected_type):
            return False, f"{key} must be {expected_type.__name__}, got {type(value).__name__}"
        
        # Allowed values check
        if 'allowed' in constraint:
            if value not in constraint['allowed']:
                return False, f"{key} must be one of {constraint['allowed']}, got {value}"
        
        # Range check
        if 'min' in constraint and value < constraint['min']:
            return False, f"{key} must be >= {constraint['min']}, got {value}"
        
        if 'max' in constraint and value > constraint['max']:
            return False, f"{key} must be <= {constraint['max']}, got {value}"
        
        return True, None


class ConfigManager:
    """
    Dynamic configuration manager with integrity validation
    
    Features:
    - Load config from JSON
    - Auto-create with defaults if missing
    - Background validation thread (every 10 seconds)
    - Force-restore of tampered values
    - Dashboard integration for alerts
    """
    
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.settings = GameSettings()
        self.original_settings = {}
        self.validation_thread = None
        self.running = False
        self.lock = threading.RLock()
        
        # Validation stats
        self.validation_stats = {
            "checks_performed": 0,
            "violations_detected": 0,
            "values_restored": 0,
            "last_check_time": None,
            "integrity_status": "UNKNOWN"
        }
        
        # Dashboard callback for alerts
        self.dashboard_callback = None
        
        # Load config at startup
        self._load_or_create_config()
    
    def _load_or_create_config(self):
        """Load config from file or create with defaults"""
        if os.path.exists(self.config_path):
            try:
                self._load_config()
                logger.info(f"✅ Config loaded: {self.config_path}")
            except Exception as e:
                logger.error(f"❌ Failed to load config: {e}")
                logger.info("   Creating backup and using defaults...")
                self._backup_and_reset()
        else:
            logger.warning(f"⚠️  Config not found: {self.config_path}")
            self._create_default_config()
            logger.info(f"✅ Created default config: {self.config_path}")
    
    def _load_config(self):
        """Load and parse config.json"""
        with open(self.config_path, 'r') as f:
            data = json.load(f)
        
        # Validate and load each setting
        for key, value in data.items():
            if hasattr(self.settings, key):
                is_valid, error = ConfigValidator.validate(key, value)
                if is_valid:
                    setattr(self.settings, key, value)
                else:
                    logger.warning(f"⚠️  Invalid config value: {error}, using default")
            else:
                logger.debug(f"Unknown config key: {key}")
        
        # Store original values for integrity checking
        self._snapshot_original_values()
    
    def _snapshot_original_values(self):
        """Create snapshot of current config values"""
        with self.lock:
            self.original_settings = asdict(self.settings).copy()
    
    def _create_default_config(self):
        """Create config.json with default Zen Samurai settings"""
        settings_dict = asdict(self.settings)
        settings_dict['last_updated'] = datetime.now().isoformat()
        
        with open(self.config_path, 'w') as f:
            json.dump(settings_dict, f, indent=2)
        
        self._snapshot_original_values()
    
    def _backup_and_reset(self):
        """Backup corrupted config and create new default"""
        if os.path.exists(self.config_path):
            backup_path = f"{self.config_path}.backup"
            try:
                os.rename(self.config_path, backup_path)
                logger.warning(f"💾 Backed up corrupted config to: {backup_path}")
            except Exception as e:
                logger.error(f"Failed to backup config: {e}")
        
        self._create_default_config()
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get config value (thread-safe)"""
        with self.lock:
            value = getattr(self.settings, key, default)
        return value
    
    def set(self, key: str, value: Any) -> Tuple[bool, Optional[str]]:
        """
        Set config value with validation
        
        Returns:
            Tuple of (success, error_message)
        """
        # Validate first
        is_valid, error = ConfigValidator.validate(key, value)
        if not is_valid:
            logger.warning(f"⚠️  Invalid config value: {error}")
            return False, error
        
        with self.lock:
            old_value = getattr(self.settings, key, None)
            setattr(self.settings, key, value)
        
        logger.info(f"✅ Config updated: {key} = {value} (was {old_value})")
        return True, None
    
    def save_to_file(self) -> bool:
        """Save current settings to config.json"""
        try:
            with self.lock:
                settings_dict = asdict(self.settings)
            
            settings_dict['last_updated'] = datetime.now().isoformat()
            
            # Write to temp file first (atomic write)
            temp_path = f"{self.config_path}.tmp"
            with open(temp_path, 'w') as f:
                json.dump(settings_dict, f, indent=2)
            
            # Move to target (atomic)
            os.replace(temp_path, self.config_path)
            logger.info(f"✅ Config saved: {self.config_path}")
            return True
        
        except Exception as e:
            logger.error(f"❌ Failed to save config: {e}")
            return False
    
    def start_integrity_guard(self, check_interval: int = 10):
        """
        Start background thread that validates config every N seconds
        
        Args:
            check_interval: Seconds between integrity checks (default 10)
        """
        if self.running:
            logger.warning("⚠️  Integrity guard already running")
            return
        
        self.running = True
        self.validation_thread = threading.Thread(
            target=self._integrity_loop,
            args=(check_interval,),
            daemon=True
        )
        self.validation_thread.start()
        logger.info(f"🛡️  Integrity Guard: STARTED (checks every {check_interval}s)")
    
    def stop_integrity_guard(self):
        """Stop the integrity guard thread"""
        self.running = False
        if self.validation_thread:
            self.validation_thread.join(timeout=5)
        logger.info("🛑 Integrity Guard: STOPPED")
    
    def _integrity_loop(self, check_interval: int):
        """Main integrity checking loop (runs on separate thread)"""
        logger.info("⚙️  Integrity Guard loop started")
        
        while self.running:
            try:
                time.sleep(check_interval)
                self._perform_integrity_check()
            except Exception as e:
                logger.error(f"Integrity check error: {e}")
                time.sleep(1)
    
    def _perform_integrity_check(self):
        """Check if any config values have been tampered with"""
        with self.lock:
            current_settings = asdict(self.settings)
        
        violations = []
        restored = []
        
        # Compare current values with originals
        for key, original_value in self.original_settings.items():
            current_value = current_settings.get(key)
            
            if current_value != original_value:
                violations.append({
                    'key': key,
                    'expected': original_value,
                    'found': current_value
                })
                
                # Force restore to original value
                with self.lock:
                    setattr(self.settings, key, original_value)
                
                restored.append(key)
                logger.warning(
                    f"🔒 Config integrity: {key} restored "
                    f"({current_value} → {original_value})"
                )
                
                # Report individual violation to dashboard callback
                if self.dashboard_callback:
                    try:
                        self.dashboard_callback(
                            parameter=key,
                            expected_value=original_value,
                            actual_value=current_value,
                            action="restored"
                        )
                    except Exception as e:
                        logger.error(f"Dashboard callback error for {key}: {e}")
        
        # Update stats
        with self.lock:
            self.validation_stats["checks_performed"] += 1
            self.validation_stats["violations_detected"] += len(violations)
            self.validation_stats["values_restored"] += len(restored)
            self.validation_stats["last_check_time"] = datetime.now().isoformat()
            self.validation_stats["integrity_status"] = (
                "CLEAN" if not violations else "VIOLATIONS_RESTORED"
            )
    
    def set_dashboard_callback(self, callback):
        """Register callback for dashboard alerts"""
        self.dashboard_callback = callback
        logger.info("✅ Dashboard callback registered")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get validation statistics"""
        with self.lock:
            return self.validation_stats.copy()
    
    def get_all_settings(self) -> Dict[str, Any]:
        """Get all current settings as dict"""
        with self.lock:
            return asdict(self.settings).copy()
    
    def get_original_settings(self) -> Dict[str, Any]:
        """Get original (config.json) settings"""
        with self.lock:
            return self.original_settings.copy()
    
    def reload_from_file(self) -> bool:
        """Reload config from file (discard runtime changes)"""
        try:
            self._load_config()
            logger.info("✅ Config reloaded from file")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to reload config: {e}")
            return False
    
    def reset_to_defaults(self) -> bool:
        """Reset all settings to defaults"""
        try:
            self.settings = GameSettings()
            self._snapshot_original_values()
            self.save_to_file()
            logger.info("✅ Config reset to defaults")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to reset config: {e}")
            return False


# Global instance
_config_manager: Optional[ConfigManager] = None


def initialize_config_manager(config_path: str = "config.json") -> ConfigManager:
    """Initialize global config manager"""
    global _config_manager
    _config_manager = ConfigManager(config_path)
    _config_manager.start_integrity_guard(check_interval=10)
    return _config_manager


def get_config_manager() -> Optional[ConfigManager]:
    """Get global config manager instance"""
    return _config_manager


def shutdown_config_manager():
    """Shutdown config manager"""
    global _config_manager
    if _config_manager:
        _config_manager.stop_integrity_guard()
        _config_manager = None


# Convenience functions
def get(key: str, default: Any = None) -> Any:
    """Get config value (convenience function)"""
    if _config_manager:
        return _config_manager.get(key, default)
    return default


def set(key: str, value: Any) -> Tuple[bool, Optional[str]]:
    """Set config value (convenience function)"""
    if _config_manager:
        return _config_manager.set(key, value)
    return False, "Config manager not initialized"


if __name__ == "__main__":
    # Example usage
    print("🚀 ConfigManager Demo\n")
    
    # Initialize
    config = initialize_config_manager("test_config.json")
    
    # Show current settings
    print("📋 Current Settings:")
    for key, value in config.get_all_settings().items():
        print(f"  {key}: {value}")
    
    # Modify a setting
    print("\n🔧 Modifying player_damage...")
    config.set("player_damage", 20)
    print(f"  player_damage now: {config.get('player_damage')}")
    
    # Check stats
    print("\n📊 Validation Stats:")
    for key, value in config.get_stats().items():
        print(f"  {key}: {value}")
    
    # Keep running to show integrity guard in action
    print("\n⏳ Running for 15 seconds (watch for integrity checks)...")
    time.sleep(15)
    
    # Show stats again
    print("\n📊 Final Stats:")
    for key, value in config.get_stats().items():
        print(f"  {key}: {value}")
    
    # Cleanup
    shutdown_config_manager()
    print("✅ Demo complete")
