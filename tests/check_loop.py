"""Check the demo's opening and loop for a one-frame jump. Requires FFmpeg."""
import subprocess
from pathlib import Path

for extension, expected in (("gif", 120), ("mp4", 240)):
    source = Path(__file__).resolve().parents[1] / "media" / ("demo." + extension)
    pixels = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(source), "-vf", "scale=160:90,format=gray",
        "-fps_mode", "passthrough", "-f", "rawvideo", "-",
    ])
    size = 160 * 90
    if len(pixels) != size * expected:
        raise ValueError(f"Unexpected frame count for {source.name}")
    for index in (0, 1):
        previous = pixels[-size:] if index == 0 else pixels[:size]
        current = pixels[index * size:(index + 1) * size]
        delta = sum(abs(a - b) for a, b in zip(previous, current)) / size
        print(f"{source.name} frame {index}: mean pixel difference {delta:.3f}")
        if delta > 0.5:
            raise ValueError(f"Jump at frame {index} of {source.name}")
