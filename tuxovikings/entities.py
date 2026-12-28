"""Game entities for Tuxo Vikings v0.2.0: Heroes, enemies, bosses, puzzles, checkpoints."""
from __future__ import annotations

from dataclasses import dataclass, field
import pygame

PENGUIN_W = 26
PENGUIN_H = 34


@dataclass
class Penguin:
    hid: str  # "villam", "bardos", "pajzsi"
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    facing: int = 1
    hp: int = 3
    max_hp: int = 3
    alive: bool = True
    on_ground: bool = False
    on_ice: bool = False
    on_ladder: bool = False
    in_water: bool = False
    in_updraft: bool = False
    at_exit: bool = False
    invuln_timer: float = 0.0
    water_hurt_timer: float = 0.0
    walk_anim: float = 0.0

    # Villam dash
    dash_timer: float = 0.0
    dash_cooldown: float = 0.0

    # Bardos combat & grapple
    sword_timer: float = 0.0
    sword_cooldown: float = 0.0
    shoot_cooldown: float = 0.0
    grapple_active: bool = False
    grapple_tx: float = 0.0
    grapple_ty: float = 0.0
    grapple_hanging: bool = False
    grapple_visual_timer: float = 0.0
    grapple_visual_end: tuple[float, float] = (0.0, 0.0)

    # Pajzsi shield
    shield_up: bool = False

    inventory: list[str] = field(default_factory=list)

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), PENGUIN_W, PENGUIN_H)

    @property
    def center(self) -> tuple[float, float]:
        return (self.x + PENGUIN_W * 0.5, self.y + PENGUIN_H * 0.5)

    def shield_platform_rect(self) -> pygame.Rect | None:
        if self.hid != "pajzsi" or not self.alive or not self.shield_up:
            return None
        return pygame.Rect(int(round(self.x)) - 5, int(round(self.y)) - 7, PENGUIN_W + 10, 7)

    @property
    def move_speed(self) -> float:
        return 265.0 if self.hid == "villam" else 185.0

    @property
    def can_jump(self) -> bool:
        return self.hid == "villam"

    @property
    def jump_speed(self) -> float:
        return -545.0 if self.hid == "villam" else 0.0


@dataclass
class Enemy:
    eid: str
    kind: str  # "patrol", "shooter", "shield_guard", "flyer", "boss_frost", "boss_magma"
    x: float
    y: float
    min_x: float
    max_x: float
    facing: int = -1
    hp: int = 1
    max_hp: int = 1
    alive: bool = True
    speed: float = 82.0
    shoot_timer: float = 1.6
    shoot_interval: float = 2.1
    anim: float = 0.0
    base_y: float = 0.0
    hurt_timer: float = 0.0
    w: int = 30
    h: int = 32
    target_ids: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.base_y == 0.0:
            self.base_y = self.y
        if self.max_hp < self.hp:
            self.max_hp = self.hp

    @property
    def is_boss(self) -> bool:
        return self.kind in ("boss_frost", "boss_magma")

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), self.w, self.h)


@dataclass
class Projectile:
    x: float
    y: float
    vx: float
    vy: float
    from_player: bool
    kind: str = "ice_arrow"  # "ice_arrow", "snowball", "boulder", "fireball"
    life: float = 2.2
    radius: int = 6

    @property
    def rect(self) -> pygame.Rect:
        r = self.radius
        return pygame.Rect(int(round(self.x - r)), int(round(self.y - r)), r * 2, r * 2)


@dataclass
class PickupItem:
    iid: str
    kind: str  # "key_gold", "key_blue", "key_red", "key_green", "fish", "gem"
    x: float
    y: float
    collected: bool = False

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), 26, 26)


@dataclass
class Door:
    did: str
    tx: int
    ty: int
    height: int = 2
    color: str = "gold"
    is_open: bool = False
    base_open: bool = False

    def rect(self, ts: int) -> pygame.Rect:
        return pygame.Rect(self.tx * ts + 6, self.ty * ts, ts - 12, self.height * ts)


@dataclass
class Switch:
    sid: str
    tx: int
    ty: int
    target_ids: list[str] = field(default_factory=list)
    toggled: bool = False
    kind: str = "lever"
    duration: float = 0.0  # > 0 means timed switch
    timer: float = 0.0

    def rect(self, ts: int) -> pygame.Rect:
        return pygame.Rect(self.tx * ts + 4, self.ty * ts + 6, ts - 8, ts - 6)


@dataclass
class PressurePlate:
    pid: str
    tx: int
    ty: int
    target_ids: list[str] = field(default_factory=list)
    pressed: bool = False

    def rect(self, ts: int) -> pygame.Rect:
        return pygame.Rect(self.tx * ts + 3, (self.ty + 1) * ts - 10, ts - 6, 10)


@dataclass
class Crate:
    cid: str
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    w: int = 34
    h: int = 40

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), self.w, self.h)


@dataclass
class Crusher:
    cid: str
    tx: int
    ty: int
    height_tiles: int = 2
    cycle: float = 2.6
    phase: float = 0.0
    timer: float = 0.0
    extended: bool = False
    warning: bool = False

    def rect(self, ts: int) -> pygame.Rect:
        h = self.height_tiles * ts if self.extended else 12
        return pygame.Rect(self.tx * ts + 3, self.ty * ts, ts - 6, h)


@dataclass
class Icicle:
    iid: str
    tx: int
    ty: int
    x: float = 0.0
    y: float = 0.0
    vy: float = 0.0
    state: str = "hanging"  # "hanging", "shaking", "falling", "broken"
    timer: float = 0.0
    w: int = 18
    h: int = 28

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), self.w, self.h)


@dataclass
class Checkpoint:
    cpid: str
    tx: int
    ty: int
    reached: bool = False

    def rect(self, ts: int) -> pygame.Rect:
        return pygame.Rect(self.tx * ts + 6, self.ty * ts + 4, ts - 12, ts - 4)


@dataclass
class Elevator:
    eid: str
    start_x: float
    start_y: float
    end_x: float
    end_y: float
    width_px: int
    height_px: int = 14
    speed: float = 95.0
    active: bool = True
    base_active: bool = True
    progress: float = 0.0
    direction: int = 1
    x: float = 0.0
    y: float = 0.0
    dx: float = 0.0
    dy: float = 0.0

    def __post_init__(self) -> None:
        self.x = self.start_x
        self.y = self.start_y
        self.base_active = self.active

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(round(self.x)), int(round(self.y)), self.width_px, self.height_px)


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    color: tuple[int, int, int]
    life: float
    max_life: float
    size: int = 4
