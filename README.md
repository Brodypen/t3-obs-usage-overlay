<div align="center">

# T3 OBS Usage Overlay

**Show your Claude and Codex limits on stream.**

[![Animated demo of the pastel Claude and Codex meters filling with sample data](media/demo.gif)](https://github.com/Brodypen/t3-obs-usage-overlay/raw/refs/heads/main/media/demo.mp4)

[**Download for macOS**](https://github.com/Brodypen/t3-obs-usage-overlay/archive/refs/heads/main.zip)　·　[**Watch in 1080p**](https://github.com/Brodypen/t3-obs-usage-overlay/raw/refs/heads/main/media/demo.mp4)　·　[**Setup**](#setup)　·　[**Refresh timing**](#refresh-timing)

</div>

Add a compact panel to your Twitch stream or recording with one OBS Browser Source. Each bar shows the **percentage used** of a five-hour or weekly allowance. At 67% used, you have 33% left in that window.

The demo uses animated sample readings. Your overlay shows the latest values T3 Code has saved.

## Setup

You’ll need **macOS**, **Python 3.9+**, **OBS Studio** with Browser Source, and **T3 Code**. Open T3 and check **Usage → Limits** for the providers you want to display.

### 1 · Install the local updater

Extract the ZIP to a permanent folder and run `zsh install.command` in Terminal from that folder. Or install with Git directly from Terminal using the commands below.

```sh
git clone https://github.com/Brodypen/t3-obs-usage-overlay.git
cd t3-obs-usage-overlay
zsh install.command
```

This creates a per-user macOS LaunchAgent named `local.t3.usage-overlay`. It starts at login. Only one installation can run per user.

### 2 · Add the panel to OBS

Choose your scene, then **Sources → + → Browser**. Name it **T3 Usage** and apply these settings.

| Browser Source setting | Value |
| --- | --- |
| Local file | Enabled |
| File | `overlay.html` in the installation folder |
| Width | 520 px |
| Height | 240 px |

Click **OK**. Drag the panel into place and lock the source. The corners are transparent. For a 1920 × 1080 scene, try **X 32, Y 822** for a lower-left placement.

## Customize your overlay

Open **[settings.html](settings.html)** in a browser from the downloaded folder. Overlay Studio uses fictional data, so you can try options without showing your account activity.

![Overlay Studio with sample percentages and appearance controls](media/studio.png)

| Control | Choices |
| --- | --- |
| Theme | Dusk, Mint or Mono |
| Providers | Both, Claude only or Codex only |
| Percentage | Used or remaining. The bars follow your selection. |
| Layout | Standard **520 × 240** or compact **520 × 166** |
| Reset timers | Show the time until each individual limit resets |

Choose **Download settings.js**. Move the downloaded file beside `overlay.html`, replacing the previous `settings.js` if present. Keep the exact filename. In OBS, update the Browser Source height if needed and refresh the source. To restore defaults, remove `settings.js` and refresh.

Meters turn amber at **90% used**, including when showing the remaining allowance. The overlay respects the browser’s reduced-motion preference.

> Already installed? Update the files in your existing folder, rerun `zsh install.command`, and refresh the existing OBS source. You can keep your scene and settings.

## Refresh timing

**“T3 checked 2 min ago”** means the older of the available provider checks happened two minutes ago. It’s normal for the same reading to stay on screen between checks.

| Stage | When it runs |
| --- | --- |
| T3 Code checks providers | About every 5 minutes by default in the tested build. Timing can vary with settings and activity. |
| Local updater reads T3’s cache | Every 15 seconds while your Mac is awake |
| OBS panel reads the snapshot | Every 10 seconds while the source is loaded |

Once T3 writes a new reading, allow roughly **25 seconds** for it to appear. A session reset can happen before the next check.

## Troubleshooting

| What you see | What to check |
| --- | --- |
| **—** | The reading is missing or its reset time has passed. Check the provider in T3 and wait for the next refresh. |
| **Partial data** | Only some visible windows have readings. Available meters keep working. |
| **Check time unknown** | T3 supplied a reading without a usable check timestamp. |
| **Stale** | A check is at least 15 minutes old. Reopen T3, then check **Usage → Limits**. |
| **Waiting for fresh T3 data** | Run `python3 export.py` in the install folder, then refresh the OBS source. |
| **Blank after moving the folder** | Rerun the installer and update the local file path in OBS. |

## What stays local

The exporter reads `~/.t3/caches/claudeAgent.json` and `~/.t3/caches/codex.json`. It copies only numeric percentages and timestamps into a Git-ignored `usage.js` file. The overlay requires no API keys, Twitch login, or web server. Viewers see the percentages you put on screen.

T3’s internal cache format may change between versions. This independent project is licensed under [MIT](LICENSE).

## Development

Check the animation loop with `python3 tests/check_loop.py` (requires FFmpeg). Run the exporter tests with `python3 -B -m unittest discover -s tests`. For the browser checks, install Node.js 22+ and Chrome, then run the following from the project folder. These tests use a temporary folder and fictional data.

```sh
npm install --no-save --no-package-lock puppeteer-core@26.1.0
node tests/browser.cjs
```

Set `CHROME` to your Chrome executable if it’s outside the usual macOS location. The exporter and OBS source do not require Node.js.

## Uninstall

Run `zsh uninstall.command` in the installation folder to remove the updater and its snapshot. Remove the Browser Source from OBS, then delete the folder if desired.
