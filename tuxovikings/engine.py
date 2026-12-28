"""Core simulation engine for Tuxo Vikings v0.2.0: physics, abilities, new mechanics & bosses."""
from __future__ import annotations

import copy
import math
from typing import Any, Callable
import pygame

from .entities import (
    PENGUIN_H,
    PENGUIN_W,
    Checkpoint,
    Crate,
    Crusher,
    Door,
    Elevator,
    Enemy,
    Icicle,
    Particle,
    Penguin,
    PickupItem,
    PressurePlate,
    Projectile,
    Switch,
)
from .i18n import I18n
from .level_data import ONE_WAY_TILES, SOLID_TILES, LevelSpec
from . import theme

GRAVITY = 1160.0
MAX_FALL = 640.0
GLIDE_MAX_FALL = 92.0
UPDRAFT_SPEED = -240.0
CONVEYOR_SPEED = 105.0
SWIM_SPEED = 175.0
CLIMB_SPEED = 170.0
HERO_ORDER = ["villam", "bardos", "pajzsi"]


class GameEngine:
    def __init__(
        self,
        level: LevelSpec,
        i18n: I18n,
        sfx_cb: Callable[[str], None] | None = None,
    ) -> None:
        self.spec = level
        self.i18n = i18n
        self.sfx = sfx_cb or (lambda _name: None)
        self.ts = theme.TILE_SIZE

        self.width = level.width
        self.height = level.height
        self.tiles: list[list[str]] = [row[:] for row in level.tiles]

        self.penguins: list[Penguin] = []
        for hid in HERO_ORDER:
            tx, ty = level.spawns[hid]
            px = tx * self.ts + (self.ts - PENGUIN_W) * 0.5
            py = (ty + 1) * self.ts - PENGUIN_H
            self.penguins.append(Penguin(hid=hid, x=px, y=py))

        self.active_idx: int = 0
        self.doors: list[Door] = []
        self.switches: list[Switch] = []
        self.plates: list[PressurePlate] = []
        self.crates: list[Crate] = []
        self.crushers: list[Crusher] = []
        self.icicles: list[Icicle] = []
        self.checkpoints: list[Checkpoint] = []
        self.elevators: list[Elevator] = []
        self.items: list[PickupItem] = []
        self.enemies: list[Enemy] = []
        self.projectiles: list[Projectile] = []
        self.particles: list[Particle] = []

        self._load_objects(level.objects)

        self.status: str = "playing"  # "playing", "won", "failed"
        self.fallen_name: str = ""
        self.toast: str = ""
        self.toast_timer: float = 0.0
        self.time_elapsed: float = 0.0
        self.gems_total: int = sum(1 for it in self.items if it.kind == "gem")
        self.gems_collected: int = 0

        self.checkpoint_snapshot: dict[str, Any] | None = None

        ax, ay = self.active_penguin.center
        self.cam_x: float = ax
        self.cam_y: float = ay

    def _load_objects(self, objs: list[dict]) -> None:
        ts = self.ts
        for obj in objs:
            kind = obj.get("type")
            if kind == "door":
                op = bool(obj.get("open", False))
                self.doors.append(
                    Door(
                        did=str(obj["id"]),
                        tx=int(obj["tx"]),
                        ty=int(obj["ty"]),
                        height=int(obj.get("height", 2)),
                        color=str(obj.get("color", "gold")),
                        is_open=op,
                        base_open=op,
                    )
                )
            elif kind == "switch":
                tids = obj.get("target_ids")
                if tids is None:
                    tids = [obj["target_id"]] if "target_id" in obj else []
                self.switches.append(
                    Switch(
                        sid=str(obj["id"]),
                        tx=int(obj["tx"]),
                        ty=int(obj["ty"]),
                        target_ids=[str(x) for x in tids],
                        toggled=bool(obj.get("toggled", False)),
                        kind=str(obj.get("kind", "lever")),
                        duration=float(obj.get("duration", 0.0)),
                    )
                )
            elif kind == "plate":
                tids = obj.get("target_ids") or ([obj["target_id"]] if "target_id" in obj else [])
                self.plates.append(
                    PressurePlate(
                        pid=str(obj["id"]),
                        tx=int(obj["tx"]),
                        ty=int(obj["ty"]),
                        target_ids=[str(x) for x in tids],
                    )
                )
            elif kind == "crate":
                tx, ty = int(obj["tx"]), int(obj["ty"])
                self.crates.append(
                    Crate(
                        cid=str(obj["id"]),
                        x=tx * ts + 4,
                        y=(ty + 1) * ts - 40,
                    )
                )
            elif kind == "crusher":
                self.crushers.append(
                    Crusher(
                        cid=str(obj["id"]),
                        tx=int(obj["tx"]),
                        ty=int(obj["ty"]),
                        height_tiles=int(obj.get("height", 2)),
                        cycle=float(obj.get("cycle", 2.8)),
                        phase=float(obj.get("phase", 0.0)),
                        timer=float(obj.get("phase", 0.0)),
                    )
                )
            elif kind == "icicle":
                tx, ty = int(obj["tx"]), int(obj["ty"])
                self.icicles.append(
                    Icicle(
                        iid=str(obj["id"]),
                        tx=tx,
                        ty=ty,
                        x=tx * ts + (ts - 18) * 0.5,
                        y=ty * ts,
                    )
                )
            elif kind == "checkpoint":
                self.checkpoints.append(
                    Checkpoint(
                        cpid=str(obj["id"]),
                        tx=int(obj["tx"]),
                        ty=int(obj["ty"]),
                    )
                )
            elif kind == "elevator":
                sx = float(obj["tx"]) * ts
                sy = float(obj["ty"]) * ts
                ex = sx + float(obj.get("dx", 0)) * ts
                ey = sy + float(obj.get("dy", 0)) * ts
                self.elevators.append(
                    Elevator(
                        eid=str(obj["id"]),
                        start_x=sx,
                        start_y=sy,
                        end_x=ex,
                        end_y=ey,
                        width_px=int(obj.get("width_tiles", 2)) * ts,
                        speed=float(obj.get("speed", 95.0)),
                        active=bool(obj.get("active", True)),
                    )
                )
            elif kind == "item":
                self.items.append(
                    PickupItem(
                        iid=str(obj["id"]),
                        kind=str(obj["kind"]),
                        x=int(obj["tx"]) * ts + 7,
                        y=int(obj["ty"]) * ts + 10,
                    )
                )
            elif kind == "enemy":
                ekind = str(obj.get("kind", "patrol"))
                tx = int(obj["tx"])
                ty = int(obj["ty"])
                min_tx = int(obj.get("min_tx", tx - 2))
                max_tx = int(obj.get("max_tx", tx + 2))
                w = 48 if ekind == "boss_frost" else (54 if ekind == "boss_magma" else 30)
                h = 52 if ekind == "boss_frost" else (44 if ekind == "boss_magma" else 32)
                default_hp = 5 if ekind == "boss_frost" else (6 if ekind == "boss_magma" else 1)
                default_spd = (
                    0.0 if ekind == "shooter"
                    else (68.0 if ekind == "shield_guard"
                    else (92.0 if ekind in ("flyer", "boss_frost", "boss_magma") else 78.0))
                )
                tids = obj.get("target_ids") or ([obj["target_id"]] if "target_id" in obj else [])
                self.enemies.append(
                    Enemy(
                        eid=str(obj["id"]),
                        kind=ekind,
                        x=tx * ts + 4,
                        y=(ty + 1) * ts - h,
                        min_x=min_tx * ts + 4,
                        max_x=(max_tx + 1) * ts - w - 4,
                        facing=int(obj.get("facing", -1)),
                        hp=int(obj.get("hp", default_hp)),
                        max_hp=int(obj.get("hp", default_hp)),
                        speed=float(obj.get("speed", default_spd)),
                        shoot_interval=float(obj.get("shoot_interval", 2.0)),
                        w=w,
                        h=h,
                        target_ids=[str(x) for x in tids],
                    )
                )

    @property
    def active_penguin(self) -> Penguin:
        return self.penguins[self.active_idx]

    @property
    def active_boss(self) -> Enemy | None:
        for e in self.enemies:
            if e.is_boss and e.alive:
                return e
        return None

    def has_checkpoint(self) -> bool:
        return self.checkpoint_snapshot is not None

    def _save_checkpoint(self, cp: Checkpoint) -> None:
        ts = self.ts
        base_x = cp.tx * ts
        base_y = (cp.ty + 1) * ts - PENGUIN_H
        self.checkpoint_snapshot = {
            "cp_x": base_x,
            "cp_y": base_y,
            "tiles": [row[:] for row in self.tiles],
            "doors": [(d.did, d.is_open) for d in self.doors],
            "switches": [(s.sid, s.toggled) for s in self.switches if s.duration <= 0],
            "items": [(it.iid, it.collected) for it in self.items],
            "enemies": [(e.eid, e.alive, e.hp) for e in self.enemies],
            "crates": [(c.cid, c.x, c.y) for c in self.crates],
            "inventories": [list(p.inventory) for p in self.penguins],
            "gems_collected": self.gems_collected,
        }

    def restore_checkpoint(self) -> bool:
        if self.checkpoint_snapshot is None:
            return False
        snap = self.checkpoint_snapshot
        self.tiles = [row[:] for row in snap["tiles"]]
        dmap = dict(snap["doors"])
        for d in self.doors:
            d.is_open = dmap.get(d.did, d.base_open)
        smap = dict(snap["switches"])
        for s in self.switches:
            if s.duration > 0:
                s.toggled = False
                s.timer = 0.0
            else:
                s.toggled = smap.get(s.sid, False)
        imap = dict(snap["items"])
        for it in self.items:
            it.collected = imap.get(it.iid, False)
        emap = {eid: (al, hp) for eid, al, hp in snap["enemies"]}
        for e in self.enemies:
            if e.eid in emap:
                e.alive, e.hp = emap[e.eid]
        cmap = {cid: (cx, cy) for cid, cx, cy in snap["crates"]}
        for c in self.crates:
            if c.cid in cmap:
                c.x, c.y = cmap[c.cid]
                c.vx, c.vy = 0.0, 0.0

        cx, cy = snap["cp_x"], snap["cp_y"]
        for idx, p in enumerate(self.penguins):
            p.x = cx + (idx - 1) * 14
            p.y = cy
            p.vx, p.vy = 0.0, 0.0
            p.hp = p.max_hp
            p.alive = True
            p.invuln_timer = 1.0
            p.grapple_active = False
            p.grapple_hanging = False
            p.dash_timer = 0.0
            p.inventory = list(snap["inventories"][idx])

        self.gems_collected = snap["gems_collected"]
        self.projectiles.clear()
        self.particles.clear()
        self.status = "playing"
        self.fallen_name = ""
        self.cam_x, self.cam_y = self.active_penguin.center
        return True

    def set_toast(self, text: str, duration: float = 2.6) -> None:
        self.toast = text
        self.toast_timer = duration

    def hero_name(self, hid: str) -> str:
        return self.i18n.t(f"hero_{hid}_name")

    def item_name(self, kind: str) -> str:
        return self.i18n.t(f"item_{kind}")

    def switch_penguin(self, idx: int | None = None) -> None:
        if self.status != "playing":
            return
        if idx is None:
            self.active_idx = (self.active_idx + 1) % len(self.penguins)
        elif 0 <= idx < len(self.penguins):
            self.active_idx = idx
        self.sfx("ui_click")

    def tile_at(self, tx: int, ty: int) -> str:
        if tx < 0 or ty < 0 or tx >= self.width or ty >= self.height:
            return "#"
        return self.tiles[ty][tx]

    def _solid_rects_in_region(self, rect: pygame.Rect, include_crates: bool = True, exclude_crate: Crate | None = None) -> list[pygame.Rect]:
        ts = self.ts
        x0 = max(0, rect.left // ts - 1)
        x1 = min(self.width - 1, rect.right // ts + 1)
        y0 = max(0, rect.top // ts - 1)
        y1 = min(self.height - 1, rect.bottom // ts + 1)
        out: list[pygame.Rect] = []
        for ty in range(y0, y1 + 1):
            row = self.tiles[ty]
            for tx in range(x0, x1 + 1):
                if row[tx] in SOLID_TILES:
                    out.append(pygame.Rect(tx * ts, ty * ts, ts, ts))
        for d in self.doors:
            if not d.is_open:
                dr = d.rect(ts)
                if dr.colliderect(rect.inflate(4, 4)):
                    out.append(dr)
        if include_crates:
            for c in self.crates:
                if c is not exclude_crate and c.rect.colliderect(rect.inflate(4, 4)):
                    out.append(c.rect)
        return out

    def _one_way_rects(self, exclude_penguin: Penguin) -> list[pygame.Rect]:
        out: list[pygame.Rect] = [el.rect for el in self.elevators]
        for other in self.penguins:
            if other is not exclude_penguin:
                sr = other.shield_platform_rect()
                if sr is not None:
                    out.append(sr)
        return out

    def _spawn_particles(
        self,
        x: float,
        y: float,
        color: tuple[int, int, int],
        count: int = 8,
        speed: float = 120.0,
    ) -> None:
        for i in range(count):
            ang = (2.0 * math.pi * i) / max(1, count) + 0.3
            sp = speed * (0.55 + 0.45 * ((i * 37) % 10) / 10.0)
            self.particles.append(
                Particle(
                    x=x,
                    y=y,
                    vx=math.cos(ang) * sp,
                    vy=math.sin(ang) * sp - 40.0,
                    color=color,
                    life=0.38,
                    max_life=0.38,
                    size=4 + (i % 3),
                )
            )

    def _apply_targets(self, target_ids: list[str], force_state: bool | None = None) -> None:
        for tid in target_ids:
            for d in self.doors:
                if d.did == tid:
                    new_open = (not d.is_open) if force_state is None else force_state
                    if new_open != d.is_open:
                        d.is_open = new_open
                        if d.is_open:
                            self.sfx("door_open")
            for el in self.elevators:
                if el.eid == tid:
                    el.active = (not el.active) if force_state is None else force_state

    def _toggle_switch(self, sw: Switch, by_grapple: bool = False) -> None:
        ts = self.ts
        if sw.duration > 0.0:
            was_on = sw.toggled
            sw.toggled = True
            sw.timer = sw.duration
            self.sfx("switch")
            self._spawn_particles(sw.tx * ts + ts * 0.5, sw.ty * ts + ts * 0.5, theme.ACCENT_GOLD, 10)
            if not was_on:
                self._apply_targets(sw.target_ids, force_state=True)
            self.set_toast(self.i18n.t("msg_switch_timed", sec=int(round(sw.duration))))
            return

        sw.toggled = not sw.toggled
        self.sfx("switch")
        self._spawn_particles(sw.tx * ts + ts * 0.5, sw.ty * ts + ts * 0.5, theme.ACCENT_GOLD, 10)
        self._apply_targets(sw.target_ids, force_state=None)
        if by_grapple:
            self.set_toast(self.i18n.t("msg_grapple_lever"))
        else:
            self.set_toast(self.i18n.t("msg_switch_toggled"))

    # --- Player Actions ---

    def trigger_primary(self) -> None:
        if self.status != "playing":
            return
        p = self.active_penguin
        if not p.alive:
            return
        if p.hid == "villam":
            if p.dash_cooldown <= 0.0 and p.dash_timer <= 0.0:
                p.dash_timer = 0.28
                p.dash_cooldown = 0.50
                p.vx = p.facing * 520.0
                self.sfx("dash")
                self._spawn_particles(*p.center, theme.HERO_COLORS["villam"], 8, 90.0)
        elif p.hid == "bardos":
            if p.sword_cooldown <= 0.0:
                p.sword_timer = 0.22
                p.sword_cooldown = 0.35
                self.sfx("sword")
                self._apply_sword_hit(p)
        elif p.hid == "pajzsi":
            p.shield_up = not p.shield_up
            self.sfx("ui_click")

    def trigger_secondary(self) -> None:
        if self.status != "playing":
            return
        p = self.active_penguin
        if not p.alive:
            return
        if p.hid == "bardos":
            if p.shoot_cooldown <= 0.0:
                p.shoot_cooldown = 0.45
                cx, cy = p.center
                self.projectiles.append(
                    Projectile(
                        x=cx + p.facing * 16,
                        y=cy - 2,
                        vx=p.facing * 490.0,
                        vy=0.0,
                        from_player=True,
                        kind="ice_arrow",
                        life=1.6,
                    )
                )
                self.sfx("shoot")
        else:
            self.trigger_primary()

    def trigger_interact_or_grapple(self) -> None:
        if self.status != "playing":
            return
        p = self.active_penguin
        if not p.alive:
            return
        ts = self.ts

        if p.hid == "bardos" and p.grapple_active:
            p.grapple_active = False
            p.grapple_hanging = False
            return

        pr = p.rect.inflate(18, 12)
        for sw in self.switches:
            if pr.colliderect(sw.rect(ts)):
                self._toggle_switch(sw)
                return

        if p.hid == "bardos":
            self._fire_grapple(p)

    def _line_of_sight(self, x0: float, y0: float, x1: float, y1: float) -> bool:
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(4, int(dist / 12.0))
        ts = self.ts
        for i in range(1, steps):
            t = i / steps
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            tx, ty = int(px // ts), int(py // ts)
            if self.tile_at(tx, ty) in SOLID_TILES:
                return False
            for d in self.doors:
                if not d.is_open and d.rect(ts).collidepoint(int(px), int(py)):
                    return False
        return True

    def _fire_grapple(self, p: Penguin) -> bool:
        ts = self.ts
        cx, cy = p.center
        max_range = 315.0

        best_sw: Switch | None = None
        best_sw_d = max_range + 1.0
        for sw in self.switches:
            sx = sw.tx * ts + ts * 0.5
            sy = sw.ty * ts + ts * 0.5
            dx = sx - cx
            dy = sy - cy
            if dx * p.facing < -16:
                continue
            d = math.hypot(dx, dy)
            if d <= max_range and d < best_sw_d and self._line_of_sight(cx, cy, sx, sy):
                best_sw = sw
                best_sw_d = d

        best_hook: tuple[float, float] | None = None
        best_hook_d = max_range + 1.0
        for ty in range(self.height):
            for tx in range(self.width):
                if self.tiles[ty][tx] != "H":
                    continue
                hx = tx * ts + ts * 0.5
                hy = ty * ts + ts * 0.5
                dx = hx - cx
                dy = hy - cy
                if dx * p.facing < -20:
                    continue
                d = math.hypot(dx, dy)
                if 20.0 <= d <= max_range and d < best_hook_d and self._line_of_sight(cx, cy, hx, hy):
                    best_hook = (hx, hy)
                    best_hook_d = d

        if best_sw is not None and (best_hook is None or best_sw_d <= best_hook_d):
            sx = best_sw.tx * ts + ts * 0.5
            sy = best_sw.ty * ts + ts * 0.5
            p.grapple_visual_timer = 0.28
            p.grapple_visual_end = (sx, sy)
            self.sfx("grapple")
            self._toggle_switch(best_sw, by_grapple=True)
            return True

        if best_hook is not None:
            p.grapple_active = True
            p.grapple_hanging = False
            p.grapple_tx, p.grapple_ty = best_hook
            p.on_ladder = False
            self.sfx("grapple")
            return True

        return False

    def _apply_sword_hit(self, p: Penguin) -> None:
        ts = self.ts
        if p.facing >= 0:
            srect = pygame.Rect(int(p.x + PENGUIN_W - 2), int(p.y + 2), 46, PENGUIN_H - 4)
        else:
            srect = pygame.Rect(int(p.x - 44), int(p.y + 2), 46, PENGUIN_H - 4)
        for e in self.enemies:
            if e.alive and srect.colliderect(e.rect):
                self._damage_enemy(e, 1, attack_dir=p.facing)
        for sw in self.switches:
            if srect.colliderect(sw.rect(ts)):
                self._toggle_switch(sw)

    def _damage_enemy(self, e: Enemy, dmg: int, attack_dir: int = 0) -> bool:
        if not e.alive or e.hurt_timer > 0.0:
            return False
        # Shielded guard blocks attacks from the direction it is facing!
        if e.kind == "shield_guard" and attack_dir != 0 and (attack_dir * e.facing < 0):
            self.sfx("shield_block")
            self._spawn_particles(e.x + e.w * 0.5, e.y + e.h * 0.5, theme.ACCENT_GOLD, 6, 110.0)
            self.set_toast(self.i18n.t("msg_enemy_shield"), 2.0)
            return False

        e.hp -= dmg
        e.hurt_timer = 0.30 if e.is_boss else 0.10
        self._spawn_particles(e.x + e.w * 0.5, e.y + e.h * 0.5, theme.ACCENT_CORAL, 12, 150.0)
        if e.hp <= 0:
            e.hp = 0
            e.alive = False
            if e.is_boss:
                self.sfx("boss_defeat")
                boss_name = self.i18n.t(f"{e.kind}_name")
                self.set_toast(self.i18n.t("msg_boss_defeated", boss=boss_name), 3.6)
                if e.target_ids:
                    self._apply_targets(e.target_ids, force_state=True)
            else:
                self.sfx("hurt")
        else:
            self.sfx("boss_hit" if e.is_boss else "hurt")
        return True

    def pass_item(self) -> bool:
        if self.status != "playing":
            return False
        src = self.active_penguin
        if not src.inventory:
            self.set_toast(self.i18n.t("msg_no_item"))
            return False
        sx, sy = src.center
        best: Penguin | None = None
        best_d = self.ts * 2.7
        for other in self.penguins:
            if other is src or not other.alive:
                continue
            ox, oy = other.center
            d = math.hypot(ox - sx, oy - sy)
            if d < best_d:
                best = other
                best_d = d
        if best is None:
            self.set_toast(self.i18n.t("msg_no_neighbor"))
            return False
        item = src.inventory.pop(0)
        best.inventory.append(item)
        self.sfx("pickup")
        self.set_toast(
            self.i18n.t(
                "msg_passed",
                src=self.hero_name(src.hid),
                item=self.item_name(item),
                dst=self.hero_name(best.hid),
            )
        )
        return True

    def use_food(self) -> bool:
        if self.status != "playing":
            return False
        p = self.active_penguin
        if "fish" not in p.inventory:
            self.set_toast(self.i18n.t("msg_no_food"))
            return False
        if p.hp >= p.max_hp:
            self.set_toast(self.i18n.t("msg_full_hp", name=self.hero_name(p.hid)))
            return False
        p.inventory.remove("fish")
        p.hp = min(p.max_hp, p.hp + 1)
        self.sfx("pickup")
        self._spawn_particles(*p.center, theme.GOOD, 10, 100.0)
        self.set_toast(self.i18n.t("msg_healed", name=self.hero_name(p.hid)))
        return True

    def hurt_penguin(self, p: Penguin, dmg: int = 1, knock_x: float = 0.0) -> None:
        if not p.alive or p.invuln_timer > 0.0:
            return
        p.hp -= dmg
        p.invuln_timer = 1.05
        p.vy = -260.0
        if knock_x != 0.0:
            p.vx = knock_x
        self._spawn_particles(*p.center, theme.BAD, 10, 130.0)
        if p.hp <= 0:
            p.hp = 0
            p.alive = False
            self.status = "failed"
            self.fallen_name = self.hero_name(p.hid)
            self.sfx("death")
        else:
            self.sfx("hurt")

    # --- Per-frame Simulation ---

    def step(
        self,
        dt: float,
        *,
        move_x: int = 0,
        move_y: int = 0,
        jump_pressed: bool = False,
    ) -> None:
        dt = min(dt, 0.04)
        self.time_elapsed += dt
        if self.toast_timer > 0.0:
            self.toast_timer = max(0.0, self.toast_timer - dt)

        self._update_particles(dt)
        if self.status != "playing":
            return

        self._update_timed_switches(dt)
        self._update_elevators(dt)
        self._update_crates(dt)
        self._update_pressure_plates()
        self._update_crushers(dt)
        self._update_icicles(dt)

        for idx, p in enumerate(self.penguins):
            is_active = idx == self.active_idx
            self._update_penguin(
                p,
                dt,
                move_x=move_x if is_active else 0,
                move_y=move_y if is_active else 0,
                jump_pressed=jump_pressed if is_active else False,
            )

        self._update_enemies(dt)
        self._update_projectiles(dt)
        self._check_pickups_checkpoints_and_exit()

        ax, ay = self.active_penguin.center
        lerp = min(1.0, dt * 8.5)
        self.cam_x += (ax - self.cam_x) * lerp
        self.cam_y += (ay - self.cam_y) * lerp

    def _update_timed_switches(self, dt: float) -> None:
        for sw in self.switches:
            if sw.duration > 0.0 and sw.toggled:
                sw.timer -= dt
                if sw.timer <= 0.0:
                    sw.timer = 0.0
                    sw.toggled = False
                    self._apply_targets(sw.target_ids, force_state=False)

    def _update_pressure_plates(self) -> None:
        ts = self.ts
        for pl in self.plates:
            pr = pl.rect(ts).inflate(2, 6)
            now_pressed = False
            for p in self.penguins:
                if p.alive and p.rect.colliderect(pr):
                    now_pressed = True
                    break
            if not now_pressed:
                for c in self.crates:
                    if c.rect.colliderect(pr):
                        now_pressed = True
                        break
            if now_pressed != pl.pressed:
                pl.pressed = now_pressed
                if pl.pressed:
                    self.sfx("plate")
                self._apply_targets(pl.target_ids, force_state=pl.pressed)

    def _update_crates(self, dt: float) -> None:
        ts = self.ts
        for c in self.crates:
            # Conveyor push under crate
            tx_b = int((c.x + c.w * 0.5) // ts)
            ty_b = int((c.y + c.h + 2) // ts)
            under = self.tile_at(tx_b, ty_b)
            if under == "<":
                c.vx = -CONVEYOR_SPEED * 0.75
            elif under == ">":
                c.vx = CONVEYOR_SPEED * 0.75

            c.x += c.vx * dt
            cr = c.rect
            for sr in self._solid_rects_in_region(cr, include_crates=True, exclude_crate=c):
                if cr.colliderect(sr):
                    if c.vx > 0:
                        c.x = float(sr.left - c.w)
                    elif c.vx < 0:
                        c.x = float(sr.right)
                    c.vx = 0.0
                    cr = c.rect
            c.vx *= 0.6

            c.vy = min(MAX_FALL, c.vy + GRAVITY * dt)
            c.y += c.vy * dt
            cr = c.rect
            for sr in self._solid_rects_in_region(cr, include_crates=True, exclude_crate=c):
                if cr.colliderect(sr):
                    if c.vy >= 0:
                        c.y = float(sr.top - c.h)
                        c.vy = 0.0
                    else:
                        c.y = float(sr.bottom)
                        c.vy = 0.0
                    cr = c.rect

    def _update_crushers(self, dt: float) -> None:
        ts = self.ts
        for cr in self.crushers:
            cr.timer = (cr.timer + dt) % cr.cycle
            ratio = cr.timer / cr.cycle
            cr.warning = 0.45 <= ratio < 0.60
            cr.extended = 0.60 <= ratio < 0.85
            if cr.extended:
                crect = cr.rect(ts)
                for p in self.penguins:
                    if p.alive and p.rect.colliderect(crect):
                        self.hurt_penguin(p, 1)

    def _update_icicles(self, dt: float) -> None:
        ts = self.ts
        for ic in self.icicles:
            if ic.state == "hanging":
                ix = ic.x + ic.w * 0.5
                for p in self.penguins:
                    if p.alive and abs(p.center[0] - ix) < ts * 1.35 and p.y > ic.y:
                        ic.state = "shaking"
                        ic.timer = 0.42
                        break
            elif ic.state == "shaking":
                ic.timer -= dt
                if ic.timer <= 0.0:
                    ic.state = "falling"
                    ic.vy = 40.0
                    self.sfx("icicle")
            elif ic.state == "falling":
                ic.vy = min(MAX_FALL, ic.vy + GRAVITY * 0.85 * dt)
                ic.y += ic.vy * dt
                ir = ic.rect
                hit = False
                for p in self.penguins:
                    if p.alive and p.rect.colliderect(ir):
                        if p.hid == "pajzsi" and p.shield_up:
                            self.sfx("shield_block")
                            self._spawn_particles(ic.x + 9, ic.y + 14, (200, 240, 255), 8, 110.0)
                        else:
                            self.hurt_penguin(p, 1)
                        hit = True
                        break
                if not hit:
                    ty = int((ic.y + ic.h) // ts)
                    tx = int((ic.x + ic.w * 0.5) // ts)
                    if self.tile_at(tx, ty) in SOLID_TILES:
                        hit = True
                if hit:
                    self._spawn_particles(ic.x + 9, ic.y + 20, (190, 236, 255), 8, 100.0)
                    ic.state = "broken"
                    ic.timer = 3.8
            elif ic.state == "broken":
                ic.timer -= dt
                if ic.timer <= 0.0:
                    ic.state = "hanging"
                    ic.y = ic.ty * ts
                    ic.vy = 0.0

    def _update_elevators(self, dt: float) -> None:
        for el in self.elevators:
            old_x, old_y = el.x, el.y
            if el.active:
                dist = math.hypot(el.end_x - el.start_x, el.end_y - el.start_y)
                if dist > 1.0:
                    step_p = (el.speed * dt) / dist
                    el.progress += step_p * el.direction
                    if el.progress >= 1.0:
                        el.progress = 1.0
                        el.direction = -1
                    elif el.progress <= 0.0:
                        el.progress = 0.0
                        el.direction = 1
                    el.x = el.start_x + (el.end_x - el.start_x) * el.progress
                    el.y = el.start_y + (el.end_y - el.start_y) * el.progress
            el.dx = el.x - old_x
            el.dy = el.y - old_y

            if el.dx != 0.0 or el.dy != 0.0:
                top_sensor = pygame.Rect(int(old_x), int(old_y) - 4, el.width_px, 8)
                for p in self.penguins:
                    if p.alive and p.on_ground and p.rect.colliderect(top_sensor):
                        p.x += el.dx
                        p.y += el.dy

    def _update_penguin(
        self,
        p: Penguin,
        dt: float,
        *,
        move_x: int,
        move_y: int,
        jump_pressed: bool,
    ) -> None:
        if not p.alive:
            return

        ts = self.ts
        p.invuln_timer = max(0.0, p.invuln_timer - dt)
        p.dash_cooldown = max(0.0, p.dash_cooldown - dt)
        p.sword_timer = max(0.0, p.sword_timer - dt)
        p.sword_cooldown = max(0.0, p.sword_cooldown - dt)
        p.shoot_cooldown = max(0.0, p.shoot_cooldown - dt)
        p.grapple_visual_timer = max(0.0, p.grapple_visual_timer - dt)

        if move_x != 0 and p.dash_timer <= 0.0:
            p.facing = 1 if move_x > 0 else -1

        # Grapple zip / hang mode
        if p.grapple_active:
            target_x = p.grapple_tx - PENGUIN_W * 0.5
            target_y = p.grapple_ty + 18.0
            dx = target_x - p.x
            dy = target_y - p.y
            dist = math.hypot(dx, dy)
            if dist > 10.0 and not p.grapple_hanging:
                step_d = min(dist, 540.0 * dt)
                p.x += (dx / dist) * step_d
                p.y += (dy / dist) * step_d
                p.vx, p.vy = 0.0, 0.0
            else:
                p.grapple_hanging = True
                p.x, p.y = target_x, target_y
                p.vx, p.vy = 0.0, 0.0
                if jump_pressed:
                    # Controlled grapple swing-off / vault onto the far ledge (not a ground jump)
                    p.grapple_active = False
                    p.grapple_hanging = False
                    p.vy = -440.0
                    p.vx = p.facing * 240.0
                    self.sfx("grapple")
                elif move_y > 0:
                    p.grapple_active = False
                    p.grapple_hanging = False
            return

        # Tile environment
        cx, cy = p.center
        tx_c, ty_c = int(cx // ts), int(cy // ts)
        tx_f, ty_f = int(cx // ts), int((p.y + PENGUIN_H - 2) // ts)
        tx_u, ty_u = int(cx // ts), int((p.y + PENGUIN_H + 2) // ts)
        under_tile = self.tile_at(tx_u, ty_u) if p.on_ground else "."

        on_ladder_tile = self.tile_at(tx_c, ty_c) == "L" or self.tile_at(tx_f, ty_f) == "L"
        p.in_water = self.tile_at(tx_c, ty_c) == "~" or self.tile_at(tx_f, ty_f) == "~"
        p.in_updraft = self.tile_at(tx_c, ty_c) == "U" or self.tile_at(tx_f, ty_f) == "U"
        p.on_ice = p.on_ground and under_tile == "I"

        if on_ladder_tile and move_y != 0:
            p.on_ladder = True
        elif not on_ladder_tile:
            p.on_ladder = False

        # Horizontal & vertical velocity
        conveyor_vx = -CONVEYOR_SPEED if under_tile == "<" else (CONVEYOR_SPEED if under_tile == ">" else 0.0)
        if p.dash_timer > 0.0:
            p.dash_timer = max(0.0, p.dash_timer - dt)
            p.vx = p.facing * 520.0
            p.vy = 0.0
        elif p.in_water and p.hid == "villam":
            p.vx = move_x * SWIM_SPEED
            p.vy = move_y * SWIM_SPEED
            if jump_pressed:
                p.vy = -345.0
        elif p.on_ladder:
            p.vx = move_x * (p.move_speed * 0.72)
            p.vy = move_y * CLIMB_SPEED
            if jump_pressed:
                p.on_ladder = False
                if p.can_jump:
                    p.vy = p.jump_speed * 0.85
                    self.sfx("jump")
        else:
            target_vx = move_x * p.move_speed * (0.55 if p.in_water else 1.0)
            if p.on_ice:
                accel = 380.0 if move_x != 0 else 150.0
                if p.vx < target_vx:
                    p.vx = min(target_vx, p.vx + accel * dt)
                elif p.vx > target_vx:
                    p.vx = max(target_vx, p.vx - accel * dt)
            else:
                p.vx = target_vx

            if jump_pressed and p.can_jump and (p.on_ground or p.in_water):
                p.vy = p.jump_speed * (0.72 if p.in_water else 1.0)
                p.on_ground = False
                self.sfx("jump")

            if p.in_updraft and p.hid == "pajzsi" and p.shield_up:
                p.vy = max(UPDRAFT_SPEED, p.vy - 920.0 * dt)
            else:
                p.vy += GRAVITY * dt
                if p.in_updraft and p.vy > 180.0:
                    p.vy = 180.0
                cap = GLIDE_MAX_FALL if (p.hid == "pajzsi" and p.shield_up and p.vy > 0) else MAX_FALL
                if p.vy > cap:
                    p.vy = cap

        if abs(p.vx) > 5.0:
            p.walk_anim += dt * 10.0

        # --- Move X + push crates + breakable wall + door unlock ---
        total_vx = p.vx + conveyor_vx
        p.x += total_vx * dt
        pr = p.rect

        # Push crates horizontally
        if move_x != 0:
            for c in self.crates:
                if pr.colliderect(c.rect) and abs((p.y + PENGUIN_H) - (c.y + c.h)) <= 14:
                    push_spd = 135.0 if p.hid == "villam" else 100.0
                    c.vx = move_x * push_spd

        # Auto-unlock door if carrying matching key
        for d in self.doors:
            if not d.is_open and pr.colliderect(d.rect(ts).inflate(4, 0)):
                key_kind = f"key_{d.color}"
                if key_kind in p.inventory:
                    p.inventory.remove(key_kind)
                    d.is_open = True
                    self.sfx("door_open")
                    self.set_toast(self.i18n.t("msg_door_unlocked", item=self.item_name(key_kind)))

        # Breakable wall smash for Villam during dash
        if p.hid == "villam" and p.dash_timer > 0.0:
            probe = pr.inflate(4, -4)
            x0 = max(0, probe.left // ts)
            x1 = min(self.width - 1, probe.right // ts)
            y0 = max(0, probe.top // ts)
            y1 = min(self.height - 1, probe.bottom // ts)
            broke = False
            for ty in range(y0, y1 + 1):
                for tx in range(x0, x1 + 1):
                    if self.tiles[ty][tx] == "B":
                        self.tiles[ty][tx] = "."
                        broke = True
                        self._spawn_particles(tx * ts + ts * 0.5, ty * ts + ts * 0.5, (186, 214, 240), 12, 160.0)
            if broke:
                self.sfx("wall_break")
                self.set_toast(self.i18n.t("msg_wall_broken"))

        for sr in self._solid_rects_in_region(pr):
            if pr.colliderect(sr):
                if total_vx > 0:
                    p.x = float(sr.left - PENGUIN_W)
                elif total_vx < 0:
                    p.x = float(sr.right)
                p.vx = 0.0
                pr = p.rect

        # --- Move Y + solid + one-way platforms ---
        prev_bottom = p.y + PENGUIN_H
        p.y += p.vy * dt
        p.on_ground = False
        pr = p.rect

        for sr in self._solid_rects_in_region(pr):
            if pr.colliderect(sr):
                if p.vy >= 0:
                    p.y = float(sr.top - PENGUIN_H)
                    p.vy = 0.0
                    p.on_ground = True
                else:
                    p.y = float(sr.bottom)
                    p.vy = 0.0
                pr = p.rect

        if not p.on_ground and p.vy >= 0:
            foot_probe = pygame.Rect(pr.left + 1, pr.bottom, pr.width - 2, 2)
            for sr in self._solid_rects_in_region(foot_probe):
                if foot_probe.colliderect(sr) and abs((p.y + PENGUIN_H) - sr.top) <= 1.5:
                    p.y = float(sr.top - PENGUIN_H)
                    p.vy = 0.0
                    p.on_ground = True
                    pr = p.rect
                    break

        if p.vy >= 0 and move_y <= 0:
            ty_b = int((p.y + PENGUIN_H) // ts)
            if 0 <= ty_b < self.height:
                for tx in range(max(0, pr.left // ts), min(self.width - 1, (pr.right - 1) // ts) + 1):
                    if self.tiles[ty_b][tx] in ONE_WAY_TILES:
                        plat_top = ty_b * ts
                        if prev_bottom <= plat_top + 6 and p.y + PENGUIN_H >= plat_top:
                            p.y = float(plat_top - PENGUIN_H)
                            p.vy = 0.0
                            p.on_ground = True
                            pr = p.rect
                            break

            for owr in self._one_way_rects(p):
                if pr.right > owr.left + 2 and pr.left < owr.right - 2:
                    if prev_bottom <= owr.top + 8 and p.y + PENGUIN_H >= owr.top:
                        p.y = float(owr.top - PENGUIN_H)
                        p.vy = 0.0
                        p.on_ground = True
                        pr = p.rect
                        break

        # --- Hazards ---
        tx_f, ty_f = int((p.x + PENGUIN_W * 0.5) // ts), int((p.y + PENGUIN_H - 4) // ts)
        if self.tile_at(tx_f, ty_f) == "^":
            self.hurt_penguin(p, 1)

        if p.in_water and p.hid != "villam":
            p.water_hurt_timer += dt
            if p.water_hurt_timer >= 0.75:
                p.water_hurt_timer = 0.0
                self.hurt_penguin(p, 1)
        else:
            p.water_hurt_timer = 0.0

        if p.y > self.height * ts + 80:
            self.hurt_penguin(p, p.hp)

    def _update_enemies(self, dt: float) -> None:
        for e in self.enemies:
            if not e.alive:
                continue
            e.anim += dt * 5.5
            e.hurt_timer = max(0.0, e.hurt_timer - dt)

            if e.kind in ("patrol", "shield_guard", "boss_frost"):
                e.x += e.facing * e.speed * dt
                if e.x <= e.min_x:
                    e.x = e.min_x
                    e.facing = 1
                elif e.x >= e.max_x:
                    e.x = e.max_x
                    e.facing = -1
                if e.kind == "boss_frost":
                    e.shoot_timer -= dt
                    if e.shoot_timer <= 0.0:
                        e.shoot_timer = e.shoot_interval
                        self.projectiles.append(
                            Projectile(
                                x=e.x + (e.w + 4 if e.facing > 0 else -4),
                                y=e.y + e.h * 0.55,
                                vx=e.facing * 270.0,
                                vy=0.0,
                                from_player=False,
                                kind="boulder",
                                life=2.8,
                                radius=8,
                            )
                        )
            elif e.kind in ("flyer", "boss_magma"):
                e.x += e.facing * e.speed * dt
                if e.x <= e.min_x:
                    e.x = e.min_x
                    e.facing = 1
                elif e.x >= e.max_x:
                    e.x = e.max_x
                    e.facing = -1
                amp = 26.0 if e.kind == "boss_magma" else 16.0
                e.y = e.base_y + math.sin(e.anim * 0.7) * amp
                if e.kind == "boss_magma":
                    e.shoot_timer -= dt
                    if e.shoot_timer <= 0.0:
                        e.shoot_timer = e.shoot_interval
                        # Aim roughly toward active penguin horizontally, slight downward arc
                        ax, ay = self.active_penguin.center
                        dx = ax - (e.x + e.w * 0.5)
                        dy = ay - (e.y + e.h * 0.5)
                        dist = max(1.0, math.hypot(dx, dy))
                        spd = 260.0
                        self.projectiles.append(
                            Projectile(
                                x=e.x + e.w * 0.5,
                                y=e.y + e.h * 0.65,
                                vx=(dx / dist) * spd,
                                vy=max(-40.0, min(110.0, (dy / dist) * spd * 0.55)),
                                from_player=False,
                                kind="fireball",
                                life=2.8,
                                radius=8,
                            )
                        )
            elif e.kind == "shooter":
                e.shoot_timer -= dt
                if e.shoot_timer <= 0.0:
                    e.shoot_timer = e.shoot_interval
                    self.projectiles.append(
                        Projectile(
                            x=e.x + (e.w + 4 if e.facing > 0 else -4),
                            y=e.y + e.h * 0.45,
                            vx=e.facing * 285.0,
                            vy=0.0,
                            from_player=False,
                            kind="snowball",
                            life=2.6,
                        )
                    )

            er = e.rect
            for p in self.penguins:
                if not p.alive or not er.colliderect(p.rect):
                    continue
                if p.hid == "villam" and p.dash_timer > 0.0:
                    hit = self._damage_enemy(e, 1, attack_dir=p.facing)
                    if not hit:
                        self.hurt_penguin(p, 1, knock_x=-p.facing * 180.0)
                else:
                    knock = -180.0 if p.x < e.x else 180.0
                    self.hurt_penguin(p, 1, knock_x=knock)

    def _update_projectiles(self, dt: float) -> None:
        ts = self.ts
        alive_projs: list[Projectile] = []
        for pr in self.projectiles:
            pr.life -= dt
            if pr.life <= 0.0:
                continue
            pr.x += pr.vx * dt
            pr.y += pr.vy * dt
            prect = pr.rect

            tx, ty = int(pr.x // ts), int(pr.y // ts)
            hit_wall = self.tile_at(tx, ty) in SOLID_TILES
            if not hit_wall:
                for d in self.doors:
                    if not d.is_open and prect.colliderect(d.rect(ts)):
                        hit_wall = True
                        break
            if hit_wall:
                self._spawn_particles(pr.x, pr.y, (210, 232, 255), 5, 80.0)
                continue

            if pr.from_player:
                hit = False
                adir = 1 if pr.vx >= 0 else -1
                for e in self.enemies:
                    if e.alive and prect.colliderect(e.rect):
                        self._damage_enemy(e, 1, attack_dir=adir)
                        hit = True
                        break
                if not hit:
                    for sw in self.switches:
                        if prect.colliderect(sw.rect(ts)):
                            self._toggle_switch(sw)
                            hit = True
                            break
                if hit:
                    continue
            else:
                hit = False
                for p in self.penguins:
                    if not p.alive or not prect.colliderect(p.rect.inflate(4, 2)):
                        continue
                    # Pajzsi blocks front shots when shield forward, or overhead shots when shield up!
                    blocks_front = p.hid == "pajzsi" and not p.shield_up and (pr.vx * p.facing < 0)
                    blocks_top = p.hid == "pajzsi" and p.shield_up and pr.vy > 15.0
                    if blocks_front or blocks_top:
                        self.sfx("shield_block")
                        self._spawn_particles(pr.x, pr.y, theme.ACCENT_GOLD, 8, 120.0)
                        self.set_toast(self.i18n.t("msg_shield_block"), 1.6)
                        hit = True
                        break
                    self.hurt_penguin(p, 1, knock_x=140.0 if pr.vx > 0 else -140.0)
                    hit = True
                    break
                if hit:
                    continue

            alive_projs.append(pr)
        self.projectiles = alive_projs

    def _check_pickups_checkpoints_and_exit(self) -> None:
        ts = self.ts
        for p in self.penguins:
            if not p.alive:
                continue
            pr = p.rect
            for it in self.items:
                if not it.collected and pr.colliderect(it.rect):
                    it.collected = True
                    if it.kind == "gem":
                        self.gems_collected += 1
                        self.sfx("gem")
                        self._spawn_particles(it.x + 13, it.y + 13, theme.ACCENT_PURPLE, 12, 130.0)
                    else:
                        p.inventory.append(it.kind)
                        self.sfx("pickup")
                    self.set_toast(
                        self.i18n.t(
                            "msg_picked_up",
                            name=self.hero_name(p.hid),
                            item=self.item_name(it.kind),
                        )
                    )
            for cp in self.checkpoints:
                if not cp.reached and pr.colliderect(cp.rect(ts)):
                    cp.reached = True
                    self._save_checkpoint(cp)
                    self.sfx("checkpoint")
                    self._spawn_particles(cp.tx * ts + 20, cp.ty * ts + 10, theme.GOOD, 14, 130.0)
                    self.set_toast(self.i18n.t("msg_checkpoint"), 3.0)

            cx, cy = p.center
            tx, ty = int(cx // ts), int(cy // ts)
            p.at_exit = self.tile_at(tx, ty) == "E"

        if all(p.alive and p.at_exit for p in self.penguins):
            self.status = "won"
            self.sfx("level_win")

    def _update_particles(self, dt: float) -> None:
        kept: list[Particle] = []
        for pt in self.particles:
            pt.life -= dt
            if pt.life > 0.0:
                pt.x += pt.vx * dt
                pt.y += pt.vy * dt
                pt.vy += 260.0 * dt
                kept.append(pt)
        self.particles = kept
