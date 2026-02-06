#!/usr/bin/env bash
set -euo pipefail

echo "🔐 Gatekeeper Status Check"

if ! command -v spctl >/dev/null 2>&1; then
  echo "spctl not found. This script must run on macOS."
  exit 1
fi

STATUS=$(spctl --status 2>/dev/null || true)

echo "Gatekeeper: $STATUS"

if echo "$STATUS" | grep -qi "assessments enabled"; then
  echo "✅ Gatekeeper is enabled (default and recommended)."
else
  echo "⚠️  Gatekeeper appears disabled. Consider enabling for safety:"
  echo "   sudo spctl --master-enable"
fi

APP_PATH="${1:-}"
if [[ -n "$APP_PATH" && -e "$APP_PATH" ]]; then
  echo "\n🔎 Checking quarantine flags on: $APP_PATH"
  xattr -l "$APP_PATH" 2>/dev/null || echo "No quarantine attributes found."
  echo "\nIf needed to allow launch:"
  echo "  xattr -d com.apple.quarantine \"$APP_PATH\""
fi

echo "\n✅ Gatekeeper check complete"