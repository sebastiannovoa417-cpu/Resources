"""
Enhanced Asset Manager with Validation, Local Discovery, and Error Recovery
Smart system for loading game assets with automatic validation and user guidance.
"""

import os
import sys
from pathlib import Path
from PIL import Image
import pygame


def resource_path(relative_path: str) -> str:
    """Get absolute path for asset files."""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)


class AssetValidator:
    """Validates and converts image assets for game use."""
    
    REQUIRED_ASSETS = {
        'background.png': (1000, 600),
        'player.png': (64, 128),
        'enemy.png': (64, 128),
        'desk.png': (70, 30),
        'poster.png': (80, 50),
        'chalkboard.png': (200, 90),
        'teacher_desk.png': (90, 40)
    }
    
    @staticmethod
    def validate_png(filepath: str) -> bool:
        """Check if file is valid PNG format."""
        try:
            img = Image.open(filepath)
            return img.format == 'PNG'
        except Exception as e:
            print(f"❌ Invalid PNG: {filepath} - {e}")
            return False
    
    @staticmethod
    def check_dimensions(filepath: str, expected_width: int, expected_height: int) -> bool:
        """Check if image has correct dimensions (with 10% tolerance)."""
        try:
            img = Image.open(filepath)
            w, h = img.size
            # Allow ±10% tolerance
            w_ok = expected_width * 0.9 <= w <= expected_width * 1.1
            h_ok = expected_height * 0.9 <= h <= expected_height * 1.1
            return w_ok and h_ok
        except Exception as e:
            print(f"❌ Dimension check failed: {filepath} - {e}")
            return False
    
    @staticmethod
    def auto_convert_to_png(input_path: str, output_path: str) -> bool:
        """Convert JPG/BMP/other formats to PNG."""
        try:
            img = Image.open(input_path)
            # Convert RGBA if needed
            if img.mode != 'RGBA' and img.mode != 'RGB':
                img = img.convert('RGBA')
            img.save(output_path, 'PNG')
            print(f"✅ Converted {Path(input_path).name} → {Path(output_path).name}")
            return True
        except Exception as e:
            print(f"❌ Conversion failed: {e}")
            return False
    
    @staticmethod
    def auto_resize(filepath: str, target_width: int, target_height: int) -> bool:
        """Resize image to target dimensions and save."""
        try:
            img = Image.open(filepath)
            img_resized = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
            img_resized.save(filepath, 'PNG')
            print(f"✅ Resized {Path(filepath).name} to {target_width}×{target_height}")
            return True
        except Exception as e:
            print(f"❌ Resize failed: {e}")
            return False


class LocalAssetFinder:
    """Discovers available assets in common locations."""
    
    SEARCH_PATHS = [
        os.path.expanduser("~/Downloads"),
        os.path.expanduser("~/Desktop"),
        os.path.expanduser("~/Pictures"),
        os.path.expanduser("~/Documents"),
        os.getcwd(),
        os.path.dirname(os.path.abspath(__file__))
    ]
    
    @staticmethod
    def find_asset(filename: str) -> str:
        """Search for asset file in common locations."""
        for base_path in LocalAssetFinder.SEARCH_PATHS:
            if not os.path.exists(base_path):
                continue
            
            # Direct match
            filepath = os.path.join(base_path, filename)
            if os.path.isfile(filepath):
                print(f"✅ Found: {filepath}")
                return filepath
            
            # Search in assets/ subdirectory
            asset_dir = os.path.join(base_path, 'assets')
            if os.path.isdir(asset_dir):
                filepath = os.path.join(asset_dir, filename)
                if os.path.isfile(filepath):
                    print(f"✅ Found in assets/: {filepath}")
                    return filepath
        
        return None
    
    @staticmethod
    def find_all_png() -> dict:
        """Find all PNG files in search paths."""
        found_files = {}
        
        for base_path in LocalAssetFinder.SEARCH_PATHS:
            if not os.path.exists(base_path):
                continue
            
            for item in os.listdir(base_path):
                if item.lower().endswith('.png'):
                    filepath = os.path.join(base_path, item)
                    if os.path.isfile(filepath):
                        found_files[item] = filepath
        
        return found_files


class EnhancedAssetManager:
    """
    Smart asset loader with validation, auto-conversion, and error recovery.
    Prioritizes local assets, validates format/dimensions, auto-converts if needed.
    """
    
    def __init__(self, asset_dir: str = 'assets'):
        self.asset_dir = resource_path(asset_dir)
        self.validator = AssetValidator()
        self.finder = LocalAssetFinder()
        self.log_errors = []
        
        # Create assets directory if needed
        os.makedirs(self.asset_dir, exist_ok=True)
    
    def load_asset(self, filename: str, target_width: int = None, 
                   target_height: int = None, auto_convert: bool = True) -> str:
        """
        Load asset with smart discovery and validation.
        
        Returns:
            Filepath to valid asset, or None if not available
        """
        target_path = os.path.join(self.asset_dir, filename)
        
        # Already exists and valid?
        if os.path.isfile(target_path):
            if self.validator.validate_png(target_path):
                if target_width and target_height:
                    if not self.validator.check_dimensions(target_path, target_width, target_height):
                        print(f"⚠️  {filename} has wrong dimensions, resizing...")
                        self.validator.auto_resize(target_path, target_width, target_height)
                return target_path
        
        # Search for asset in common locations
        found_path = self.finder.find_asset(filename)
        
        if found_path:
            # Validate and copy to assets directory
            if self.validator.validate_png(found_path):
                # Already PNG - just copy
                import shutil
                shutil.copy2(found_path, target_path)
            elif auto_convert:
                # Try to convert
                if self.validator.auto_convert_to_png(found_path, target_path):
                    found_path = target_path
                else:
                    error_msg = f"Failed to convert {filename}"
                    self.log_errors.append(error_msg)
                    return None
            else:
                return None
            
            # Resize if needed
            if target_width and target_height:
                if not self.validator.check_dimensions(target_path, target_width, target_height):
                    self.validator.auto_resize(target_path, target_width, target_height)
            
            return target_path
        
        # Asset not found
        error_msg = f"Asset not found: {filename}"
        print(f"❌ {error_msg}")
        self.log_errors.append(error_msg)
        
        # Suggest search locations
        print(f"\n📍 Searched in:")
        for path in self.finder.SEARCH_PATHS:
            print(f"   - {path}")
        
        return None
    
    def get_missing_assets(self) -> list:
        """Return list of missing assets."""
        missing = []
        for filename in self.validator.REQUIRED_ASSETS.keys():
            filepath = os.path.join(self.asset_dir, filename)
            if not os.path.isfile(filepath):
                missing.append(filename)
        return missing
    
    def interactive_setup(self):
        """Interactive asset setup prompt."""
        missing = self.get_missing_assets()
        
        if not missing:
            print("✅ All assets found!")
            return
        
        print(f"\n⚠️  Missing {len(missing)} assets: {', '.join(missing)}")
        print("\n📁 Options:")
        print("1. Place images in ~/Downloads/ with correct names")
        print("2. Place images in ~/Desktop/ with correct names")
        print("3. Place images in Assets/ subfolder in this directory")
        print("\nSupported formats: PNG, JPG, BMP (will auto-convert)")
        print("\nExpected asset names:")
        for filename, (w, h) in self.validator.REQUIRED_ASSETS.items():
            print(f"  - {filename} ({w}×{h}px)")
        
        # Ask for custom path
        print("\nEnter custom asset folder path (or press Enter to skip):")
        custom_path = input("Path: ").strip()
        
        if custom_path and os.path.isdir(custom_path):
            for filename in missing:
                filepath = os.path.join(custom_path, filename)
                if os.path.isfile(filepath):
                    w, h = self.validator.REQUIRED_ASSETS[filename]
                    self.load_asset(filename, w, h)
    
    def print_error_log(self):
        """Print all logged errors."""
        if not self.log_errors:
            return
        
        print(f"\n⚠️  Asset Load Errors ({len(self.log_errors)}):")
        for error in self.log_errors:
            print(f"   - {error}")


def validate_all_assets(asset_dir: str = 'assets') -> dict:
    """
    Comprehensive asset validation report.
    
    Returns:
        Dictionary with validation status for each asset
    """
    manager = EnhancedAssetManager(asset_dir)
    report = {}
    
    for filename, (width, height) in manager.validator.REQUIRED_ASSETS.items():
        filepath = os.path.join(manager.asset_dir, filename)
        
        report[filename] = {
            'exists': os.path.isfile(filepath),
            'valid_png': False,
            'correct_dimensions': False,
            'path': filepath if os.path.isfile(filepath) else None
        }
        
        if os.path.isfile(filepath):
            report[filename]['valid_png'] = manager.validator.validate_png(filepath)
            if report[filename]['valid_png']:
                report[filename]['correct_dimensions'] = manager.validator.check_dimensions(
                    filepath, width, height
                )
    
    return report


if __name__ == '__main__':
    print("🎮 Game Asset Manager\n")
    
    # Show validation report
    report = validate_all_assets()
    
    print("📋 Asset Status:")
    all_good = True
    for filename, status in report.items():
        if status['exists'] and status['valid_png'] and status['correct_dimensions']:
            print(f"✅ {filename}")
        else:
            all_good = False
            print(f"❌ {filename}")
            if not status['exists']:
                print(f"   └─ Not found")
            elif not status['valid_png']:
                print(f"   └─ Invalid PNG format")
            elif not status['correct_dimensions']:
                print(f"   └─ Wrong dimensions")
    
    if all_good:
        print("\n✅ All assets ready!")
    else:
        print("\n⚠️  Some assets missing. Running interactive setup...\n")
        manager = EnhancedAssetManager()
        manager.interactive_setup()
