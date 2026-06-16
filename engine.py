"""Dino-Run game engine — pure Python, no I/O.

A tick-driven side-scroller. Coordinates use (x, y) where y grows downward.
Ground level is `ground_y`; the dino sits on it when `dino_y == ground_y`.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class ObstacleKind(str, Enum):
    CACTUS_S = "cactus_s"   # 1 wide, 1 tall — must jump
    CACTUS_L = "cactus_l"   # 1 wide, 2 tall — must jump (longer airtime)
    BIRD = "bird"           # flies above ground; must NOT jump (or duck)


@dataclass
class Obstacle:
    x: int
    kind: ObstacleKind

    @property
    def width(self) -> int:
        return 1

    @property
    def height(self) -> int:
        return {
            ObstacleKind.CACTUS_S: 1,
            ObstacleKind.CACTUS_L: 2,
            ObstacleKind.BIRD: 1,
        }[self.kind]

    def occupies(self, ground_y: int) -> set[tuple[int, int]]:
        cells: set[tuple[int, int]] = set()
        if self.kind == ObstacleKind.BIRD:
            # Birds fly 2 cells above ground.
            cells.add((self.x, ground_y - 2))
            return cells
        # Cacti grow from the ground upward.
        for h in range(self.height):
            cells.add((self.x, ground_y - h))
        return cells


@dataclass
class Engine:
    width: int = 60
    ground_y: int = 10
    dino_x: int = 6
    dino_y: int = field(init=False)
    dino_vy: float = 0.0
    gravity: float = 1.0
    jump_v: float = -3.0
    speed: int = 1                 # cells per tick
    score: int = 0
    high_score: int = 0
    alive: bool = True
    tick_count: int = 0
    obstacles: List[Obstacle] = field(default_factory=list)
    spawn_cooldown: int = 0
    min_gap: int = 12
    max_gap: int = 24
    rng: random.Random = field(default_factory=random.Random)

    def __post_init__(self) -> None:
        self.dino_y = self.ground_y

    # ---- input ----
    def jump(self) -> bool:
        if not self.alive:
            return False
        if self.dino_y >= self.ground_y:
            self.dino_vy = self.jump_v
            return True
        return False

    # ---- physics ----
    def _step_dino(self) -> None:
        self.dino_y += int(round(self.dino_vy))
        self.dino_vy += self.gravity
        if self.dino_y >= self.ground_y:
            self.dino_y = self.ground_y
            self.dino_vy = 0

    # ---- obstacles ----
    def _spawn_obstacle(self) -> None:
        kind = self.rng.choice([
            ObstacleKind.CACTUS_S,
            ObstacleKind.CACTUS_S,
            ObstacleKind.CACTUS_L,
            ObstacleKind.BIRD,
        ])
        self.obstacles.append(Obstacle(x=self.width - 1, kind=kind))

    def _move_obstacles(self) -> None:
        for ob in self.obstacles:
            ob.x -= self.speed
        self.obstacles = [o for o in self.obstacles if o.x >= 0]

    def _maybe_spawn(self) -> None:
        if self.spawn_cooldown > 0:
            self.spawn_cooldown -= 1
            return
        last_x = max((o.x for o in self.obstacles), default=-self.max_gap)
        if self.width - 1 - last_x >= self.min_gap:
            self._spawn_obstacle()
            self.spawn_cooldown = self.rng.randint(self.min_gap, self.max_gap)

    # ---- collision ----
    def _dino_cells(self) -> set[tuple[int, int]]:
        return {(self.dino_x, self.dino_y)}

    def _check_collision(self) -> bool:
        dino_cells = self._dino_cells()
        for ob in self.obstacles:
            if dino_cells & ob.occupies(self.ground_y):
                return True
        return False

    # ---- main tick ----
    def tick(self) -> None:
        if not self.alive:
            return
        self._step_dino()
        self._move_obstacles()
        self._maybe_spawn()
        if self._check_collision():
            self.alive = False
            if self.score > self.high_score:
                self.high_score = self.score
            return
        self.tick_count += 1
        self.score += 1
        # Speed-up every 200 points up to a cap of 3.
        if self.tick_count > 0 and self.tick_count % 200 == 0 and self.speed < 3:
            self.speed += 1

    # ---- helpers ----
    def reset(self) -> None:
        keep_high = max(self.score, self.high_score)
        self.dino_y = self.ground_y
        self.dino_vy = 0
        self.speed = 1
        self.score = 0
        self.high_score = keep_high
        self.alive = True
        self.tick_count = 0
        self.obstacles = []
        self.spawn_cooldown = 0

    def render_ascii(self) -> List[str]:
        """ASCII frame, rows top→bottom. Ground line at index ground_y+1."""
        rows = self.ground_y + 2
        grid = [[" "] * self.width for _ in range(rows)]
        # Ground
        for x in range(self.width):
            grid[self.ground_y + 1][x] = "_"
        # Obstacles
        for ob in self.obstacles:
            for (x, y) in ob.occupies(self.ground_y):
                if 0 <= x < self.width and 0 <= y < rows:
                    char = "#" if ob.kind != ObstacleKind.BIRD else ">"
                    grid[y][x] = char
        # Dino
        if 0 <= self.dino_x < self.width and 0 <= self.dino_y < rows:
            grid[self.dino_y][self.dino_x] = "X" if self.alive else "x"
        return ["".join(row) for row in grid]
