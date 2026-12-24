"""Joins real ARGUS simulator screens (example data) into one short loop."""
import sys
from pathlib import Path
from PIL import Image
src, out = Path(sys.argv[1]), Path(sys.argv[2])
shots = [("computer-00-click", 700), ("computer-01-wait2500", 500), ("computer-00-click", 500), ("computer-01-wait2500", 700),
         ("computer-02-click", 1800), ("computer-03-wait4500", 2200)]
frames = []
for name, _ in shots:
    shot = Image.open(src / f"{name}.png").convert("RGBA")
    frame = Image.new("RGBA", shot.size, "black")
    frame.alpha_composite(shot)
    frames.append(frame.convert("RGB"))
frames[0].save(out / "argus.webp", save_all=True, append_images=frames[1:], duration=[ms for _, ms in shots], loop=0, lossless=True)
frames[4].save(out / "argus.png", optimize=True)
