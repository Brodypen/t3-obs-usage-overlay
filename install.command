#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
label=local.t3.usage-overlay
file="$HOME/Library/LaunchAgents/$label.plist"
mkdir -p "$HOME/Library/LaunchAgents"
python3 export.py
python3 - "$file" <<'PY'
import sys,plistlib,pathlib
with open(sys.argv[1],'wb') as f:
    plistlib.dump(dict(Label='local.t3.usage-overlay',ProgramArguments=[sys.executable,str(pathlib.Path('export.py').resolve())],RunAtLoad=True,StartInterval=15),f)
PY
launchctl bootout "gui/$UID/$label" 2>/dev/null || true
launchctl bootstrap "gui/$UID" "$file"
