#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

ICON_PATH="$PROJECT_DIR/assets/app_icon.icns"
if [[ ! -f "$ICON_PATH" ]]; then
  echo "Missing icon: $ICON_PATH"
  echo "Add a high-quality .icns file at that path and re-run."
  exit 1
fi

python3 -m pip install --upgrade pyinstaller

python3 -m PyInstaller \
  --noconsole \
  --name "ZenSamuraiClassroomBushido" \
  --icon "$ICON_PATH" \
  --add-data "assets:assets" \
  --add-data "fonts:fonts" \
  --add-data "master_controller_config.json:." \
  pygame_fighting_game.py

APP_PATH="$PROJECT_DIR/dist/ZenSamuraiClassroomBushido.app"
PLIST_PATH="$APP_PATH/Contents/Info.plist"

if [[ -f "$PLIST_PATH" ]]; then
  plist_set() {
    local key="$1"
    local type="$2"
    local value="$3"
    /usr/libexec/PlistBuddy -c "Set :$key $value" "$PLIST_PATH" 2>/dev/null || \
      /usr/libexec/PlistBuddy -c "Add :$key $type $value" "$PLIST_PATH" 2>/dev/null || true
  }

  plist_set "CFBundleName" "string" "Zen Samurai: Classroom Bushido"
  plist_set "CFBundleDisplayName" "string" "Zen Samurai: Classroom Bushido"
  plist_set "CFBundleIdentifier" "string" "com.sebastian.zensamurai.classroombushido"
  plist_set "CFBundleShortVersionString" "string" "1.0.0"
  plist_set "CFBundleVersion" "string" "1.0.0"
  plist_set "NSHighResolutionCapable" "bool" "true"
  /usr/libexec/PlistBuddy -c "Add :NSAppTransportSecurity dict" "$PLIST_PATH" 2>/dev/null || true
  /usr/libexec/PlistBuddy -c "Add :NSAppTransportSecurity:NSAllowsArbitraryLoads bool true" "$PLIST_PATH" 2>/dev/null || true
  plist_set "NSHumanReadableCopyright" "string" "Sebastian Novoa"
fi

echo "Build complete. The app is in: $APP_PATH"
