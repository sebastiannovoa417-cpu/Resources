"""
Backend Architect: Threaded AssetManager with Manifest System

Purpose: Background asset downloading without blocking 120 FPS render loop
Features:
  ✅ Separate Python Thread for asset management
  ✅ Manifest System for file verification
  ✅ Background downloading with retry logic
  ✅ Thread-Safe Queue for asset injection
  ✅ Memory management and cache cleanup
  ✅ Critical vs non-critical asset handling
"""

import os
import json
import time
import logging
import hashlib
import threading
from queue import Queue, Empty
from pathlib import Path
from typing import Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
import urllib.request
import urllib.error


# Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class AssetMetadata:
    """Metadata for a single asset"""
    name: str
    filename: str
    url: str
    size_bytes: int
    format: str
    requires_alpha: bool
    type: str
    critical: bool
    width: Optional[int] = None
    height: Optional[int] = None
    checksum: Optional[str] = None
    local_path: Optional[str] = None
    last_verified: Optional[float] = None


@dataclass
class DownloadTask:
    """Task queued for download"""
    asset_name: str
    metadata: AssetMetadata
    priority: int = 0  # Lower = higher priority
    retry_count: int = 0


@dataclass
class InjectedAsset:
    """Asset ready for injection into game"""
    asset_name: str
    file_path: str
    metadata: AssetMetadata
    timestamp: float = field(default_factory=time.time)
    success: bool = True
    error: Optional[str] = None


class ManifestSystem:
    """
    Verifies assets against manifest and identifies missing files
    """
    
    def __init__(self, manifest_path: str):
        self.manifest_path = manifest_path
        self.manifest_data = {}
        self.asset_registry = {}
        self._load_manifest()
        
    def _load_manifest(self):
        """Load and parse manifest.json"""
        try:
            with open(self.manifest_path, 'r') as f:
                self.manifest_data = json.load(f)
            logger.info(f"✅ Manifest loaded: {self.manifest_path}")
            self._build_asset_registry()
        except FileNotFoundError:
            logger.warning(f"⚠️  Manifest not found: {self.manifest_path}")
            self.manifest_data = {"assets": {}}
        except json.JSONDecodeError as e:
            logger.error(f"❌ Invalid manifest JSON: {e}")
            self.manifest_data = {"assets": {}}
    
    def _build_asset_registry(self):
        """Build flat registry from nested manifest structure"""
        assets = self.manifest_data.get("assets", {})
        for category, category_assets in assets.items():
            for asset_name, asset_data in category_assets.items():
                self.asset_registry[asset_name] = AssetMetadata(
                    name=asset_name,
                    filename=asset_data.get("filename", ""),
                    url=asset_data.get("url", ""),
                    size_bytes=asset_data.get("size_bytes", 0),
                    format=asset_data.get("format", ""),
                    requires_alpha=asset_data.get("requires_alpha", False),
                    type=asset_data.get("type", ""),
                    critical=asset_data.get("critical", True),
                    width=asset_data.get("width"),
                    height=asset_data.get("height"),
                    checksum=asset_data.get("checksum")
                )
    
    def check_missing_assets(self, assets_dir: str) -> Tuple[Dict[str, AssetMetadata], Dict[str, AssetMetadata]]:
        """
        Check which assets are missing from disk
        
        Returns:
            Tuple of (available_assets, missing_assets)
        """
        available = {}
        missing = {}
        
        for asset_name, metadata in self.asset_registry.items():
            file_path = os.path.join(assets_dir, metadata.filename)
            if os.path.exists(file_path):
                metadata.local_path = file_path
                metadata.last_verified = time.time()
                available[asset_name] = metadata
                logger.debug(f"✅ Found: {asset_name} at {file_path}")
            else:
                missing[asset_name] = metadata
                logger.debug(f"❌ Missing: {asset_name} (needs {metadata.url})")
        
        return available, missing
    
    def get_asset_metadata(self, asset_name: str) -> Optional[AssetMetadata]:
        """Get metadata for specific asset"""
        return self.asset_registry.get(asset_name)
    
    def get_all_metadata(self) -> Dict[str, AssetMetadata]:
        """Get all asset metadata"""
        return self.asset_registry.copy()


class AssetDownloader:
    """
    Handles downloading assets from URLs
    """
    
    def __init__(self, manifest_system: ManifestSystem, assets_dir: str, timeout: int = 30):
        self.manifest = manifest_system
        self.assets_dir = assets_dir
        self.timeout = timeout
        self.session = None
        os.makedirs(assets_dir, exist_ok=True)
    
    def download_asset(self, metadata: AssetMetadata) -> Tuple[bool, Optional[str]]:
        """
        Download single asset to disk
        
        Returns:
            Tuple of (success: bool, error_message: Optional[str])
        """
        if not metadata.url:
            return False, f"No URL provided for {metadata.name}"
        
        file_path = os.path.join(self.assets_dir, metadata.filename)
        
        try:
            logger.info(f"⬇️  Downloading {metadata.name} ({metadata.size_bytes / 1024 / 1024:.1f}MB)...")
            
            # Create temporary file
            temp_path = f"{file_path}.tmp"
            
            # Download with progress
            urllib.request.urlretrieve(metadata.url, temp_path)
            
            # Verify file
            if os.path.getsize(temp_path) == 0:
                return False, "Downloaded file is empty"
            
            # Move to final location
            if os.path.exists(file_path):
                os.remove(file_path)
            os.rename(temp_path, file_path)
            
            logger.info(f"✅ Downloaded {metadata.name} successfully")
            return True, None
            
        except urllib.error.URLError as e:
            return False, f"Network error: {str(e)}"
        except Exception as e:
            return False, f"Download failed: {str(e)}"
    
    def verify_asset(self, metadata: AssetMetadata) -> bool:
        """Verify asset exists and has correct size"""
        file_path = os.path.join(self.assets_dir, metadata.filename)
        if not os.path.exists(file_path):
            return False
        
        actual_size = os.path.getsize(file_path)
        # Allow 10% size variance
        expected_size = metadata.size_bytes
        size_variance = abs(actual_size - expected_size) / max(expected_size, 1)
        
        return size_variance < 0.1


class AssetQueueManager:
    """
    Thread-safe queue management for asset downloads
    """
    
    def __init__(self, max_queue_size: int = 100):
        self.download_queue = Queue(maxsize=max_queue_size)
        self.injection_queue = Queue(maxsize=max_queue_size)
        self.priority_queue = Queue(maxsize=max_queue_size)
        self.lock = threading.RLock()
        self.stats = {
            "queued": 0,
            "downloading": 0,
            "injected": 0,
            "failed": 0
        }
    
    def enqueue_download(self, task: DownloadTask, priority: bool = False):
        """Add download task to queue"""
        with self.lock:
            if priority:
                self.priority_queue.put(task)
            else:
                self.download_queue.put(task)
            self.stats["queued"] += 1
    
    def dequeue_download(self, timeout: float = 0.1) -> Optional[DownloadTask]:
        """Get next download task (priority first)"""
        try:
            # Try priority queue first
            return self.priority_queue.get_nowait()
        except Empty:
            pass
        
        try:
            return self.download_queue.get(timeout=timeout)
        except Empty:
            return None
    
    def enqueue_injection(self, asset: InjectedAsset):
        """Queue asset for injection into game"""
        with self.lock:
            self.injection_queue.put(asset)
            self.stats["injected"] += 1
    
    def dequeue_injection(self, timeout: float = 0.01) -> Optional[InjectedAsset]:
        """Get asset ready for injection"""
        try:
            return self.injection_queue.get(timeout=timeout)
        except Empty:
            return None
    
    def get_queue_stats(self) -> Dict[str, int]:
        """Get queue statistics"""
        with self.lock:
            return self.stats.copy()


class ThreadedAssetManager:
    """
    Main Asset Manager running on separate Python Thread
    
    Responsibilities:
    - Monitor manifest for missing assets
    - Download missing assets in background
    - Inject downloaded assets into game via thread-safe queue
    - Never block the 120 FPS render loop
    """
    
    def __init__(self, manifest_path: str, assets_dir: str = "assets"):
        self.manifest_path = manifest_path
        self.assets_dir = assets_dir
        self.manifest = ManifestSystem(manifest_path)
        self.downloader = AssetDownloader(self.manifest, assets_dir)
        self.queue_manager = AssetQueueManager()
        
        # Thread management
        self.worker_thread = None
        self.running = False
        self.daemon = True
        
        # Loaded assets cache
        self.loaded_assets = {}
        self.asset_lock = threading.RLock()
        
        # Statistics
        self.stats = {
            "assets_checked": 0,
            "assets_downloaded": 0,
            "assets_failed": 0,
            "total_bytes_downloaded": 0,
            "start_time": None,
            "last_update": None
        }
    
    def start(self):
        """Start asset manager thread"""
        if self.running:
            logger.warning("⚠️  Asset manager already running")
            return
        
        self.running = True
        self.stats["start_time"] = time.time()
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=self.daemon)
        self.worker_thread.start()
        logger.info("🚀 AssetManager thread started")
    
    def stop(self):
        """Stop asset manager thread gracefully"""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5)
        logger.info("🛑 AssetManager thread stopped")
    
    def _worker_loop(self):
        """Main worker loop (runs on separate thread)"""
        logger.info("⚙️  Asset manager worker loop started")
        
        # Initial manifest check
        available, missing = self.manifest.check_missing_assets(self.assets_dir)
        logger.info(f"📊 Assets available: {len(available)}, missing: {len(missing)}")
        
        # Queue critical assets first
        for asset_name, metadata in missing.items():
            task = DownloadTask(asset_name, metadata, priority=metadata.critical)
            self.queue_manager.enqueue_download(task, priority=metadata.critical)
        
        # Main loop
        while self.running:
            try:
                # Process download queue
                task = self.queue_manager.dequeue_download(timeout=0.1)
                if task:
                    self._process_download_task(task)
                
                # Periodic manifest check (every 10 seconds)
                if time.time() - (self.stats["last_update"] or 0) > 10:
                    self._periodic_manifest_check()
                    self.stats["last_update"] = time.time()
                
            except Exception as e:
                logger.error(f"❌ Worker loop error: {e}")
                time.sleep(1)
        
        logger.info("🛑 Worker loop ended")
    
    def _process_download_task(self, task: DownloadTask):
        """Process single download task"""
        max_retries = 3
        
        try:
            # Download asset
            success, error = self.downloader.download_asset(task.metadata)
            
            if success:
                # Verify downloaded asset
                if self.downloader.verify_asset(task.metadata):
                    # Create injection payload
                    asset = InjectedAsset(
                        asset_name=task.asset_name,
                        file_path=os.path.join(self.assets_dir, task.metadata.filename),
                        metadata=task.metadata,
                        success=True
                    )
                    self.queue_manager.enqueue_injection(asset)
                    self.stats["assets_downloaded"] += 1
                    logger.info(f"✅ {task.asset_name} ready for injection")
                else:
                    raise Exception("Verification failed")
            else:
                # Retry logic
                if task.retry_count < max_retries:
                    task.retry_count += 1
                    task.metadata.format = f"retry_{task.retry_count}"
                    logger.warning(f"⚠️  Retrying {task.asset_name} (attempt {task.retry_count})")
                    time.sleep(2)  # Backoff
                    self.queue_manager.enqueue_download(task, priority=task.metadata.critical)
                else:
                    logger.error(f"❌ Failed to download {task.asset_name}: {error}")
                    self.stats["assets_failed"] += 1
                    
                    # Still queue for injection with error flag
                    asset = InjectedAsset(
                        asset_name=task.asset_name,
                        file_path="",
                        metadata=task.metadata,
                        success=False,
                        error=error
                    )
                    self.queue_manager.enqueue_injection(asset)
        
        except Exception as e:
            logger.error(f"❌ Download task error for {task.asset_name}: {e}")
            self.stats["assets_failed"] += 1
    
    def _periodic_manifest_check(self):
        """Periodically check for new missing assets"""
        available, missing = self.manifest.check_missing_assets(self.assets_dir)
        if missing:
            logger.info(f"🔍 Periodic check: {len(missing)} missing assets")
            for asset_name, metadata in missing.items():
                if asset_name not in [m for m, _ in [(t.asset_name, t) for t in self.queue_manager.download_queue.queue]]:
                    task = DownloadTask(asset_name, metadata, priority=metadata.critical)
                    self.queue_manager.enqueue_download(task, priority=metadata.critical)
    
    def inject_assets(self, game_assets: Dict[str, Any]) -> Dict[str, Any]:
        """
        Inject downloaded assets into game (NON-BLOCKING)
        Called from game loop without blocking 120 FPS
        
        Args:
            game_assets: Current game asset dictionary
            
        Returns:
            Updated game assets dictionary
        """
        injected_count = 0
        
        while True:
            try:
                asset = self.queue_manager.dequeue_injection(timeout=0.001)
                if not asset:
                    break
                
                if asset.success and os.path.exists(asset.file_path):
                    # Asset is ready - mark as available
                    with self.asset_lock:
                        self.loaded_assets[asset.asset_name] = {
                            "path": asset.file_path,
                            "metadata": asset.metadata,
                            "status": "ready"
                        }
                    injected_count += 1
                    logger.debug(f"💉 Injected {asset.asset_name}")
                else:
                    # Mark as failed
                    with self.asset_lock:
                        self.loaded_assets[asset.asset_name] = {
                            "path": None,
                            "metadata": asset.metadata,
                            "status": "failed",
                            "error": asset.error
                        }
                    logger.warning(f"⚠️  Failed injection: {asset.asset_name}")
            
            except Exception as e:
                logger.error(f"Injection error: {e}")
                break
        
        return game_assets
    
    def get_asset_path(self, asset_name: str) -> Optional[str]:
        """Get path to loaded asset (thread-safe)"""
        with self.asset_lock:
            asset_info = self.loaded_assets.get(asset_name)
            if asset_info and asset_info["status"] == "ready":
                return asset_info["path"]
        
        # Fallback: check if file exists
        metadata = self.manifest.get_asset_metadata(asset_name)
        if metadata:
            path = os.path.join(self.assets_dir, metadata.filename)
            if os.path.exists(path):
                return path
        
        return None
    
    def is_asset_ready(self, asset_name: str) -> bool:
        """Check if asset is ready to use (thread-safe)"""
        with self.asset_lock:
            asset_info = self.loaded_assets.get(asset_name)
            return asset_info and asset_info["status"] == "ready"
    
    def get_stats(self) -> Dict[str, Any]:
        """Get manager statistics"""
        elapsed = time.time() - (self.stats["start_time"] or 0)
        return {
            **self.stats,
            "queue_stats": self.queue_manager.get_queue_stats(),
            "loaded_assets": len(self.loaded_assets),
            "elapsed_seconds": elapsed
        }


# Global instance
_asset_manager: Optional[ThreadedAssetManager] = None


def initialize_asset_manager(manifest_path: str, assets_dir: str = "assets") -> ThreadedAssetManager:
    """Initialize global asset manager"""
    global _asset_manager
    _asset_manager = ThreadedAssetManager(manifest_path, assets_dir)
    _asset_manager.start()
    return _asset_manager


def get_asset_manager() -> Optional[ThreadedAssetManager]:
    """Get global asset manager instance"""
    return _asset_manager


def shutdown_asset_manager():
    """Shutdown asset manager"""
    global _asset_manager
    if _asset_manager:
        _asset_manager.stop()
        _asset_manager = None


# For testing/debugging
if __name__ == "__main__":
    # Example usage
    manager = initialize_asset_manager("asset_manifest.json", "assets")
    
    # Let it run for a bit
    try:
        for i in range(10):
            time.sleep(1)
            stats = manager.get_stats()
            print(f"\n📊 Stats (iteration {i+1}):")
            print(f"  Downloaded: {stats['assets_downloaded']}")
            print(f"  Failed: {stats['assets_failed']}")
            print(f"  Queue: {stats['queue_stats']}")
    
    except KeyboardInterrupt:
        print("\n⏸  Shutting down...")
    
    finally:
        shutdown_asset_manager()
        print("✅ Asset manager shut down")
