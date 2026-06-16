import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from game import DinoGame  # noqa: E402
from i18n import I18N  # noqa: E402
from score import ScoreBoard  # noqa: E402
from settings import Settings  # noqa: E402
from sound import Sound  # noqa: E402


def make_game(input_seq, *, runner=None, lang="en"):
    inputs = iter(input_seq)

    def fake_input(prompt=""):
        try:
            return next(inputs)
        except StopIteration:
            raise EOFError()

    s_path = tempfile.mktemp(suffix=".json")
    sb_path = tempfile.mktemp(suffix=".json")
    return DinoGame(
        settings=Settings(s_path),
        scoreboard=ScoreBoard(sb_path),
        i18n=I18N(lang),
        sound=Sound(enabled=False, output=io.StringIO()),
        input_func=fake_input,
        output=io.StringIO(),
        runner=runner,
    )


class TestMainMenu(unittest.TestCase):
    def test_quit(self):
        g = make_game(["q"])
        g.main_menu()

    def test_help_then_quit(self):
        g = make_game(["h", "", "q"])
        g.main_menu()

    def test_scores_then_quit(self):
        g = make_game(["l", "", "q"])
        g.main_menu()

    def test_unknown_then_quit(self):
        g = make_game(["x", "", "q"])
        g.main_menu()


class TestSettingsMenu(unittest.TestCase):
    def test_lang_toggle(self):
        g = make_game(["s", "1", "b", "q"])
        g.main_menu()
        self.assertEqual(g.i18n.lang, "zh")  # toggled from default en

    def test_sound_toggle(self):
        g = make_game(["s", "2", "b", "q"])
        before = g.sound.enabled
        g.main_menu()
        self.assertEqual(g.sound.enabled, not before)

    def test_volume_cycle(self):
        g = make_game(["s", "3", "b", "q"])
        before = g.sound.volume
        g.main_menu()
        self.assertEqual(g.sound.volume, (before + 1) % 4)

    def test_speed_cycle(self):
        g = make_game(["s", "4", "b", "q"])
        before = g.settings.get("initial_speed")
        g.main_menu()
        order = ["slow", "normal", "fast"]
        idx = order.index(before)
        self.assertEqual(g.settings.get("initial_speed"), order[(idx + 1) % 3])


class TestRunSession(unittest.TestCase):
    def test_runs_and_records(self):
        # Inject a runner that returns a score and exits cleanly.
        def runner(_g):
            return 123

        g = make_game(["Alice", "n"], runner=runner)
        g.run_session()
        all_scores = g.scoreboard.all
        self.assertEqual(len(all_scores), 1)
        self.assertEqual(all_scores[0]["score"], 123)

    def test_play_again(self):
        scores_iter = iter([10, 20])

        def runner(_g):
            return next(scores_iter)

        g = make_game(["Alice", "y", "n"], runner=runner)
        g.run_session()
        all_scores = sorted(s["score"] for s in g.scoreboard.all)
        self.assertEqual(all_scores, [10, 20])

    def test_runtime_error_handled(self):
        def runner(_g):
            raise RuntimeError("no terminal")

        g = make_game(["Alice", ""], runner=runner)
        # Should not raise; should print message and return
        g.run_session()
        self.assertEqual(g.scoreboard.all, [])


if __name__ == "__main__":
    unittest.main()
