#!/bin/zsh
set -eu

SCRIPT_DIR="${0:A:h}"
cd "$SCRIPT_DIR" || { echo "Error: Could not change to script directory"; exit 1; }

export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

label="local.t3.usage-overlay"
plist_dir="$HOME/Library/LaunchAgents"
plist_file="$plist_dir/$label.plist"

echo "Installing usage-overlay..."

if [[ ! -f "export.py" ]]; then
  echo "Error: export.py not found in $SCRIPT_DIR"
  exit 1
fi

mkdir -p "$plist_dir" || { echo "Error: Could not create LaunchAgents directory"; exit 1; }

echo "Running export script..."
if ! python3 export.py; then
  echo "Export failed. Check Python 3.9+ and write access to the installation folder." >&2
  exit 1
fi

echo "Generating LaunchAgent plist..."
python3 - "$plist_file" "$SCRIPT_DIR" <<'PY'
import sys, plistlib, os

plist_path = sys.argv[1]
script_dir = sys.argv[2]
export_py_path = os.path.join(script_dir, "export.py")

plist_config = {
    "Label": "local.t3.usage-overlay",
    "ProgramArguments": [sys.executable, export_py_path],
    "RunAtLoad": True,
    "StartInterval": 15,
    "StandardErrorPath": os.path.expanduser("~/.t3-usage-overlay.log"),
}

try:
    with open(plist_path, 'wb') as f:
        plistlib.dump(plist_config, f)
    print(f"✓ Plist written to {plist_path}")
except Exception as e:
    print(f"Error writing plist: {e}", file=sys.stderr)
    sys.exit(1)
PY

echo "Registering with launchctl..."
if launchctl bootout "gui/$UID/$label" 2>/dev/null; then
  echo "✓ Unloaded previous instance"
fi

if launchctl bootstrap "gui/$UID" "$plist_file"; then
  echo "✓ Successfully installed usage-overlay"
  echo ""
  echo "Installation complete! The service will start monitoring shortly."
  echo "View logs: tail -f ~/.t3-usage-overlay.log"
else
  echo "Error: Failed to register service with launchctl"
  exit 1
fi
