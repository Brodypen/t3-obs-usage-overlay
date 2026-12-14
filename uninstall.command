#!/bin/zsh
cd "${0:A:h}" || exit 1
launchctl bootout "gui/$UID/local.t3.usage-overlay" 2>/dev/null || true
rm -f "$HOME/Library/LaunchAgents/local.t3.usage-overlay.plist" usage.js
