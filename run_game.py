#!/usr/bin/env python3
"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎮 ZEN SAMURAI: CLASSROOM BUSHIDO - Game Launcher
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Launches the pygame fighting game with automatic dependency installation
and macOS app integration.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import os
import sys
import subprocess
import pkg_resources
from pathlib import Path

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

SCRIPT_DIR = Path(__file__).resolve().parent
GAME_FILE = SCRIPT_DIR / "pygame_fighting_game.py"

REQUIRED_PACKAGES = {
    "pygame": "pygame>=2.5.0",
    "PIL": "pillow>=10.0.0",
    "bs4": "beautifulsoup4>=4.12.0",
    "requests": "requests>=2.31.0",
    "groq": "groq>=0.7.0",
}

OPTIONAL_PACKAGES = {
    "numba": "numba>=0.57.0",
    "numpy": "numpy>=1.21.0",
}

# ═══════════════════════════════════════════════════════════════════════════
# DEPENDENCY CHECKING
# ═══════════════════════════════════════════════════════════════════════════

def is_package_installed(package_name):
    """Check if a package is installed."""
    try:
        __import__(package_name)
        return True
    except ImportError:
        return False


def get_missing_packages():
    """Get list of missing required packages."""
    missing = []
    for module, spec in REQUIRED_PACKAGES.items():
        if not is_package_installed(module):
            missing.append(spec)
    return missing


def install_packages(packages):
    """Install packages using pip."""
    if not packages:
        return True
    
    print(f"\n📦 Installing {len(packages)} missing package(s)...")
    print("=" * 60)
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-q"] + packages,
            check=True,
            capture_output=True
        )
        print("✅ All packages installed successfully!\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install packages: {e}")
        return False


def check_and_install_dependencies():
    """Check for missing dependencies and install if needed."""
    missing = get_missing_packages()
    
    if missing:
        print("\n⚠️  Missing required packages:")
        for pkg in missing:
            print(f"   • {pkg}")
        
        if not install_packages(missing):
            print("\n❌ Failed to install dependencies. Exiting.")
            sys.exit(1)
    else:
        print("✅ All required packages are installed!")
    
    # Try to install optional packages (non-blocking)
    print("\n🔧 Checking optional packages for performance boost...")
    missing_optional = [
        spec for module, spec in OPTIONAL_PACKAGES.items()
        if not is_package_installed(module)
    ]
    
    if missing_optional:
        print(f"   Available: numba (JIT compilation for 10-100x speedup)")
        print(f"   Install: python3 -m pip install numba")
    else:
        print("✅ Performance packages installed (numba enabled)")


# ═══════════════════════════════════════════════════════════════════════════
# ASSET VALIDATION
# ═══════════════════════════════════════════════════════════════════════════

def check_assets():
    """Verify game assets exist or can be created."""
    print("\n📂 Checking game assets...")
    
    # List of required asset files
    assets = [
        "background.png",
        "player.png",
        "enemy.png",
        "desk.png",
        "teacher_desk.png",
        "chalkboard.png",
        "poster.png",
    ]
    
    missing_assets = []
    for asset in assets:
        asset_path = SCRIPT_DIR / asset
        if not asset_path.exists():
            missing_assets.append(asset)
    
    if missing_assets:
        print(f"\n⚠️  Missing asset files:")
        for asset in missing_assets:
            print(f"   • {asset}")
        print("\n💡 The game will attempt to use placeholder images.")
        print("   To improve visuals, add PNG files to the Resources folder.")
        return False
    else:
        print("✅ All game assets found!")
        return True


# ═══════════════════════════════════════════════════════════════════════════
# GAME LAUNCHER
# ═══════════════════════════════════════════════════════════════════════════

def launch_game():
    """Launch the pygame fighting game."""
    print("\n" + "=" * 60)
    print("🎮 LAUNCHING ZEN SAMURAI: CLASSROOM BUSHIDO")
    print("=" * 60)
    
    if not GAME_FILE.exists():
        print(f"\n❌ Game file not found: {GAME_FILE}")
        sys.exit(1)
    
    print(f"\n🚀 Starting game from: {GAME_FILE}")
    print("\n📊 Game Controls:")
    print("   Arrow Keys / WASD - Move")
    print("   Space - Jump")
    print("   K - Punch / Attack")
    print("   L - Kick")
    print("   U - Block")
    print("   P - Throw (with object)")
    print("   F1 - Toggle Performance Dashboard")
    print("   F2 - Toggle Stress Test Mode (5 AI + 2000 petals)")
    print("   F3 - Toggle Hitbox Viewer")
    print("   ESC - Exit Game")
    print("\n" + "=" * 60 + "\n")
    
    # Change to resources directory
    os.chdir(SCRIPT_DIR)
    
    # Launch the game
    try:
        subprocess.run([sys.executable, str(GAME_FILE)], check=False)
    except KeyboardInterrupt:
        print("\n\n👋 Game closed. Thanks for playing!")
    except Exception as e:
        print(f"\n❌ Error running game: {e}")
        sys.exit(1)


# ═══════════════════════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Main launcher logic."""
    print("\n" + "=" * 60)
    print("🎴 ZEN SAMURAI: CLASSROOM BUSHIDO LAUNCHER")
    print("=" * 60)
    
    # Step 1: Check and install dependencies
    print("\n[1/3] Checking dependencies...")
    check_and_install_dependencies()
    
    # Step 2: Verify assets
    print("\n[2/3] Checking assets...")
    check_assets()
    
    # Step 3: Launch game
    print("\n[3/3] Launching game...")
    launch_game()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Launcher interrupted.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Launcher error: {e}")
        sys.exit(1)
