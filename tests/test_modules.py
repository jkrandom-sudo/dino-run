import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from i18n import I18N, STRINGS  # noqa: E402
from score import ScoreBoard  # noqa: E402
from settings import Settings, DEFAULTS, frame_delay, SPEED_FRAME_DELAY  # noqa: E402
from sound import Sound  # noqa: E402


class TestI18N(unittest.TestCase):
    def test_default_zh(self):
        self.assertIn("恐龙", I18N("zh").t("title"))

    def test_switch(self):
        i = I18N("zh"); i.set("en")
        self.assertEqual(i.lang, "en")

    def test_invalid_falls_back(self):
        self.assertEqual(I18N("xx").lang, "en")

    def test_format(self):
        out = I18N("en").t("score_label", score=42)
        self.assertIn("42", out)

    def test_keys_match(self):
        self.assertEqual(set(STRINGS["en"]), set(STRINGS["zh"]))


class TestScoreBoard(unittest.TestCase):
    def setUp(self):
        f = tempfile.NamedTemporaryFile(delete=False, suffix=".json"); f.close()
        Path(f.name).unlink()
        self.path = f.name

    def tearDown(self):
        p = Path(self.path)
        if p.exists(): p.unlink()

    def test_empty(self):
        sb = ScoreBoard(self.path)
        self.assertEqual(sb.top(), [])
        self.assertEqual(sb.best, 0)

    def test_add_persist(self):
        sb = ScoreBoard(self.path)
        sb.add("Alice", 100)
        sb.add("Bob", 50)
        sb2 = ScoreBoard(self.path)
        self.assertEqual(sb2.best, 100)

    def test_top_sort(self):
        sb = ScoreBoard(self.path)
        sb.add("A", 30); sb.add("B", 70); sb.add("C", 50)
        self.assertEqual([r["name"] for r in sb.top()], ["B", "C", "A"])

    def test_top_limit(self):
        sb = ScoreBoard(self.path)
        for i in range(15):
            sb.add(f"P{i}", i)
        self.assertEqual(len(sb.top(10)), 10)


class TestSettings(unittest.TestCase):
    def setUp(self):
        f = tempfile.NamedTemporaryFile(delete=False, suffix=".json"); f.close()
        Path(f.name).unlink()
        self.path = f.name

    def tearDown(self):
        p = Path(self.path)
        if p.exists(): p.unlink()

    def test_defaults(self):
        s = Settings(self.path)
        for k, v in DEFAULTS.items():
            self.assertEqual(s.get(k), v)

    def test_set_persist(self):
        s = Settings(self.path)
        s.set("lang", "en"); s.set("initial_speed", "fast")
        s2 = Settings(self.path)
        self.assertEqual(s2.get("lang"), "en")
        self.assertEqual(s2.get("initial_speed"), "fast")

    def test_unknown_ignored(self):
        s = Settings(self.path)
        s.set("nope", 1)
        self.assertNotIn("nope", s.data)

    def test_frame_delay(self):
        for k in SPEED_FRAME_DELAY:
            self.assertGreater(frame_delay(k), 0)
        # unknown → normal
        self.assertEqual(frame_delay("unknown"), SPEED_FRAME_DELAY["normal"])


class TestSound(unittest.TestCase):
    def test_disabled(self):
        buf = io.StringIO()
        s = Sound(enabled=False, volume=2, output=buf)
        s.jump(); s.crash()
        self.assertEqual(buf.getvalue(), "")

    def test_enabled(self):
        buf = io.StringIO()
        s = Sound(enabled=True, volume=1, output=buf)
        s.jump()
        self.assertEqual(buf.getvalue(), "\a")

    def test_volume_clamp(self):
        s = Sound(volume=99); self.assertEqual(s.volume, 3)
        s.set_volume(-5); self.assertEqual(s.volume, 0)


if __name__ == "__main__":
    unittest.main()
