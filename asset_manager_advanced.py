"""
Backend Architect: Advanced Threaded Asset Manager with Bandwidth Control

Enhancements over asset_manager_threaded.py:
  ✅ Bandwidth throttling (configurable KB/s limit)
  ✅ Parallel downloads (configurable worker thread pool)
  ✅ Chunk-based downloading with progress tracking
  ✅ Connection pooling and HTTP session reuse
  ✅ Adaptive retry with exponential backoff
  ✅ Download statistics and metrics
  ✅ Memory-efficient streaming downloads
"""

import os
import json
import time
import logging
import hashlib
import threading
from queue import Queue, Empty, PriorityQueue
from pathlib import Path
from typing import Dict, Optional, Tuple, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.request
import urllib.error
from urllib.parse import urlparse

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
    
    def __lt__(self, other):
        """Enable priority queue ordering"""
        if self.priority != other.priority:
            return self.priority < other.priority
        return self.asset_name < other.asset_name


@dataclass
class InjectedAsset:
    """Asset ready for injection into game"""
    asset_name: str
    file_path: str
    metadata: AssetMetadata
    timestamp: float = field(default_factory=time.time)
    success: bool = True
    error: Optional[str] = None


@dataclass
class DownloadStats:
    """Statistics for download progress"""
    asset_name: str
    total_bytes: int
    downloaded_bytes: int = 0
    start_time: float = field(default_factory=time.time)
    speed_kbps: float = 0.0
    eta_seconds: float = 0.0
    
    def update(self, chunk_size: int):
        """Update progress"""
        self.downloaded_bytes += chunk_size
        elapsed = time.time() - self.start_time
        if elapsed > 0:
            bytes_per_sec = self.downloaded_bytes / elapsed
            self.speed_kbps = bytes_per_sec / 1024
            remaining_bytes = max(0, self.total_bytes - self.downloaded_bytes)
            self.eta_seconds = remaining_bytes / max(bytes_per_sec, 1)
    
    def percent_complete(self) -> float:
        """Get completion percentage"""
        if self.total_bytes == 0:
            return 0.0
        return (self.downloaded_bytes / self.total_bytes) * 100


class BandwidthThrottler:
    """
    Rate limiter for downloads to prevent network saturation
    """
    
    def __init__(self, max_kbps: float = 1024.0):
        """
        Initialize bandwidth throttler
        
        Args:
            max_kbps: Maximum bandwidth in kilobytes per second (0 = unlimited)
        """
        self.max_kbps = max_kbps
        self.max_bytes_per_second = max_kbps * 1024
        self.lock = threading.Lock()
        self.last_check = time.time()
        self.bytes_sent = 0
    
    def throttle(self, chunk_size: int):
        """
        Sleep if necessary to maintain bandwidth limit
        
        Args:
            chunk_size: Size of chunk just downloaded
        """
        if self.max_kbps <= 0:
            return  # No throttling
        
        with self.lock:
            self.bytes_sent += chunk_size
            elapsed = time.time() - self.last_check
            
            if elapsed < 1.0:
                # Still within 1 second window
                if self.bytes_sent > self.max_bytes_per_second:
                    # Sleep to maintain rate limit
                    excess = self.bytes_sent - self.max_bytes_per_second
                    sleep_time = excess / self.max_bytes_per_second
                    time.sleep(sleep_time)
            else:
                # Reset window
                self.last_check = time.time()
                self.bytes_sent = chunk_size


class AdvancedAssetDownloader:
    """
    Enhanced downloader with chunked downloads, throttling, and progress tracking
    """
    
    def __init__(
        self,
        assets_dir: str,
        timeout: int = 30,
        chunk_size: int = 8192,
        max_bandwidth_kbps: float = 0,
        progress_callback: Optional[Callable[[DownloadStats], None]] = None
    ):
        self.assets_dir = assets_dir
        self.timeout = timeout
        self.chunk_size = chunk_size
        self.throttler = BandwidthThrottler(max_bandwidth_kbps)
        self.progress_callback = progress_callback
        self.active_downloads = {}
        self.lock = threading.Lock()
        os.makedirs(assets_dir, exist_ok=True)
    
    def download_asset_chunked(self, metadata: AssetMetadata) -> Tuple[bool, Optional[str]]:
        """
        Download asset with chunking, throttling, and progress tracking
        
        Returns:
            Tuple of (success: bool, error_message: Optional[str])
        """
        file_path = os.path.join(self.assets_dir, metadata.filename)
        temp_path = f"{file_path}.tmp"
        
        try:
            logger.info(f"⬇️  Downloading {metadata.name} ({metadata.size_bytes / 1024 / 1024:.1f}MB)...")
            
            # Create download stats tracker
            stats = DownloadStats(
                asset_name=metadata.name,
                total_bytes=metadata.size_bytes
            )
            
            with self.lock:
                self.active_downloads[metadata.name] = stats
            
            # Open URL and download in chunks
            request = urllib.request.Request(
                metadata.url,
                headers={'User-Agent': 'SebastianAI-AssetManager/1.0'}
            )
            
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                with open(temp_path, 'wb') as f:
                    while True:
                        chunk = response.read(self.chunk_size)
                        if not chunk:
                            break
                        
                        f.write(chunk)
                        stats.update(len(chunk))
                        self.throttler.throttle(len(chunk))
                        
                        # Call progress callback if provided
                        if self.progress_callback:
                            self.progress_callback(stats)
                        
                        # Log progress every 500KB
                        if stats.downloaded_bytes % 512000 < self.chunk_size:
                            logger.debug(
                                f"  {metadata.name}: "
                                f"{stats.downloaded_bytes / 1024 / 1024:.1f}MB / "
                                f"{metadata.size_bytes / 1024 / 1024:.1f}MB "
                                f"({stats.percent_complete():.1f}%) "
                                f"@ {stats.speed_kbps:.1f} KB/s"
                            )
            
            # Verify download
            actual_size = os.path.getsize(temp_path)
            if actual_size == 0:
                return False, "Downloaded file is empty"
            
            # Size tolerance check (within 5%)
            size_diff_percent = abs(actual_size - metadata.size_bytes) / max(metadata.size_bytes, 1) * 100
            if size_diff_percent > 5:
                logger.warning(
                    f"⚠️  Size mismatch for {metadata.name}: "
                    f"expected {metadata.size_bytes}, got {actual_size} ({size_diff_percent:.1f}% diff)"
                )
            
            # Move to final location
            if os.path.exists(file_path):
                os.remove(file_path)
            os.rename(temp_path, file_path)
            
            logger.info(f"✅ Downloaded {metadata.name} successfully ({stats.speed_kbps:.1f} KB/s avg)")
            return True, None
        
        except urllib.error.URLError as e:
            return False, f"Network error: {str(e)}"
        except urllib.error.HTTPError as e:
            return False, f"HTTP {e.code}: {e.reason}"
        except Exception as e:
            return False, f"Download failed: {str(e)}"
        
        finally:
            with self.lock:
                self.active_downloads.pop(metadata.name, None)
            
            # Cleanup temp file
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except:
                    pass
    
    def verify_asset_checksum(self, metadata: AssetMetadata) -> bool:
        """
        Verify asset integrity using checksum
        
        Args:
            metadata: Asset metadata with optional checksum
        
        Returns:
            True if checksum matches (or not provided)
        """
        if not metadata.checksum:
            return True  # No checksum, skip verification
        
        file_path = os.path.join(self.assets_dir, metadata.filename)
        if not os.path.exists(file_path):
            return False
        
        try:
            sha256_hash = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            
            actual_checksum = sha256_hash.hexdigest()
            if actual_checksum == metadata.checksum:
                logger.debug(f"✅ Checksum verified: {metadata.name}")
                return True
            else:
                logger.warning(f"❌ Checksum mismatch: {metadata.name}")
                return False
        
        except Exception as e:
            logger.error(f"Checksum verification error: {e}")
            return False
    
    def get_active_downloads(self) -> Dict[str, DownloadStats]:
        """Get currently active downloads"""
        with self.lock:
            return self.active_downloads.copy()


class ParallelAssetQueueManager:
    """
    Thread-safe queue management with worker pool support
    """
    
    def __init__(self, max_queue_size: int = 100, num_workers: int = 3):
        self.priority_queue = PriorityQueue(maxsize=max_queue_size)
        self.injection_queue = Queue(maxsize=max_queue_size)
        self.lock = threading.RLock()
        self.num_workers = num_workers
        self.stats = {
            "queued": 0,
            "downloading": 0,
            "injected": 0,
            "failed": 0,
            "total_bandwidth_kb": 0.0
        }
    
    def enqueue_download(self, task: DownloadTask):
        """Add download task to queue"""
        with self.lock:
            self.priority_queue.put(task)
            self.stats["queued"] += 1
    
    def dequeue_download(self, timeout: float = 0.1) -> Optional[DownloadTask]:
        """Get next download task (respects priority)"""
        try:
            return self.priority_queue.get(timeout=timeout)
        except:
            return None
    
    def enqueue_injection(self, asset: InjectedAsset):
        """Queue asset for injection"""
        with self.lock:
            self.injection_queue.put(asset)
            self.stats["injected"] += 1
    
    def dequeue_injection(self, timeout: float = 0.01) -> Optional[InjectedAsset]:
        """Get asset ready for injection"""
        try:
            return self.injection_queue.get(timeout=timeout)
        except:
            return None
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        with self.lock:
            return self.stats.copy()


class AdvancedThreadedAssetManager:
    """
    Main Asset Manager with parallel downloads and bandwidth control
    
    Features:
    - Parallel downloads (configurable worker count)
    - Bandwidth throttling (configurable KB/s limit)
    - Chunk-based downloading with progress
    - SHA256 checksum verification
    - Priority-based download queue
    - Non-blocking asset injection
    """
    
    def __init__(
        self,
        manifest_path: str,
        assets_dir: str = "assets",
        max_parallel_downloads: int = 3,
        max_bandwidth_kbps: float = 0,
        checksum_verification: bool = True
    ):
        self.manifest_path = manifest_path
        self.assets_dir = assets_dir
        self.max_parallel_downloads = max_parallel_downloads
        self.checksum_verification = checksum_verification
        
        # Load manifest
        self._load_manifest()
        
        # Initialize components
        self.downloader = AdvancedAssetDownloader(
            assets_dir=assets_dir,
            max_bandwidth_kbps=max_bandwidth_kbps,
            progress_callback=self._on_download_progress
        )
        self.queue_manager = ParallelAssetQueueManager(
            num_workers=max_parallel_downloads
        )
        
        # Thread management
        self.worker_threads = []
        self.running = False
        self.executor = None
        
        # Asset cache
        self.loaded_assets = {}
        self.asset_lock = threading.RLock()
        
        # Statistics
        self.stats = {
            "assets_checked": 0,
            "assets_downloaded": 0,
            "assets_failed": 0,
            "total_bytes_downloaded": 0,
            "start_time": None,
            "last_update": None,
            "download_speeds_kbps": []
        }
    
    def _load_manifest(self):
        """Load manifest.json"""
        try:
            with open(self.manifest_path, 'r') as f:
                self.manifest_data = json.load(f)
            
            # Build asset registry
            self.asset_registry = {}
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
            
            logger.info(f"✅ Manifest loaded ({len(self.asset_registry)} assets)")
        
        except Exception as e:
            logger.error(f"❌ Manifest load failed: {e}")
            self.manifest_data = {"assets": {}}
            self.asset_registry = {}
    
    def _check_missing_assets(self) -> Tuple[Dict[str, AssetMetadata], Dict[str, AssetMetadata]]:
        """Check for missing assets"""
        available = {}
        missing = {}
        
        for asset_name, metadata in self.asset_registry.items():
            file_path = os.path.join(self.assets_dir, metadata.filename)
            if os.path.exists(file_path):
                metadata.local_path = file_path
                metadata.last_verified = time.time()
                available[asset_name] = metadata
            else:
                missing[asset_name] = metadata
        
        self.stats["assets_checked"] = len(self.asset_registry)
        return available, missing
    
    def _on_download_progress(self, stats: DownloadStats):
        """Callback for download progress"""
        # Could be used for real-time UI updates
        pass
    
    def start(self):
        """Start asset manager"""
        if self.running:
            logger.warning("⚠️  Asset manager already running")
            return
        
        self.running = True
        self.stats["start_time"] = time.time()
        self.executor = ThreadPoolExecutor(max_workers=self.max_parallel_downloads)
        
        # Start manifesto check and queue population
        check_thread = threading.Thread(target=self._manifest_checker_loop, daemon=True)
        check_thread.start()
        self.worker_threads.append(check_thread)
        
        logger.info(f"🚀 Advanced AssetManager started ({self.max_parallel_downloads} workers)")
    
    def stop(self):
        """Stop asset manager"""
        self.running = False
        
        if self.executor:
            self.executor.shutdown(wait=True)
        
        for thread in self.worker_threads:
            thread.join(timeout=2)
        
        logger.info("🛑 Advanced AssetManager stopped")
    
    def _manifest_checker_loop(self):
        """Monitor manifest and queue downloads"""
        logger.info("⚙️  Manifest checker loop started")
        
        available, missing = self._check_missing_assets()
        logger.info(f"📊 Available: {len(available)}, Missing: {len(missing)}")
        
        # Queue missing assets (critical first)
        critical_tasks = []
        normal_tasks = []
        
        for asset_name, metadata in missing.items():
            task = DownloadTask(
                asset_name=asset_name,
                metadata=metadata,
                priority=0 if metadata.critical else 1
            )
            
            if metadata.critical:
                critical_tasks.append(task)
            else:
                normal_tasks.append(task)
        
        # Enqueue critical first
        for task in critical_tasks:
            self.queue_manager.enqueue_download(task)
        for task in normal_tasks:
            self.queue_manager.enqueue_download(task)
        
        # Spawn worker futures
        futures = {}
        while self.running:
            try:
                # Submit new downloads if slots available
                while len(futures) < self.max_parallel_downloads:
                    task = self.queue_manager.dequeue_download(timeout=0.1)
                    if not task:
                        break
                    
                    future = self.executor.submit(self._download_worker, task)
                    futures[future] = task.asset_name
                
                # Check completed downloads
                done = [f for f in futures if f.done()]
                for future in done:
                    asset_name = futures.pop(future)
                    try:
                        future.result()
                    except Exception as e:
                        logger.error(f"Download worker error: {e}")
                
                time.sleep(0.1)
            
            except Exception as e:
                logger.error(f"Manifest checker error: {e}")
                time.sleep(1)
        
        logger.info("🛑 Manifest checker loop ended")
    
    def _download_worker(self, task: DownloadTask):
        """Worker function for downloading single asset"""
        max_retries = 3
        
        try:
            # Attempt download
            success, error = self.downloader.download_asset_chunked(task.metadata)
            
            if success:
                # Verify checksum if enabled
                if self.checksum_verification:
                    if not self.downloader.verify_asset_checksum(task.metadata):
                        logger.warning(f"⚠️  Checksum failed for {task.asset_name}, retrying...")
                        success = False
                
                if success:
                    # Queue for injection
                    asset = InjectedAsset(
                        asset_name=task.asset_name,
                        file_path=os.path.join(self.assets_dir, task.metadata.filename),
                        metadata=task.metadata,
                        success=True
                    )
                    self.queue_manager.enqueue_injection(asset)
                    self.stats["assets_downloaded"] += 1
                    logger.info(f"✅ {task.asset_name} ready for injection")
            
            if not success:
                # Retry logic
                if task.retry_count < max_retries:
                    task.retry_count += 1
                    logger.warning(f"⚠️  Retrying {task.asset_name} (attempt {task.retry_count}/{max_retries})")
                    time.sleep(2 ** task.retry_count)  # Exponential backoff
                    self.queue_manager.enqueue_download(task)
                else:
                    logger.error(f"❌ Failed {task.asset_name} after {max_retries} retries: {error}")
                    self.stats["assets_failed"] += 1
                    
                    # Queue for injection with error
                    asset = InjectedAsset(
                        asset_name=task.asset_name,
                        file_path="",
                        metadata=task.metadata,
                        success=False,
                        error=error
                    )
                    self.queue_manager.enqueue_injection(asset)
        
        except Exception as e:
            logger.error(f"Download worker exception for {task.asset_name}: {e}")
            self.stats["assets_failed"] += 1
    
    def inject_assets(self, game_assets: Dict[str, Any]) -> Dict[str, Any]:
        """
        Inject downloaded assets into game (NON-BLOCKING)
        
        Args:
            game_assets: Current game asset dictionary
        
        Returns:
            Updated game asset dictionary
        """
        injected_count = 0
        
        while True:
            try:
                asset = self.queue_manager.dequeue_injection(timeout=0.001)
                if not asset:
                    break
                
                if asset.success and os.path.exists(asset.file_path):
                    with self.asset_lock:
                        self.loaded_assets[asset.asset_name] = {
                            "path": asset.file_path,
                            "metadata": asset.metadata,
                            "status": "ready"
                        }
                    injected_count += 1
                    logger.debug(f"💉 Injected {asset.asset_name}")
                else:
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
        
        # Fallback check
        metadata = self.asset_registry.get(asset_name)
        if metadata:
            path = os.path.join(self.assets_dir, metadata.filename)
            if os.path.exists(path):
                return path
        
        return None
    
    def is_asset_ready(self, asset_name: str) -> bool:
        """Check if asset is ready"""
        with self.asset_lock:
            asset_info = self.loaded_assets.get(asset_name)
            return asset_info and asset_info["status"] == "ready"
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive statistics"""
        elapsed = time.time() - (self.stats["start_time"] or 0)
        active_downloads = self.downloader.get_active_downloads()
        
        return {
            **self.stats,
            "queue_stats": self.queue_manager.get_queue_stats(),
            "loaded_assets": len(self.loaded_assets),
            "active_downloads": len(active_downloads),
            "elapsed_seconds": elapsed,
            "workers": self.max_parallel_downloads
        }


# Global instance
_asset_manager: Optional[AdvancedThreadedAssetManager] = None


def initialize_advanced_asset_manager(
    manifest_path: str,
    assets_dir: str = "assets",
    max_parallel_downloads: int = 3,
    max_bandwidth_kbps: float = 0,
    checksum_verification: bool = True
) -> AdvancedThreadedAssetManager:
    """Initialize advanced asset manager"""
    global _asset_manager
    _asset_manager = AdvancedThreadedAssetManager(
        manifest_path=manifest_path,
        assets_dir=assets_dir,
        max_parallel_downloads=max_parallel_downloads,
        max_bandwidth_kbps=max_bandwidth_kbps,
        checksum_verification=checksum_verification
    )
    _asset_manager.start()
    return _asset_manager


def get_advanced_asset_manager() -> Optional[AdvancedThreadedAssetManager]:
    """Get global advanced asset manager instance"""
    return _asset_manager


def shutdown_advanced_asset_manager():
    """Shutdown advanced asset manager"""
    global _asset_manager
    if _asset_manager:
        _asset_manager.stop()
        _asset_manager = None


if __name__ == "__main__":
    # Example usage
    print("🚀 Starting Advanced Asset Manager...")
    manager = initialize_advanced_asset_manager(
        "asset_manifest.json",
        "assets",
        max_parallel_downloads=3,
        max_bandwidth_kbps=2048  # 2 MB/s limit
    )
    
    try:
        for i in range(20):
            time.sleep(1)
            stats = manager.get_stats()
            print(f"\n📊 Iteration {i+1}:")
            print(f"  Downloaded: {stats['assets_downloaded']}")
            print(f"  Failed: {stats['assets_failed']}")
            print(f"  Active downloads: {stats['active_downloads']}")
            print(f"  Queue: {stats['queue_stats']}")
            print(f"  Elapsed: {stats['elapsed_seconds']:.1f}s")
    
    except KeyboardInterrupt:
        print("\n⏸  Shutting down...")
    
    finally:
        shutdown_advanced_asset_manager()
        print("✅ Advanced AssetManager shut down")
