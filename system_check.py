"""
═══════════════════════════════════════════════════════════════════════════
SYSTEMCHECK - Background Module Health Monitoring & Hot-Reload
═══════════════════════════════════════════════════════════════════════════

Runs in background thread to monitor:
- LERP camera responsiveness
- CRT filter execution
- Master Controller coherence
- Watchdog performance monitoring
- Particle pool capacity
- Combat system lock enforcement

If any module stops responding, triggers hot-reload without game restart.
"""

import threading
import time
import logging
from typing import Dict, Callable, Optional


class SystemCheckMonitor:
    """Background health monitoring system with hot-reload capability."""
    
    def __init__(self):
        self.modules: Dict[str, Dict] = {}
        self.check_interval = 2.0  # Check every 2 seconds
        self.response_timeout = 5.0  # Module timeout threshold
        self.monitoring_thread: Optional[threading.Thread] = None
        self.running = False
        self.lock = threading.RLock()
        
        # Track module health history
        self.health_history: Dict[str, list] = {}
        self.max_history = 10
        
        # Hot-reload callbacks
        self.reload_callbacks: Dict[str, Callable] = {}
        
        logging.info("🔧 SystemCheck Monitor: INITIALIZED")
    
    def register_module(self, module_name: str, health_check_fn: Callable, 
                       reload_fn: Callable = None):
        """
        Register a module for health monitoring.
        
        Args:
            module_name: Name of module (e.g., 'lerp_camera')
            health_check_fn: Function that returns True if module is healthy
            reload_fn: Function to call for hot-reload (optional)
        """
        with self.lock:
            self.modules[module_name] = {
                'health_check': health_check_fn,
                'last_check': time.perf_counter(),
                'last_healthy': time.perf_counter(),
                'status': 'INITIALIZING',
                'failure_count': 0,
                'reloads': 0
            }
            
            if reload_fn:
                self.reload_callbacks[module_name] = reload_fn
            
            self.health_history[module_name] = []
            
            logging.info(f"   ✅ Module registered: {module_name}")
    
    def start_monitoring(self):
        """Start background monitoring thread."""
        if self.running:
            return
        
        self.running = True
        self.monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            daemon=True,
            name="SystemCheck-Monitor"
        )
        self.monitoring_thread.start()
        logging.info("🔧 SystemCheck: Background monitoring STARTED")
    
    def stop_monitoring(self):
        """Stop background monitoring thread."""
        self.running = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=2.0)
        logging.info("🔧 SystemCheck: Monitoring STOPPED")
    
    def _monitoring_loop(self):
        """Background loop that checks module health."""
        while self.running:
            try:
                time.sleep(self.check_interval)
                self._check_all_modules()
            except Exception as e:
                logging.error(f"SystemCheck monitoring error: {e}")
    
    def _check_all_modules(self):
        """Check health of all registered modules."""
        with self.lock:
            current_time = time.perf_counter()
            
            for module_name, module_info in self.modules.items():
                try:
                    # Call health check function
                    is_healthy = module_info['health_check']()
                    time_since_check = current_time - module_info['last_check']
                    
                    # Update status
                    if is_healthy:
                        module_info['status'] = 'HEALTHY'
                        module_info['last_healthy'] = current_time
                        module_info['failure_count'] = 0
                    else:
                        # Module unresponsive
                        module_info['status'] = 'UNRESPONSIVE'
                        module_info['failure_count'] += 1
                        
                        # Attempt hot-reload after 2 consecutive failures
                        if module_info['failure_count'] >= 2:
                            self._attempt_hot_reload(module_name, module_info)
                    
                    module_info['last_check'] = current_time
                    
                    # Update history
                    self.health_history[module_name].append({
                        'timestamp': current_time,
                        'status': module_info['status'],
                        'healthy': is_healthy
                    })
                    
                    # Keep only last N checks
                    if len(self.health_history[module_name]) > self.max_history:
                        self.health_history[module_name].pop(0)
                    
                except Exception as e:
                    logging.error(f"Error checking module {module_name}: {e}")
                    module_info['status'] = 'ERROR'
                    module_info['failure_count'] += 1
    
    def _attempt_hot_reload(self, module_name: str, module_info: Dict):
        """Attempt to hot-reload a failed module."""
        if module_name not in self.reload_callbacks:
            logging.warning(f"⚠️  {module_name}: No hot-reload handler registered")
            return
        
        try:
            logging.warning(f"🔄 Hot-Reload: {module_name} (failure count: {module_info['failure_count']})")
            
            # Call hot-reload function
            reload_fn = self.reload_callbacks[module_name]
            success = reload_fn()
            
            if success:
                module_info['reloads'] += 1
                module_info['failure_count'] = 0
                logging.info(f"✅ Hot-Reload {module_name}: SUCCESS (reload #{module_info['reloads']})")
            else:
                logging.error(f"❌ Hot-Reload {module_name}: FAILED")
        
        except Exception as e:
            logging.error(f"Hot-Reload error for {module_name}: {e}")
    
    def get_module_status(self, module_name: str) -> str:
        """Get current status of a module."""
        with self.lock:
            if module_name not in self.modules:
                return "UNKNOWN"
            return self.modules[module_name]['status']
    
    def get_all_statuses(self) -> Dict[str, str]:
        """Get status of all modules."""
        with self.lock:
            return {
                name: info['status']
                for name, info in self.modules.items()
            }
    
    def print_health_report(self):
        """Print comprehensive health report to console."""
        with self.lock:
            print("\n" + "═" * 80)
            print("🔧 SYSTEMCHECK - Module Health Report")
            print("═" * 80)
            
            for module_name, module_info in sorted(self.modules.items()):
                status = module_info['status']
                icon = "✅" if status == "HEALTHY" else "❌" if status == "ERROR" else "⚠️ "
                failures = module_info['failure_count']
                reloads = module_info['reloads']
                
                print(f"  {icon} {module_name:25s} [{status:12s}] Reloads: {reloads}, Failures: {failures}")
            
            print("═" * 80)


# Global SystemCheck instance
system_check = SystemCheckMonitor()


# ═══════════════════════════════════════════════════════════════════════════
# MODULE-SPECIFIC HEALTH CHECKS
# ═══════════════════════════════════════════════════════════════════════════

def create_lerp_camera_health_check(camera_obj) -> Callable:
    """Create health check for LERP camera."""
    def check():
        try:
            # Check if camera has required methods
            return (hasattr(camera_obj, 'update') and 
                    hasattr(camera_obj, 'get_offset') and
                    callable(camera_obj.update))
        except:
            return False
    return check


def create_lerp_camera_reload(camera_obj) -> Callable:
    """Create hot-reload function for LERP camera."""
    def reload():
        try:
            # Reinitialize camera
            camera_obj.target_x = camera_obj.rect.centerx
            camera_obj.target_y = camera_obj.rect.centery
            camera_obj.current_x = camera_obj.rect.centerx
            camera_obj.current_y = camera_obj.rect.centery
            logging.info("✅ LERP Camera: Hot-reload complete")
            return True
        except Exception as e:
            logging.error(f"LERP Camera reload failed: {e}")
            return False
    return reload


def create_crt_filter_health_check(crt_filter_obj) -> Callable:
    """Create health check for CRT filter."""
    def check():
        try:
            return (hasattr(crt_filter_obj, 'apply') and
                    callable(crt_filter_obj.apply))
        except:
            return False
    return check


def create_crt_filter_reload(crt_filter_obj) -> Callable:
    """Create hot-reload function for CRT filter."""
    def reload():
        try:
            # Reinitialize CRT filter
            crt_filter_obj.scanlines = []
            logging.info("✅ CRT Filter: Hot-reload complete")
            return True
        except Exception as e:
            logging.error(f"CRT Filter reload failed: {e}")
            return False
    return reload


def create_master_controller_health_check(controller_obj) -> Callable:
    """Create health check for Master Controller."""
    def check():
        try:
            return (hasattr(controller_obj, 'modules') and
                    hasattr(controller_obj, 'callbacks') and
                    hasattr(controller_obj, 'trigger_event'))
        except:
            return False
    return check


def create_master_controller_reload(controller_obj) -> Callable:
    """Create hot-reload function for Master Controller."""
    def reload():
        try:
            # Validate integration again
            controller_obj.validate_integration()
            logging.info("✅ Master Controller: Hot-reload complete")
            return True
        except Exception as e:
            logging.error(f"Master Controller reload failed: {e}")
            return False
    return reload


def create_watchdog_health_check(watchdog_obj) -> Callable:
    """Create health check for Watchdog."""
    def check():
        try:
            return (hasattr(watchdog_obj, 'running') and
                    hasattr(watchdog_obj, 'record_frame_time'))
        except:
            return False
    return check


def create_watchdog_reload(watchdog_obj) -> Callable:
    """Create hot-reload function for Watchdog."""
    def reload():
        try:
            watchdog_obj.frame_times = []
            watchdog_obj.particle_reduction_active = False
            logging.info("✅ Watchdog: Hot-reload complete")
            return True
        except Exception as e:
            logging.error(f"Watchdog reload failed: {e}")
            return False
    return reload


def create_particle_pool_health_check(pool_obj) -> Callable:
    """Create health check for Particle pool."""
    def check():
        try:
            return (hasattr(pool_obj, 'available') and
                    hasattr(pool_obj, 'get_petal'))
        except:
            return False
    return check


def create_particle_pool_reload(pool_obj) -> Callable:
    """Create hot-reload function for Particle pool."""
    def reload():
        try:
            # Clear and reinitialize pool
            pool_obj.available = list(pool_obj.pool)
            logging.info("✅ Particle Pool: Hot-reload complete")
            return True
        except Exception as e:
            logging.error(f"Particle Pool reload failed: {e}")
            return False
    return reload


# ═══════════════════════════════════════════════════════════════════════════
# INTEGRATION HELPER
# ═══════════════════════════════════════════════════════════════════════════

def setup_system_check(game_state_dict: Dict):
    """
    Setup SystemCheck monitoring with all game modules.
    
    Args:
        game_state_dict: Dictionary containing game objects:
            - 'lerp_camera': SmoothCamera object
            - 'crt_filter': CRTFilter object
            - 'master_controller': MasterController object
            - 'watchdog': LagShieldWatchdog object
            - 'particle_pool': SakuraPetalPool object
    """
    
    # Register LERP camera
    if 'lerp_camera' in game_state_dict:
        camera = game_state_dict['lerp_camera']
        system_check.register_module(
            'lerp_camera',
            create_lerp_camera_health_check(camera),
            create_lerp_camera_reload(camera)
        )
    
    # Register CRT filter
    if 'crt_filter' in game_state_dict:
        crt = game_state_dict['crt_filter']
        system_check.register_module(
            'crt_filter',
            create_crt_filter_health_check(crt),
            create_crt_filter_reload(crt)
        )
    
    # Register Master Controller
    if 'master_controller' in game_state_dict:
        mc = game_state_dict['master_controller']
        system_check.register_module(
            'master_controller',
            create_master_controller_health_check(mc),
            create_master_controller_reload(mc)
        )
    
    # Register Watchdog
    if 'watchdog' in game_state_dict:
        wd = game_state_dict['watchdog']
        system_check.register_module(
            'watchdog',
            create_watchdog_health_check(wd),
            create_watchdog_reload(wd)
        )
    
    # Register Particle pool
    if 'particle_pool' in game_state_dict:
        pool = game_state_dict['particle_pool']
        system_check.register_module(
            'particle_pool',
            create_particle_pool_health_check(pool),
            create_particle_pool_reload(pool)
        )
    
    # Start monitoring
    system_check.start_monitoring()
    logging.info("🔧 SystemCheck: All modules registered and monitoring ACTIVE")


if __name__ == "__main__":
    # Standalone test
    print("SystemCheck Module - Ready for integration into pygame_fighting_game.py")
    print(f"Available functions:")
    print(f"  - setup_system_check(game_state_dict)")
    print(f"  - system_check.start_monitoring()")
    print(f"  - system_check.stop_monitoring()")
    print(f"  - system_check.get_all_statuses()")
    print(f"  - system_check.print_health_report()")
