"""Dino-Run main entry — text menus + curses real-time loop."""
from __future__ import annotations

import os
import random
import sys
import time
from typing import Optional

from engine import Engine
from i18n import I18N, STRINGS
from score import ScoreBoard
from settings import Settings, frame_delay
from sound import Sound


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


class QuitGame(Exception):
    pass


SPEED_OPTIONS = ["slow", "normal", "fast"]


class DinoGame:
    def __init__(
        self,
        settings: Optional[Settings] = None,
        scoreboard: Optional[ScoreBoard] = None,
        i18n: Optional[I18N] = None,
        sound: Optional[Sound] = None,
        rng: Optional[random.Random] = None,
        input_func=input,
        output=sys.stdout,
        runner=None,  # callable(self, settings) -> int score; injectable for tests
    ) -> None:
        self.settings = settings or Settings()
        self.scoreboard = scoreboard or ScoreBoard()
        self.i18n = i18n or I18N(self.settings.get("lang"))
        self.sound = sound or Sound(
            enabled=self.settings.get("sound"),
            volume=self.settings.get("volume"),
        )
        self.rng = rng or random.Random()
        self._input = input_func
        self._out = output
        self._runner = runner  # if None, use curses_run

    def t(self, key: str, **kw) -> str:
        return self.i18n.t(key, **kw)

    def _print(self, msg: str = "") -> None:
        self._out.write(str(msg) + "\n")
        self._out.flush()

    def _ask(self, prompt: str) -> str:
        try:
            return self._input(prompt).strip()
        except EOFError:
            raise QuitGame()

    def main_menu(self) -> None:
        while True:
            clear_screen()
            self._print("=" * 38)
            self._print(self.t("title").center(38))
            self._print("=" * 38)
            self._print(self.t("menu_play"))
            self._print(self.t("menu_settings"))
            self._print(self.t("menu_scores"))
            self._print(self.t("menu_help"))
            self._print(self.t("menu_quit"))
            choice = self._ask(self.t("prompt_choice")).lower()
            if choice in ("p", "play", "1"):
                self.run_session()
            elif choice in ("s", "2"):
                self.settings_menu()
            elif choice in ("l", "3"):
                self.show_scores()
            elif choice in ("h", "?", "4"):
                self.show_help()
            elif choice in ("q", "quit", "退", "5"):
                self._print(self.t("goodbye"))
                return
            else:
                self._print(self.t("unknown_input"))
                self._ask(self.t("press_enter"))

    def settings_menu(self) -> None:
        while True:
            clear_screen()
            self._print(self.t("settings_title"))
            self._print("-" * 30)
            self._print(self.t("set_lang", value=STRINGS[self.i18n.lang]["lang_name"]))
            self._print(self.t(
                "set_sound",
                value=self.t("on") if self.sound.enabled else self.t("off"),
            ))
            self._print(self.t("set_volume", value=str(self.sound.volume)))
            self._print(self.t("set_speed",
                               value=self.t(f"speed_{self.settings.get('initial_speed')}")))
            self._print(self.t("set_back"))
            choice = self._ask(self.t("prompt_choice")).lower()
            if choice == "1":
                new = "en" if self.i18n.lang == "zh" else "zh"
                self.i18n.set(new)
                self.settings.set("lang", new)
            elif choice == "2":
                self.sound.set_enabled(not self.sound.enabled)
                self.settings.set("sound", self.sound.enabled)
            elif choice == "3":
                self.sound.set_volume((self.sound.volume + 1) % 4)
                self.settings.set("volume", self.sound.volume)
            elif choice == "4":
                cur = self.settings.get("initial_speed")
                idx = SPEED_OPTIONS.index(cur) if cur in SPEED_OPTIONS else 1
                self.settings.set("initial_speed", SPEED_OPTIONS[(idx + 1) % len(SPEED_OPTIONS)])
            elif choice in ("b", "back", "0", "返"):
                return
            else:
                self._print(self.t("unknown_input"))
                self._ask(self.t("press_enter"))

    def show_scores(self) -> None:
        clear_screen()
        self._print(self.t("scores_title"))
        self._print("-" * 50)
        top = self.scoreboard.top(10)
        if not top:
            self._print(self.t("scores_empty"))
        else:
            self._print(self.t("scores_header"))
            for i, r in enumerate(top, 1):
                name = (r.get("name") or "")[:16]
                self._print(f"{i:<6} {name:<18} {r['score']:<8} {r['date']}")
        self._print("")
        self._ask(self.t("press_enter"))

    def show_help(self) -> None:
        clear_screen()
        self._print(self.t("help_title"))
        self._print("-" * 38)
        self._print(self.t("help_body"))
        self._ask(self.t("press_enter"))

    def run_session(self) -> None:
        name = self._ask(self.t("enter_name")) or "Player"
        try:
            while True:
                runner = self._runner or curses_run
                try:
                    score = runner(self)
                except RuntimeError as e:
                    self._print(self.t("no_curses"))
                    self._print(str(e))
                    self._ask(self.t("press_enter"))
                    return

                clear_screen()
                self._print(self.t("game_over", score=score))
                if score > self.scoreboard.best:
                    self._print(self.t("new_high"))
                self.scoreboard.add(name, score)
                while True:
                    ans = self._ask(self.t("play_again")).lower()
                    if ans in ("y", "yes", "是"):
                        break
                    elif ans in ("n", "no", "否", "q", "quit", "退"):
                        return
                    else:
                        self._print(self.t("unknown_input"))
        except QuitGame:
            return


def curses_run(game: DinoGame) -> int:
    """Real-time game loop via curses. Returns the final score."""
    import curses
    delay = frame_delay(game.settings.get("initial_speed"))

    def loop(stdscr) -> int:
        curses.curs_set(0)
        stdscr.nodelay(True)
        stdscr.keypad(True)
        h, w = stdscr.getmaxyx()
        # Auto-shrink to fit window.
        width = max(30, min(w - 2, 80))
        ground_y = max(6, min(h - 4, 12))
        engine = Engine(width=width, ground_y=ground_y, rng=game.rng)

        last = time.monotonic()
        paused = False

        while True:
            now = time.monotonic()
            ch = stdscr.getch()
            if ch in (ord(" "), curses.KEY_UP, ord("w"), ord("W")):
                if engine.jump():
                    game.sound.jump()
            elif ch in (ord("p"), ord("P")):
                paused = not paused
            elif ch in (ord("q"), ord("Q")):
                return engine.score
            if not paused and now - last >= delay:
                engine.tick()
                last = now
            # Render
            stdscr.erase()
            frame = engine.render_ascii()
            for i, row in enumerate(frame):
                try:
                    stdscr.addstr(i, 0, row[:max(0, w - 1)])
                except curses.error:
                    pass
            status = (f"{game.t('score_label', score=engine.score)}   "
                      f"{game.t('high_label', high=max(engine.high_score, engine.score))}   "
                      f"{game.t('speed_label', speed=engine.speed)}")
            try:
                stdscr.addstr(min(len(frame), h - 2), 0, status[:max(0, w - 1)])
            except curses.error:
                pass
            try:
                if paused:
                    stdscr.addstr(0, 0, game.t("paused")[:max(0, w - 1)])
                else:
                    stdscr.addstr(0, 0, game.t("press_jump")[:max(0, w - 1)])
            except curses.error:
                pass
            stdscr.refresh()

            if not engine.alive:
                game.sound.crash()
                # Hold the final frame for ~1 second.
                stdscr.nodelay(False)
                stdscr.timeout(1000)
                stdscr.getch()
                return engine.score

            # Sleep a small slice so we don't busy-loop.
            time.sleep(0.005)

    try:
        return curses.wrapper(loop)
    except Exception as e:
        raise RuntimeError(f"curses loop failed: {e}") from e


def main() -> None:
    game = DinoGame()
    try:
        game.main_menu()
    except (KeyboardInterrupt, QuitGame):
        print()
        print(game.t("goodbye"))


if __name__ == "__main__":
    main()
