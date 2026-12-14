"""Copy only numeric quota data from T3 into the OBS source directory."""
import fcntl
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path


def timestamp(value):
    """Require a time zone so the Mac's local offset cannot shift a reset."""
    if not isinstance(value, str):
        return None
    try:
        if value.endswith("Z"):
            value = value[:-1] + "+00:00"
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is not None:
            return int(dt.timestamp())
    except (ValueError, OSError, OverflowError):
        pass
    return None


def read(source):
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return {}

    limits = data.get("usageLimits") if isinstance(data, dict) else None
    windows = limits.get("windows") if isinstance(limits, dict) else None
    if not isinstance(windows, list):
        return {}

    result = {}
    for window in windows:
        if not isinstance(window, dict):
            continue
        key = window.get("kind")
        percent = window.get("usedPercent")
        if key not in ("session", "weekly") or type(percent) not in (int, float):
            continue
        reset = timestamp(window.get("resetsAt"))
        if reset is not None and 0 <= percent <= 100:
            result[key] = [round(percent, 1), reset]

    checked = timestamp(data.get("checkedAt"))
    if result and checked is not None:
        result["checked"] = checked
    return result


def export(cache, target):
    # Serialize the LaunchAgent and manual runs before reading either cache.
    # Lock this stable file rather than the snapshot being atomically replaced.
    with open(__file__, "rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        payload = [read(cache / name) for name in ("claudeAgent.json", "codex.json")]
        content = ("window.usage = " + json.dumps(payload, allow_nan=False) + ";\n").encode()
        try:
            if target.read_bytes() == content:
                return
        except FileNotFoundError:
            pass

        temp = tempfile.NamedTemporaryFile(dir=target.parent, prefix=".usage-", delete=False)
        try:
            with temp:
                temp.write(content)
            os.replace(temp.name, target)
        finally:
            Path(temp.name).unlink(missing_ok=True)


if __name__ == "__main__":
    export(Path.home() / ".t3" / "caches", Path(__file__).with_name("usage.js"))
