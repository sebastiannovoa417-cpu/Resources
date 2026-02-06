#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_PATH="$PROJECT_DIR/dist/ZenSamuraiClassroomBushido.app"
DIST_DIR="$PROJECT_DIR/dist"

if [[ ! -d "$APP_PATH" ]]; then
  echo "App not found at: $APP_PATH"
  echo "Run ./build_mac_app.sh first."
  exit 1
fi

ZIP_OUT="$DIST_DIR/ZenSamurai-Classroom-Bushido-macOS.zip"
DMG_OUT="$DIST_DIR/ZenSamurai-Classroom-Bushido-macOS.dmg"

# Create ZIP
/bin/rm -f "$ZIP_OUT"
/usr/bin/ditto -c -k --sequesterRsrc --keepParent "$APP_PATH" "$ZIP_OUT"

echo "✅ ZIP created: $ZIP_OUT"

# Create DMG (if hdiutil available)
if command -v hdiutil >/dev/null 2>&1; then
  /bin/rm -f "$DMG_OUT"
  hdiutil create -volname "Zen Samurai: Classroom Bushido" -srcfolder "$APP_PATH" -ov -format UDZO "$DMG_OUT" >/dev/null
  echo "✅ DMG created: $DMG_OUT"
else
  echo "⚠️  hdiutil not available. DMG not created."
fi