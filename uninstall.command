#!/bin/zsh
set -e

SCRIPT_DIR="${0:A:h}"
cd "$SCRIPT_DIR" || { echo "Error: Could not change to script directory"; exit 1; }

label="local.t3.usage-overlay"
plist_file="$HOME/Library/LaunchAgents/$label.plist"

echo "Uninstalling usage-overlay..."

if [[ ! -f "$plist_file" ]]; then
  echo "✓ Already uninstalled (no plist found)"
  exit 0
fi

echo "Unloading service..."
if launchctl bootout "gui/$UID/$label" 2>/dev/null; then
  echo "✓ Service stopped"
else
  echo "Note: Service was not running or already unloaded"
fi

echo "Removing plist..."
if rm -f "$plist_file"; then
  echo "✓ Removed $plist_file"
fi

if [[ -f "usage.js" ]]; then
  rm -f usage.js
  echo "✓ Removed usage.js"
fi

echo ""
echo "✓ Successfully uninstalled usage-overlay"
echo "Logs remain at ~/.t3-usage-overlay.log if you need to review them"
