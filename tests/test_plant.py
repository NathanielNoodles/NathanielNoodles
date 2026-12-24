import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plant"))
import plant

NOW = datetime(2027, 1, 10, 12, tzinfo=timezone.utc)


def state(hours, by="octocat", count=3):
    return {"watered_at": (NOW - timedelta(hours=hours)).isoformat(), "by": by, "count": count}


class PlantTest(unittest.TestCase):
    def test_picture_at_each_boundary(self):
        for hours, picture in [(0, "water"), (0.99, "water"), (1, "happy"), (11.9, "happy"),
                               (12, "thirsty"), (47.9, "thirsty"), (48, "wilted"), (900, "wilted")]:
            self.assertEqual(plant.look(NOW - timedelta(hours=hours), NOW), picture, hours)

    def test_only_the_plant_block_changes(self):
        readme = f"top\n{plant.START}old{plant.END}\nbottom\n"
        new = plant.update_readme(readme, state(2), NOW)
        self.assertTrue(new.startswith("top\n") and new.endswith("\nbottom\n"))
        self.assertNotIn("old", new)
        self.assertEqual(plant.update_readme(new, state(2), NOW), new)

    def test_caption_before_anyone_waters(self):
        self.assertIn("could be first", plant.caption(state(0, by="", count=0), "happy"))

    def test_caption_counts(self):
        self.assertIn("Watered once", plant.caption(state(0, count=1), "water"))
        self.assertIn("Watered 3 times", plant.caption(state(0), "water"))

    def test_every_picture_exists(self):
        for name in ("water", "happy", "thirsty", "wilted"):
            for ext in ("webp", "png"):
                self.assertTrue((ROOT / "assets" / "plant" / f"{name}.{ext}").exists())


if __name__ == "__main__":
    unittest.main()
