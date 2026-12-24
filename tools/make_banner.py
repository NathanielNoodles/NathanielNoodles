"""Draws the profile banner: a map of trips to Mars that starts as noise and settles into launch windows.

The numbers come from mars.js in the personal-site project (tested there), run through Node.
Each frame is one more step of the solver, so the animation is the algorithm working.

Run:  python make_banner.py
"""
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent.parent / "assets"
MARS_JS = (Path.home() / "personal-site/mars.js").as_posix()
WIDTH, HEIGHT, CELL_W, CELL_H = 1200, 340, 12, 17
COLS, ROWS, STEPS = WIDTH // CELL_W, HEIGHT // CELL_H, 24
FONTS = Path("C:/Windows/Fonts")
PAGE = (7, 11, 17)
# Most km/s each color covers, cheapest first. Same colors as the website.
LEVELS = [(6.4, "#fff1dc"), (7, "#ffc48a"), (7.8, "#f08b52"), (9, "#7fa9d6"), (11, "#47719f"), (15, "#305478"), (25, "#223c58"), (1e9, "#182b41")]

script = f"""
const m = require('{MARS_JS}');
const start = (Date.UTC(2027, 9, 1) - m.J2000) / m.DAY, trips = [];
for (let r = 0; r < {ROWS}; r++) for (let c = 0; c < {COLS}; c++) {{
  const day = start + c * 6, days = 410 - 300 * r / ({ROWS} - 1);
  trips.push(m.newTrip(m.planet(m.EARTH, day), m.planet(m.MARS, day + days), days));
}}
const frames = [];
for (let s = 0; s < {STEPS}; s++) {{
  trips.forEach(m.improve);
  frames.push(trips.map((t) => Math.round(Math.min(99, m.cost(t)) * 10) / 10));
}}
console.log(JSON.stringify(frames));"""
steps = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)

digits = ImageFont.truetype(str(FONTS / "CascadiaCode.ttf"), 14)
title = ImageFont.truetype(str(FONTS / "segoeuib.ttf"), 104)

# A dark patch behind the name, fading out to the right, so the digits never fight with it
shade = Image.new("L", (WIDTH, 1))
shade.putdata([235 if x < 480 else max(0, 235 - int((x - 480) * 1.1)) for x in range(WIDTH)])
shade = shade.resize((WIDTH, HEIGHT))


def draw(costs):
    frame = Image.new("RGB", (WIDTH, HEIGHT), PAGE)
    pen = ImageDraw.Draw(frame)
    for i, km in enumerate(costs):
        row, col = divmod(i, COLS)
        color = next(c for most, c in LEVELS if km <= most)
        pen.text((col * CELL_W + 2, row * CELL_H), str(int(km) % 10), font=digits, fill=color)
    frame.paste(PAGE, (0, 0), shade)
    pen.text((44, 46), "Nathaniel", font=title, fill="#e9eef4")
    pen.text((44, 150), "Gaines", font=title, fill="#e9eef4")
    return frame


frames = [draw(costs) for costs in steps]
times = [110] * (STEPS - 1) + [6000]     # settle, then hold the finished map
frames[0].save(OUT / "banner.webp", save_all=True, append_images=frames[1:], duration=times, loop=0, quality=62, method=4)
frames[-1].save(OUT / "banner.png", optimize=True)
print("banner.webp", (OUT / "banner.webp").stat().st_size // 1024, "KB,", len(frames), "frames")
