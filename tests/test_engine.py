import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine import Engine, Obstacle, ObstacleKind  # noqa: E402


class TestEngineInit(unittest.TestCase):
    def test_defaults(self):
        e = Engine()
        self.assertEqual(e.width, 60)
        self.assertEqual(e.ground_y, 10)
        self.assertEqual(e.dino_y, e.ground_y)
        self.assertTrue(e.alive)
        self.assertEqual(e.score, 0)


class TestJump(unittest.TestCase):
    def test_jump_from_ground(self):
        e = Engine()
        self.assertTrue(e.jump())
        self.assertLess(e.dino_vy, 0)

    def test_no_jump_in_air(self):
        e = Engine()
        e.jump()
        # Move into the air via a tick
        e.tick()
        self.assertFalse(e.jump())

    def test_no_jump_when_dead(self):
        e = Engine()
        e.alive = False
        self.assertFalse(e.jump())

    def test_jump_arc_returns_to_ground(self):
        e = Engine()
        e.jump()
        for _ in range(20):
            e.tick()
            if not e.alive:
                break
        self.assertLessEqual(e.dino_y, e.ground_y)
        # After enough ticks dino must come back down (or have crashed; either
        # way y is bounded by ground_y).
        self.assertEqual(e.dino_y, e.ground_y)


class TestObstacles(unittest.TestCase):
    def test_obstacle_cells_cactus_short(self):
        ob = Obstacle(x=10, kind=ObstacleKind.CACTUS_S)
        self.assertEqual(ob.occupies(ground_y=10), {(10, 10)})

    def test_obstacle_cells_cactus_long(self):
        ob = Obstacle(x=10, kind=ObstacleKind.CACTUS_L)
        self.assertEqual(ob.occupies(ground_y=10), {(10, 10), (10, 9)})

    def test_obstacle_cells_bird(self):
        ob = Obstacle(x=10, kind=ObstacleKind.BIRD)
        self.assertEqual(ob.occupies(ground_y=10), {(10, 8)})

    def test_obstacles_move_left(self):
        e = Engine(rng=random.Random(0))
        e.obstacles.append(Obstacle(x=20, kind=ObstacleKind.CACTUS_S))
        e._move_obstacles()
        self.assertEqual(e.obstacles[0].x, 19)

    def test_obstacles_dropped_when_offscreen(self):
        e = Engine()
        e.obstacles.append(Obstacle(x=0, kind=ObstacleKind.CACTUS_S))
        e._move_obstacles()
        self.assertEqual(e.obstacles, [])


class TestCollision(unittest.TestCase):
    def test_collision_with_cactus_at_dino(self):
        e = Engine()
        e.obstacles = [Obstacle(x=e.dino_x, kind=ObstacleKind.CACTUS_S)]
        self.assertTrue(e._check_collision())

    def test_no_collision_offset(self):
        e = Engine()
        e.obstacles = [Obstacle(x=e.dino_x + 5, kind=ObstacleKind.CACTUS_S)]
        self.assertFalse(e._check_collision())

    def test_jump_clears_short_cactus(self):
        e = Engine()
        e.jump()
        # Place cactus at dino's x but dino is now mid-air after a tick
        e.tick()  # dino moves up
        e.obstacles = [Obstacle(x=e.dino_x, kind=ObstacleKind.CACTUS_S)]
        self.assertFalse(e._check_collision())

    def test_dies_on_collision(self):
        e = Engine(rng=random.Random(0))
        # Place obstacle one cell right of dino; after tick it moves into dino.
        e.obstacles = [Obstacle(x=e.dino_x + 1, kind=ObstacleKind.CACTUS_S)]
        e.tick()
        self.assertFalse(e.alive)


class TestSpawning(unittest.TestCase):
    def test_spawn_respects_min_gap(self):
        e = Engine(rng=random.Random(0))
        e.spawn_cooldown = 0
        e.obstacles.append(Obstacle(x=e.width - 5, kind=ObstacleKind.CACTUS_S))
        before = len(e.obstacles)
        e._maybe_spawn()
        # Last obstacle is too close to right edge → should not spawn another
        self.assertEqual(len(e.obstacles), before)

    def test_spawn_when_empty(self):
        e = Engine(rng=random.Random(0))
        e.spawn_cooldown = 0
        e._maybe_spawn()
        self.assertEqual(len(e.obstacles), 1)


class TestTickAndScore(unittest.TestCase):
    def test_score_increments(self):
        e = Engine(rng=random.Random(0))
        for _ in range(5):
            e.tick()
        self.assertEqual(e.score, 5)

    def test_no_tick_when_dead(self):
        e = Engine()
        e.alive = False
        e.tick()
        self.assertEqual(e.score, 0)

    def test_speed_increases_at_milestones(self):
        e = Engine(rng=random.Random(0))
        # Disable obstacles to avoid death
        for _ in range(199):
            e.obstacles = []
            e.tick()
            e.obstacles = []
        # At tick 200, speed should bump
        e.obstacles = []
        e.tick()
        self.assertGreaterEqual(e.speed, 2)


class TestReset(unittest.TestCase):
    def test_reset_keeps_high_score(self):
        e = Engine(rng=random.Random(0))
        for _ in range(5):
            e.obstacles = []
            e.tick()
        e.alive = False
        e.high_score = e.score
        prev_high = e.high_score
        e.reset()
        self.assertEqual(e.score, 0)
        self.assertTrue(e.alive)
        self.assertEqual(e.high_score, prev_high)
        self.assertEqual(e.obstacles, [])
        self.assertEqual(e.speed, 1)


class TestRender(unittest.TestCase):
    def test_render_dimensions(self):
        e = Engine(width=20, ground_y=5)
        frame = e.render_ascii()
        self.assertEqual(len(frame), 7)
        for row in frame:
            self.assertEqual(len(row), 20)

    def test_dino_drawn(self):
        e = Engine(width=20, ground_y=5)
        frame = e.render_ascii()
        self.assertEqual(frame[5][6], "X")

    def test_dead_dino_marker(self):
        e = Engine(width=20, ground_y=5)
        e.alive = False
        frame = e.render_ascii()
        self.assertEqual(frame[5][6], "x")

    def test_ground_line(self):
        e = Engine(width=20, ground_y=5)
        frame = e.render_ascii()
        self.assertTrue(set(frame[6]) == {"_"})


if __name__ == "__main__":
    unittest.main()
