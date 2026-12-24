"""Turns raw BGRA frames from render_plants into a looping animated WebP and a still PNG."""
import sys
from pathlib import Path
from PIL import Image

raw, w, h, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
data = Path(raw).read_bytes()
size = w * h * 4
frames = [Image.frombytes("RGBA", (w, h), data[i:i + size], "raw", "BGRA") for i in range(0, len(data), size)]
frames[0].save(out.with_suffix(".webp"), save_all=True, append_images=frames[1:], duration=83, loop=0, quality=50, alpha_quality=60, method=4)
frames[0].save(out.with_suffix(".png"), optimize=True)
diff = lambda a, b: sum(abs(x - y) for x, y in zip(a.tobytes(), b.tobytes())) / size
print(out.name, len(frames), "frames", out.with_suffix(".webp").stat().st_size // 1024, "KB; step", round(diff(frames[0], frames[1]), 2), "loop seam", round(diff(frames[-1], frames[0]), 2))
