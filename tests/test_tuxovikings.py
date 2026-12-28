"""Comprehensive unit tests and 15-level solvability checks for Tuxo Vikings v0.2.0."""
from __future__ import annotations

import os
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from tuxovikings import __version__
from tuxovikings.engine import GameEngine
from tuxovikings.i18n import I18n
from tuxovikings.level_data import SOLID_TILES, load_all_levels
from tuxovikings.progress import ProgressData, load_progress, save_progress


class TestTuxoVikingsV020(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        cls.levels = load_all_levels()

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def test_version_and_all_15_levels_loaded(self) -> None:
        self.assertEqual(__version__, "0.3.0")
        self.assertEqual(len(self.levels), 15)
        ep_counts = {1: 0, 2: 0, 3: 0}
        for idx, lv in enumerate(self.levels, start=1):
            self.assertEqual(lv.num, idx)
            self.assertIn(lv.episode, ep_counts)
            ep_counts[lv.episode] += 1
            self.assertEqual(set(lv.spawns.keys()), {"villam", "bardos", "pajzsi"})
            self.assertTrue(any("E" in row for row in lv.tiles), f"{lv.lid} missing exit")
        self.assertEqual(ep_counts, {1: 4, 2: 5, 3: 6})

    def test_physics_gravity_and_solid_ground(self) -> None:
        eng = GameEngine(self.levels[0], I18n("hu"))
        p = eng.active_penguin
        start_y = p.y
        p.y -= 40
        for _ in range(45):
            eng.step(1 / 60.0)
        self.assertTrue(p.on_ground)
        self.assertAlmostEqual(p.y, start_y, delta=2.0)

    def test_villam_dash_breaks_wall_and_swims(self) -> None:
        eng = GameEngine(self.levels[0], I18n("hu"))
        v = eng.penguins[0]
        ts = eng.ts
        v.x, v.y, v.facing = 22 * ts, 10 * ts + (ts - 34), 1
        eng.active_idx = 0
        eng.trigger_primary()
        for _ in range(18):
            eng.step(1 / 60.0)
        self.assertEqual(eng.tiles[10][23], ".")

        v.x, v.y = 12 * ts, 11 * ts
        b = eng.penguins[1]
        b.x, b.y = 13 * ts, 11 * ts
        v_hp0, b_hp0 = v.hp, b.hp
        for _ in range(70):
            eng.step(1 / 60.0)
        self.assertEqual(v.hp, v_hp0)
        self.assertLess(b.hp, b_hp0)

    def test_bardos_sword_ranged_and_grapple(self) -> None:
        eng = GameEngine(self.levels[1], I18n("en"))
        ts = eng.ts
        b = eng.penguins[1]
        eng.active_idx = 1

        e1 = eng.enemies[0]
        b.x, b.y, b.facing = e1.x - 28, e1.y, 1
        eng.trigger_primary()
        self.assertFalse(e1.alive)

        e2 = eng.enemies[1]
        b.x, b.y, b.facing = e2.x - 110, e2.y, 1
        eng.trigger_secondary()
        for _ in range(45):
            eng.step(1 / 60.0)
        self.assertFalse(e2.alive)

        b.x, b.y, b.facing = 15 * ts, 10 * ts, 1
        eng.trigger_interact_or_grapple()
        self.assertTrue(b.grapple_active)
        for _ in range(30):
            eng.step(1 / 60.0)
        self.assertTrue(b.grapple_hanging)
        eng.step(1 / 60.0, jump_pressed=True)
        self.assertFalse(b.grapple_active)
        self.assertLess(b.vy, -300.0)

    def test_pajzsi_shield_block_glide_and_step(self) -> None:
        eng = GameEngine(self.levels[2], I18n("hu"))
        ts = eng.ts
        pajzsi, villam = eng.penguins[2], eng.penguins[0]
        eng.active_idx = 2

        pajzsi.x, pajzsi.y, pajzsi.facing, pajzsi.shield_up = 12 * ts, 11 * ts + (ts - 34), 1, False
        hp0 = pajzsi.hp
        for _ in range(140):
            eng.step(1 / 60.0)
        self.assertEqual(pajzsi.hp, hp0)

        pajzsi.shield_up = True
        pajzsi.x, pajzsi.y, pajzsi.vy = 24 * ts, 7 * ts, 0.0
        for _ in range(40):
            eng.step(1 / 60.0)
        self.assertLessEqual(pajzsi.vy, 95.0)

        pajzsi.x, pajzsi.y, pajzsi.vy, pajzsi.shield_up = 16 * ts, 11 * ts + (ts - 34), 0.0, True
        villam.x, villam.y, villam.vy = pajzsi.x, pajzsi.y - 52, 120.0
        for _ in range(25):
            eng.step(1 / 60.0)
        self.assertTrue(villam.on_ground)
        self.assertLess(villam.y, pajzsi.y - 30)

    def test_slippery_ice_crate_and_pressure_plate(self) -> None:
        eng = GameEngine(self.levels[4], I18n("hu"))  # Level 5
        ts = eng.ts
        v = eng.penguins[0]
        eng.active_idx = 0
        # Walk on ice 'I' then stop -> should slide with non-zero vx
        v.x, v.y = 10 * ts, 12 * ts + (ts - 34)
        for _ in range(15):
            eng.step(1 / 60.0, move_x=1)
        eng.step(1 / 60.0, move_x=0)
        self.assertTrue(v.on_ice)
        self.assertGreater(v.vx, 20.0)

        # Crate on pressure plate opens door d1; removing crate closes it
        door = next(d for d in eng.doors if d.did == "d1")
        crate = eng.crates[0]
        plate = eng.plates[0]
        self.assertFalse(door.is_open)
        crate.x = plate.tx * ts + 4
        crate.y = (plate.ty + 1) * ts - crate.h
        eng.step(1 / 60.0)
        self.assertTrue(plate.pressed)
        self.assertTrue(door.is_open)
        crate.x = 8 * ts
        eng.step(1 / 60.0)
        self.assertFalse(plate.pressed)
        self.assertFalse(door.is_open)

    def test_updraft_and_icicle_blocking(self) -> None:
        eng = GameEngine(self.levels[5], I18n("hu"))  # Level 6
        ts = eng.ts
        pajzsi = eng.penguins[2]
        eng.active_idx = 2
        pajzsi.x, pajzsi.y, pajzsi.shield_up = 10 * ts + 4, 11 * ts, True
        y0 = pajzsi.y
        for _ in range(35):
            eng.step(1 / 60.0)
        self.assertLess(pajzsi.y, y0 - 40)

        # Falling icicle blocked by Pajzsi overhead shield
        ic = eng.icicles[0]
        pajzsi.x, pajzsi.y, pajzsi.shield_up = ic.tx * ts, 5 * ts, True
        hp0 = pajzsi.hp
        for _ in range(80):
            eng.step(1 / 60.0)
        self.assertEqual(pajzsi.hp, hp0)

    def test_shield_guard_front_block_and_backstab(self) -> None:
        eng = GameEngine(self.levels[6], I18n("hu"))  # Level 7
        b = eng.penguins[1]
        eng.active_idx = 1
        sg = next(e for e in eng.enemies if e.kind == "shield_guard")
        sg.facing = -1
        # Attack from front (left side, facing right against sg.facing=-1) -> blocked!
        b.x, b.y, b.facing = sg.x - 28, sg.y, 1
        eng.trigger_primary()
        self.assertTrue(sg.alive)

        # Attack from behind (right side, facing left with sg.facing=-1) -> defeated!
        b.sword_cooldown = 0.0
        b.x, b.y, b.facing = sg.x + sg.w + 4, sg.y, -1
        eng.trigger_primary()
        self.assertFalse(sg.alive)

    def test_timed_switch_conveyor_crusher_and_checkpoint(self) -> None:
        eng = GameEngine(self.levels[7], I18n("hu"))  # Level 8 timed switch
        sw = next(s for s in eng.switches if s.duration > 0)
        d1 = next(d for d in eng.doors if d.did == "d1")
        eng._toggle_switch(sw)
        self.assertTrue(d1.is_open)
        for _ in range(int((sw.duration + 0.5) * 30)):
            eng.step(1 / 30.0)
        self.assertFalse(d1.is_open)

        # Conveyor & crusher in Level 10
        eng10 = GameEngine(self.levels[9], I18n("hu"))
        ts = eng10.ts
        v = eng10.penguins[0]
        v.x, v.y = 10 * ts, 12 * ts + (ts - 34)
        x0 = v.x
        for _ in range(25):
            eng10.step(1 / 60.0)
        self.assertGreater(v.x, x0 + 20)

        # Checkpoint save & restore after death
        cp = eng10.checkpoints[0]
        v.x, v.y = cp.tx * ts, cp.ty * ts
        eng10.step(1 / 60.0)
        self.assertTrue(cp.reached)
        self.assertTrue(eng10.has_checkpoint())
        eng10.hurt_penguin(v, 3)
        self.assertEqual(eng10.status, "failed")
        self.assertTrue(eng10.restore_checkpoint())
        self.assertEqual(eng10.status, "playing")
        self.assertTrue(all(p.alive and p.hp == p.max_hp for p in eng10.penguins))

    def test_bosses_open_exit_gates_on_defeat(self) -> None:
        for lv_idx, boss_kind in ((8, "boss_frost"), (14, "boss_magma")):
            eng = GameEngine(self.levels[lv_idx], I18n("en"))
            boss = next(e for e in eng.enemies if e.kind == boss_kind)
            gate = next(d for d in eng.doors if d.did == "d_boss")
            self.assertFalse(gate.is_open)
            for _ in range(boss.max_hp):
                boss.hurt_timer = 0.0
                eng._damage_enemy(boss, 1, attack_dir=1)
            self.assertFalse(boss.alive)
            self.assertTrue(gate.is_open)

    def test_episode_unlock_progression_and_gems(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            prog = ProgressData()
            self.assertTrue(prog.is_episode_unlocked(1))
            self.assertFalse(prog.is_episode_unlocked(2))
            self.assertFalse(prog.is_episode_unlocked(3))
            for lv in range(1, 5):
                prog.mark_completed(lv, 15)
            self.assertTrue(prog.is_episode_unlocked(2))
            self.assertFalse(prog.is_episode_unlocked(3))
            for lv in range(5, 10):
                prog.mark_completed(lv, 15, got_gem=(lv == 5))
            self.assertTrue(prog.is_episode_unlocked(3))
            save_progress(prog, tmp)
            loaded = load_progress(tmp)
            self.assertEqual(loaded.unlocked_level, 10)
            self.assertIn(5, loaded.gem_levels)

    def test_all_15_levels_solvability_and_reachability(self) -> None:
        """Automated structural & reachability verification for every level 1..15."""
        for lv in self.levels:
            eng = GameEngine(lv, I18n("hu"))
            ts = eng.ts

            # 1. Spawns must be in open space above solid floor
            for hid, (sx, sy) in lv.spawns.items():
                self.assertNotIn(lv.tiles[sy][sx], SOLID_TILES, f"{lv.lid}: {hid} spawns inside solid")
                self.assertIn(lv.tiles[sy + 1][sx], SOLID_TILES | {"="}, f"{lv.lid}: {hid} spawns over air")

            # 2. All switch, plate, and boss targets must exist
            valid_ids = {d.did for d in eng.doors} | {el.eid for el in eng.elevators}
            controlled_doors: set[str] = set()
            for sw in eng.switches:
                for tid in sw.target_ids:
                    self.assertIn(tid, valid_ids, f"{lv.lid}: switch {sw.sid} bad target {tid}")
                    controlled_doors.add(tid)
            for pl in eng.plates:
                for tid in pl.target_ids:
                    self.assertIn(tid, valid_ids, f"{lv.lid}: plate {pl.pid} bad target {tid}")
                    controlled_doors.add(tid)
            for e in eng.enemies:
                for tid in e.target_ids:
                    self.assertIn(tid, valid_ids, f"{lv.lid}: enemy {e.eid} bad target {tid}")
                    controlled_doors.add(tid)

            # 3. Every uncontrolled closed door must have a matching key item in the level
            key_kinds = {it.kind for it in eng.items}
            for d in eng.doors:
                if not d.is_open and d.did not in controlled_doors:
                    self.assertIn(f"key_{d.color}", key_kinds, f"{lv.lid}: door {d.did} missing key_{d.color}")

            # 4. No ladder blocked by solid '#' directly above it
            for ty in range(1, lv.height):
                for tx in range(lv.width):
                    if lv.tiles[ty][tx] == "L" and lv.tiles[ty - 1][tx] in SOLID_TILES:
                        self.fail(f"{lv.lid}: ladder at ({tx},{ty}) blocked by {lv.tiles[ty-1][tx]} above")

            # 5. Every hook point 'H' must be within Bardos grapple range of a valid launch tile
            for ty in range(lv.height):
                for tx in range(lv.width):
                    if lv.tiles[ty][tx] == "H":
                        hx, hy = tx * ts + ts * 0.5, ty * ts + ts * 0.5
                        ok = False
                        for fy in range(lv.height - 1):
                            for fx in range(lv.width):
                                if lv.tiles[fy][fx] not in SOLID_TILES and lv.tiles[fy + 1][fx] in (SOLID_TILES | {"="}):
                                    px, py = fx * ts + ts * 0.5, fy * ts + ts * 0.5
                                    if (hx - px) ** 2 + (hy - py) ** 2 <= 310 ** 2:
                                        ok = True
                                        break
                            if ok:
                                break
                        self.assertTrue(ok, f"{lv.lid}: hook point ({tx},{ty}) unreachable")

            # 6. Ep 2 & Ep 3 levels must be multi-screen with checkpoint & secret crystal
            if lv.episode >= 2:
                self.assertGreaterEqual(lv.width, 48, f"{lv.lid} should be multi-screen")
                self.assertGreaterEqual(len(eng.checkpoints), 1, f"{lv.lid} missing checkpoint")
                self.assertGreaterEqual(eng.gems_total, 1, f"{lv.lid} missing secret crystal")


    def test_only_villam_can_jump(self) -> None:
        eng = GameEngine(self.levels[0], I18n("hu"))
        # Settle all 3 penguins on ground
        for _ in range(10):
            eng.step(1 / 60.0)
        v, b, p = eng.penguins

        # Villam CAN jump
        self.assertTrue(v.can_jump)
        eng.active_idx = 0
        eng.step(1 / 60.0, jump_pressed=True)
        self.assertLess(v.vy, -400.0)
        self.assertFalse(v.on_ground)

        # Bardos CANNOT jump from ground
        self.assertFalse(b.can_jump)
        eng.active_idx = 1
        by0 = b.y
        eng.step(1 / 60.0, jump_pressed=True)
        self.assertEqual(b.vy, 0.0)
        self.assertTrue(b.on_ground)
        self.assertAlmostEqual(b.y, by0, delta=0.5)

        # Pajzsi CANNOT jump from ground
        self.assertFalse(p.can_jump)
        eng.active_idx = 2
        py0 = p.y
        eng.step(1 / 60.0, jump_pressed=True)
        self.assertEqual(p.vy, 0.0)
        self.assertTrue(p.on_ground)
        self.assertAlmostEqual(p.y, py0, delta=0.5)

    def test_pajzsi_glides_across_chasm_without_jumping(self) -> None:
        eng = GameEngine(self.levels[2], I18n("hu"))  # Level 3
        ts = eng.ts
        pajzsi = eng.penguins[2]
        eng.active_idx = 2
        # Place Pajzsi on high ledge (22, 7) with shield overhead and walk right (NO jump)
        pajzsi.x = 22 * ts
        pajzsi.y = 8 * ts - 34
        pajzsi.shield_up = True
        pajzsi.facing = 1
        hp0 = pajzsi.hp
        for _ in range(130):
            eng.step(1 / 60.0, move_x=1, jump_pressed=False)
        self.assertEqual(pajzsi.hp, hp0)
        self.assertGreaterEqual(pajzsi.x, 28.5 * ts)

    def test_flush_crate_socket_walkover_for_non_jumper(self) -> None:
        eng = GameEngine(self.levels[4], I18n("hu"))  # Level 5
        ts = eng.ts
        crate = eng.crates[0]
        plate = eng.plates[0]
        door = next(d for d in eng.doors if d.did == "d1")
        # Socket crate into recessed pressure plate at (15, 13)
        crate.x = plate.tx * ts + 3
        crate.y = (plate.ty + 1) * ts - crate.h
        eng.step(1 / 60.0)
        self.assertTrue(plate.pressed)
        self.assertTrue(door.is_open)
        # Non-jumping Bardos walks right across the socketed crate without jumping
        b = eng.penguins[1]
        eng.active_idx = 1
        b.x = 13 * ts
        b.y = 13 * ts - 34
        for _ in range(90):
            eng.step(1 / 60.0, move_x=1, jump_pressed=False)
        self.assertGreater(b.x, 16.5 * ts)

    def test_strict_per_hero_reachability_all_15_levels(self) -> None:
        """BFS verifying Villam (jump), Bardos (NO jump), and Pajzsi (NO jump) all reach Exit on all 15 levels."""
        from collections import deque
        import math

        solid = {"#", "I", "<", ">"}  # 'B' is broken by Villam
        for lv in self.levels:
            H, W = lv.height, lv.width
            grid = lv.tiles

            def tile(x: int, y: int) -> str:
                if x < 0 or y < 0 or x >= W or y >= H:
                    return "#"
                return grid[y][x]

            elev_support: set[tuple[int, int]] = set()
            elev_groups: list[list[tuple[int, int]]] = []
            for o in lv.objects:
                if o.get("type") == "elevator":
                    x0 = min(int(o["tx"]), int(o["tx"]) + int(o.get("dx", 0)))
                    x1 = max(int(o["tx"]), int(o["tx"]) + int(o.get("dx", 0))) + int(o.get("width_tiles", 2)) - 1
                    y0 = min(int(o["ty"]), int(o["ty"]) + int(o.get("dy", 0)))
                    y1 = max(int(o["ty"]), int(o["ty"]) + int(o.get("dy", 0)))
                    grp: list[tuple[int, int]] = []
                    for ey in range(y0, y1 + 1):
                        for ex in range(x0, x1 + 1):
                            elev_support.add((ex, ey))
                            grp.append((ex, ey - 1))
                    elev_groups.append(grp)

            hooks = [(x, y) for y in range(H) for x in range(W) if grid[y][x] == "H"]

            for hid in ("villam", "bardos", "pajzsi"):
                sx, sy = lv.spawns[hid]
                vis: set[tuple[int, int]] = {(sx, sy)}
                q: deque[tuple[int, int]] = deque([(sx, sy)])

                def push(nx: int, ny: int) -> None:
                    if nx < 0 or ny < 0 or nx >= W or ny >= H:
                        return
                    t = tile(nx, ny)
                    if t in solid or t == "^" or (t == "~" and hid != "villam"):
                        return
                    if (nx, ny) not in vis:
                        vis.add((nx, ny))
                        q.append((nx, ny))

                while q:
                    x, y = q.popleft()
                    t = tile(x, y)
                    below = tile(x, y + 1)
                    sup = (below in solid) or (below in ("=", "L")) or ((x, y + 1) in elev_support) or (hid == "villam" and t == "~")

                    if sup or t == "L" or (hid == "villam" and t == "~"):
                        push(x - 1, y)
                        push(x + 1, y)
                    if t == "L":
                        push(x, y - 1)
                        push(x, y + 1)
                    if below == "L":
                        push(x, y + 1)
                    if hid == "villam" and t == "~":
                        push(x, y - 1)
                        push(x, y + 1)
                    if hid == "pajzsi" and t == "U":
                        for nx, ny in ((x, y - 1), (x - 1, y), (x + 1, y), (x - 1, y - 1), (x + 1, y - 1)):
                            push(nx, ny)
                    if not sup and t != "L" and not (hid == "villam" and t == "~"):
                        push(x, y + 1)
                        if tile(x - 1, y) not in solid:
                            push(x - 1, y + 1)
                        if tile(x + 1, y) not in solid:
                            push(x + 1, y + 1)
                        if hid == "pajzsi":
                            if tile(x - 1, y) not in solid and tile(x - 2, y) not in solid:
                                push(x - 2, y + 1)
                            if tile(x + 1, y) not in solid and tile(x + 2, y) not in solid:
                                push(x + 2, y + 1)
                    for grp in elev_groups:
                        if (x, y) in grp:
                            for gx, gy in grp:
                                push(gx, gy)
                    if hid == "bardos" and sup:
                        for hx, hy in hooks:
                            if math.hypot(hx - x, hy - y) <= 7.6:
                                push(hx, hy + 1)
                                for dx in range(-3, 4):
                                    for dy in range(-1, 2):
                                        push(hx + dx, hy + 1 + dy)
                    if hid == "villam" and sup:
                        for dy in range(1, 4):
                            if tile(x, y - dy) in solid:
                                break
                            push(x, y - dy)
                            for dx in range(-4, 5):
                                push(x + dx, y - dy)

                reached_exit = any(grid[y][x] == "E" and (x, y) in vis for y in range(H) for x in range(W))
                self.assertTrue(reached_exit, f"{lv.lid}: {hid} cannot reach Exit E under Villam-only jump rule")


if __name__ == "__main__":
    unittest.main()
