# T3 OBS Usage Overlay

Show Claude Code and OpenAI Codex usage on a Twitch stream with a local OBS Browser Source. The pastel dark panel displays the percentage **used** in each provider’s five-hour and weekly windows.

![Overlay preview with sample percentages](preview.png)

## Set up on macOS

You need OBS Studio with Browser Source, Python 3.9+, and T3 Code with provider usage reporting enabled. Open T3 and sign in to the providers you want to show.

1. Download the [ZIP](https://github.com/Brodypen/t3-obs-usage-overlay/archive/refs/heads/main.zip) and extract it to a permanent folder, or clone this repository.
2. Open Terminal in the extracted folder and run `zsh install.command`. This installs a per-user launchd job called `local.t3.usage-overlay`. Only one installation can run at a time.
3. In OBS, select **Sources → + → Browser**. Enable **Local file** and pick **overlay.html** from that folder.
4. Set width to **520**, height to **240**, and click **OK**. Drag the panel to position it in your scene.

Keep T3 running so it can refresh its data. If you move the folder, rerun the installer and update the OBS source path.

## How it works

Every 15 seconds the exporter reads the session and weekly windows from `~/.t3/caches/claudeAgent.json` and `~/.t3/caches/codex.json`. The overlay reloads the numeric snapshot every 10 seconds. The footer shows the oldest available provider check. T3 controls when the underlying data updates. Readings older than 15 minutes are marked stale. A dash means a reading is missing or its reset time has passed.

No web server, API key, or Twitch login is needed. The generated usage.js file contains only percentages and timestamps and is ignored by Git. The preview uses fictional data. Anyone watching your stream can see the displayed percentages.

T3’s local cache format can change. If the panel stays blank, check that T3 itself shows usage, run `python3 export.py` from this directory, and refresh the OBS source. If the installer cannot write to a protected macOS folder, move the project to a development folder under your home directory and reinstall.

## Remove

Run `zsh uninstall.command` in the project folder to unload the updater and delete its launch configuration and snapshot. Remove the Browser Source in OBS.

Independent community project. MIT licensed.
