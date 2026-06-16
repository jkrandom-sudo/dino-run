# Dino-Run / 恐龙跑酷

A console **endless-runner** in pure Python (stdlib only): jump cactuses and birds, score grows with every tick, speed ramps every 200 points. Real-time gameplay via `curses`.

一个用 Python 标准库实现的控制台恐龙跑酷:跳过仙人掌与飞鸟,分数随时间增长,每 200 分自动加速。基于 stdlib 的 `curses` 实时输入。

---

## Features / 功能

- **Real-time** gameplay via `curses` (stdlib).
- **Three obstacle types**: short cactus, tall cactus, bird (flies).
- **Difficulty ramp** — base speed +1 every 200 points, capped at 3.
- **Bilingual UI** (中文 / English) — switch in Settings.
- **Sound** via terminal bell (jump / crash / milestone), on/off + 0–3 volume.
- **Adjustable initial frame rate** — slow / normal / fast.
- **Pause / quit** at any time (`P` / `Q`).
- **Persistent leaderboard** (`~/.dino_scores.json`), top 10.
- **Persistent settings** (`~/.dino_settings.json`).
- **Auto-fit** — adapts width and ground height to your terminal.
- **51 tests** covering pure engine logic, persistence, menus.

## Requirements / 环境

- Python 3.9 or newer
- A terminal that supports `curses` (any modern macOS/Linux terminal works)
- No third-party packages

## Quick Start / 快速开始

```bash
git clone https://github.com/<your-user>/dino-run.git
cd dino-run
python3 game.py
```

In the menu:

| Key | Action |
|-----|-----|
| `P` | Play / 开始 |
| `S` | Settings / 设置 |
| `L` | Leaderboard / 排行榜 |
| `H` | Help / 帮助 |
| `Q` | Quit / 退出 |

In-game:

| Key | Action |
|-----|-----|
| `Space` / `↑` / `W` | Jump / 跳跃 |
| `P` | Pause / 暂停 |
| `Q` | Quit current run / 退出本局 |

## Game Logic

The world is a 2D grid `(x, y)` with `y` growing downward; `ground_y` is the dino's resting row.

- Each **tick** the dino's velocity is integrated, obstacles shift left, a new obstacle may spawn at the right edge, then collision is checked.
- Spawning respects `min_gap` between obstacles and a randomized cooldown to avoid back-to-back instant deaths.
- Collision: dino occupies `(dino_x, dino_y)`; an obstacle's occupied cells include cactus stacks above the ground and birds 2 cells above.

This separation between the **pure engine** (`engine.py`) and the **renderer** (`game.py`'s `curses_run`) makes the engine fully unit-testable without a TTY.

## Project Layout

```
dino-run/
├── game.py              # main menu + curses real-time loop
├── engine.py            # pure logic: physics, obstacles, collision, score
├── i18n.py              # zh / en strings
├── sound.py             # terminal-bell sound
├── settings.py          # persistent settings + frame-delay table
├── score.py             # persistent leaderboard
├── tests/
│   ├── test_engine.py
│   ├── test_modules.py
│   ├── test_game.py
│   └── run_tests.py
├── README.md
└── .gitignore
```

## Running Tests

```bash
python3 -m unittest discover tests/
# or
python3 tests/run_tests.py
```

Expected: `Ran 51 tests`, all passing.

## Settings & Scores Files

- Settings:    `~/.dino_settings.json`
- Leaderboard: `~/.dino_scores.json`

Delete to reset.

## Troubleshooting

- **Game opens then immediately exits**: your terminal may not support `curses`. Try a real terminal emulator (Terminal.app, iTerm2, gnome-terminal, Windows Terminal).
- **Window too small**: the game adapts down to ~30 cols × ~10 rows. If smaller, resize the window.

## License

MIT — use freely.
