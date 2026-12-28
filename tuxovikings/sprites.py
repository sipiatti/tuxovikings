"""Procedural pastel cartoon sprites and episode-themed tilesets for Tuxo Vikings v0.2.0."""
from __future__ import annotations

import math
import pygame
from . import theme


class SpriteBank:
    def __init__(self, ts: int = theme.TILE_SIZE) -> None:
        self.ts = ts
        self.theme_tiles: dict[str, dict[str, pygame.Surface]] = {}
        for ep in ("ep1", "ep2", "ep3"):
            self.theme_tiles[ep] = self._build_tiles(ep)
        self.tiles = self.theme_tiles["ep1"]

    def get_tiles(self, ep: str) -> dict[str, pygame.Surface]:
        return self.theme_tiles.get(ep, self.theme_tiles["ep1"])

    def _build_tiles(self, ep: str) -> dict[str, pygame.Surface]:
        ts = self.ts
        pal = theme.EPISODE_THEMES.get(ep, theme.EPISODE_THEMES["ep1"])
        tiles: dict[str, pygame.Surface] = {}

        # Solid stone '#' (themed per episode)
        s = pygame.Surface((ts, ts), pygame.SRCALPHA)
        pygame.draw.rect(s, pal["stone_top"], (0, 0, ts, ts))
        pygame.draw.rect(s, pal["stone_bot"], (0, ts // 2, ts, ts // 2))
        pygame.draw.line(s, pal["stone_line"], (0, ts // 2), (ts, ts // 2), 2)
        pygame.draw.line(s, pal["stone_dark"], (ts // 2, 6), (ts // 2, ts // 2), 2)
        pygame.draw.line(s, pal["stone_dark"], (ts // 4, ts // 2), (ts // 4, ts), 2)
        pygame.draw.rect(s, pal["cap"], (0, 0, ts, 7))
        if ep == "ep2":
            # Crystal glint
            pygame.draw.polygon(s, (164, 238, 255), [(8, 16), (13, 10), (18, 16), (13, 22)])
        elif ep == "ep3":
            # Ember crack
            pygame.draw.line(s, (255, 160, 74), (10, 26), (22, 30), 2)
        else:
            pygame.draw.circle(s, pal["cap"], (8, 7), 4)
            pygame.draw.circle(s, pal["cap"], (20, 8), 4)
            pygame.draw.circle(s, pal["cap"], (32, 7), 4)
        pygame.draw.rect(s, pal["stone_dark"], (0, 0, ts, ts), 1)
        tiles["#"] = s

        # Slippery Ice 'I'
        ice = pygame.Surface((ts, ts), pygame.SRCALPHA)
        pygame.draw.rect(ice, (148, 218, 250), (0, 0, ts, ts), border_radius=3)
        pygame.draw.rect(ice, (216, 246, 255), (0, 0, ts, 10), border_radius=3)
        pygame.draw.line(ice, (245, 253, 255), (6, 14), (18, 26), 3)
        pygame.draw.line(ice, (245, 253, 255), (22, 12), (34, 24), 2)
        pygame.draw.rect(ice, (82, 152, 206), (0, 0, ts, ts), 2, border_radius=3)
        tiles["I"] = ice

        # Conveyor Left '<' and Right '>'
        for code, d in (("<", -1), (">", 1)):
            cv = pygame.Surface((ts, ts), pygame.SRCALPHA)
            pygame.draw.rect(cv, (76, 86, 108), (0, 0, ts, ts), border_radius=3)
            pygame.draw.rect(cv, (242, 182, 68), (0, 0, ts, 9))
            pygame.draw.rect(cv, (48, 56, 74), (0, 0, ts, ts), 2, border_radius=3)
            cx, cy = ts // 2, ts // 2 + 4
            for ox in (-10, 4):
                pts = [(cx + ox, cy - 6), (cx + ox + d * 8, cy), (cx + ox, cy + 6)]
                pygame.draw.polygon(cv, (255, 224, 118), pts)
            tiles[code] = cv

        # Updraft / Wind vent 'U'
        ud = pygame.Surface((ts, ts), pygame.SRCALPHA)
        ud.fill((174, 236, 255, 58))
        for wx in (10, 20, 30):
            pygame.draw.line(ud, (224, 248, 255, 190), (wx, ts - 4), (wx, 6), 2)
            pygame.draw.polygon(ud, (240, 252, 255, 210), [(wx, 4), (wx - 4, 11), (wx + 4, 11)])
        tiles["U"] = ud

        # One-way platform '='
        p = pygame.Surface((ts, ts), pygame.SRCALPHA)
        pcol = (186, 134, 86) if ep != "ep3" else (148, 92, 78)
        pbdr = (140, 94, 54) if ep != "ep3" else (96, 54, 46)
        pygame.draw.rect(p, pcol, (0, 0, ts, 12), border_radius=4)
        pygame.draw.rect(p, pbdr, (0, 0, ts, 12), 2, border_radius=4)
        pygame.draw.circle(p, (236, 216, 174), (7, 6), 2)
        pygame.draw.circle(p, (236, 216, 174), (ts - 7, 6), 2)
        tiles["="] = p

        # Ladder 'L'
        lad = pygame.Surface((ts, ts), pygame.SRCALPHA)
        rcol = (176, 122, 72) if ep != "ep3" else (160, 108, 92)
        pygame.draw.rect(lad, rcol, (6, 0, 5, ts))
        pygame.draw.rect(lad, rcol, (ts - 11, 0, 5, ts))
        for ry in (6, 16, 26, 36):
            pygame.draw.rect(lad, (218, 166, 110), (8, ry, ts - 16, 4), border_radius=2)
        tiles["L"] = lad

        # Water '~' (icy water in ep1/ep2, steaming pool in ep3 — still swim-safe for Villam!)
        w = pygame.Surface((ts, ts), pygame.SRCALPHA)
        w.fill((72, 174, 232, 178) if ep != "ep3" else (62, 168, 206, 185))
        pygame.draw.arc(w, (206, 242, 255, 220), (0, 2, ts // 2, 10), 0, math.pi, 2)
        pygame.draw.arc(w, (206, 242, 255, 220), (ts // 2, 2, ts // 2, 10), 0, math.pi, 2)
        tiles["~"] = w

        # Spikes '^'
        sp = pygame.Surface((ts, ts), pygame.SRCALPHA)
        scol = (242, 124, 72) if ep == "ep3" else (182, 206, 232)
        sbdr = (146, 56, 38) if ep == "ep3" else (96, 120, 152)
        for sx in (2, 14, 26):
            pts = [(sx, ts), (sx + 6, 14), (sx + 12, ts)]
            pygame.draw.polygon(sp, scol, pts)
            pygame.draw.polygon(sp, sbdr, pts, 2)
        tiles["^"] = sp

        # Breakable cracked wall 'B'
        bw = pygame.Surface((ts, ts), pygame.SRCALPHA)
        bcol = (158, 198, 232) if ep != "ep3" else (168, 112, 98)
        pygame.draw.rect(bw, bcol, (0, 0, ts, ts), border_radius=3)
        pygame.draw.rect(bw, (82, 108, 146), (0, 0, ts, ts), 2, border_radius=3)
        pygame.draw.lines(bw, (48, 66, 98), False, [(6, 4), (16, 14), (12, 24), (24, 34)], 3)
        pygame.draw.lines(bw, (48, 66, 98), False, [(32, 6), (22, 18), (34, 28)], 2)
        tiles["B"] = bw

        # Hook point 'H'
        hk = pygame.Surface((ts, ts), pygame.SRCALPHA)
        cx, cy = ts // 2, ts // 2
        pygame.draw.rect(hk, (92, 108, 138), (cx - 10, cy - 12, 20, 14), border_radius=4)
        pygame.draw.rect(hk, (58, 72, 98), (cx - 10, cy - 12, 20, 14), 2, border_radius=4)
        pygame.draw.circle(hk, theme.ACCENT_GOLD, (cx, cy + 4), 9, 4)
        pygame.draw.circle(hk, (255, 244, 190), (cx - 3, cy + 1), 2)
        tiles["H"] = hk

        # Exit Viking Arch tile 'E'
        ex = pygame.Surface((ts, ts), pygame.SRCALPHA)
        pygame.draw.rect(ex, (92, 214, 166, 105), (2, 2, ts - 4, ts - 4), border_radius=8)
        pygame.draw.rect(ex, (48, 162, 118), (2, 2, ts - 4, ts - 4), 2, border_radius=8)
        pygame.draw.circle(ex, (240, 255, 248, 190), (ts // 2, ts // 2), 6)
        tiles["E"] = ex

        return tiles


def draw_penguin(
    surface: pygame.Surface,
    hid: str,
    x: int,
    y: int,
    facing: int = 1,
    *,
    w: int = 26,
    h: int = 34,
    walk_phase: float = 0.0,
    shield_up: bool = False,
    dashing: bool = False,
    sword_swing: bool = False,
    invuln: bool = False,
    is_active: bool = False,
) -> None:
    if invuln and int(walk_phase * 8 + pygame.time.get_ticks() // 70) % 2 == 0:
        return

    cx = x + w // 2
    bob = int(math.sin(walk_phase) * 1.8) if walk_phase > 0 else 0
    by = y + bob

    if is_active:
        pygame.draw.ellipse(surface, (255, 232, 120), (x - 3, y + h - 5, w + 6, 8), 2)
    if dashing:
        trail_x = x - facing * 14
        pygame.draw.ellipse(surface, (130, 232, 218), (trail_x, by + 6, w, h - 12), 2)

    foot_off = int(math.sin(walk_phase) * 2)
    pygame.draw.ellipse(surface, (246, 160, 62), (x + 3 + foot_off, y + h - 6, 9, 6))
    pygame.draw.ellipse(surface, (246, 160, 62), (x + w - 12 - foot_off, y + h - 6, 9, 6))

    body_rect = pygame.Rect(x + 2, by + 8, w - 4, h - 12)
    pygame.draw.ellipse(surface, (46, 58, 92), body_rect)
    pygame.draw.ellipse(surface, (30, 38, 66), body_rect, 2)

    belly_rect = pygame.Rect(x + 6 + facing * 1, by + 13, w - 12, h - 18)
    pygame.draw.ellipse(surface, (248, 252, 255), belly_rect)

    hx, hy = cx, by + 10
    pygame.draw.circle(surface, (46, 58, 92), (hx, hy), 10)
    pygame.draw.circle(surface, (30, 38, 66), (hx, hy), 10, 2)

    ex = hx + facing * 4
    pygame.draw.circle(surface, theme.WHITE, (ex, hy - 1), 3)
    pygame.draw.circle(surface, (24, 30, 52), (ex + facing, hy - 1), 1)
    pygame.draw.polygon(surface, (250, 168, 58), [(hx + facing * 8, hy + 1), (hx + facing * 15, hy + 3), (hx + facing * 8, hy + 5)])

    hcol = theme.HERO_COLORS.get(hid, theme.ACCENT_BLUE)
    if hid == "villam":
        pygame.draw.arc(surface, hcol, (hx - 11, hy - 12, 22, 16), 0, math.pi, 6)
        pygame.draw.line(surface, (255, 220, 86), (hx - 8, hy + 7), (hx + 8, hy + 7), 4)
        wing_x = hx - facing * 8
        pygame.draw.polygon(surface, (246, 252, 255), [(wing_x, hy - 7), (wing_x - facing * 8, hy - 13), (wing_x - facing * 3, hy - 3)])
    elif hid == "bardos":
        pygame.draw.arc(surface, hcol, (hx - 11, hy - 12, 22, 16), 0, math.pi, 6)
        pygame.draw.polygon(surface, (248, 240, 214), [(hx - 8, hy - 7), (hx - 14, hy - 15), (hx - 5, hy - 11)])
        pygame.draw.polygon(surface, (248, 240, 214), [(hx + 8, hy - 7), (hx + 14, hy - 15), (hx + 5, hy - 11)])
        if sword_swing:
            sx0, sy0 = cx + facing * 10, by + 16
            sx1 = cx + facing * 42
            pygame.draw.line(surface, (236, 246, 255), (sx0, sy0 - 8), (sx1, sy0 + 6), 5)
            pygame.draw.arc(surface, (255, 236, 150), (min(sx0, sx1) - 6, sy0 - 16, 40, 32), -0.9, 0.9, 3)
        else:
            sx = cx + facing * 11
            pygame.draw.line(surface, (216, 228, 242), (sx, by + 22), (sx + facing * 6, by + 9), 3)
            pygame.draw.line(surface, theme.ACCENT_GOLD, (sx - 3, by + 20), (sx + 4, by + 20), 3)
    elif hid == "pajzsi":
        pygame.draw.arc(surface, hcol, (hx - 11, hy - 12, 22, 16), 0, math.pi, 6)
        if shield_up:
            sr = pygame.Rect(x - 5, by - 7, w + 10, 8)
            pygame.draw.rect(surface, (196, 146, 86), sr, border_radius=4)
            pygame.draw.rect(surface, theme.ACCENT_GOLD, sr, 2, border_radius=4)
            pygame.draw.line(surface, (255, 248, 212), (sr.left + 4, sr.top + 2), (sr.right - 4, sr.top + 2), 2)
        else:
            sh_x = x + w - 2 if facing > 0 else x - 6
            sr = pygame.Rect(sh_x, by + 9, 8, 20)
            pygame.draw.rect(surface, (196, 146, 86), sr, border_radius=4)
            pygame.draw.rect(surface, theme.ACCENT_GOLD, sr, 2, border_radius=4)


def draw_enemy(surface: pygame.Surface, kind: str, rect: pygame.Rect, facing: int, anim: float, hurt: bool = False) -> None:
    bob = int(math.sin(anim) * 2)
    r = rect.move(0, bob)
    flash = hurt and (int(pygame.time.get_ticks() // 60) % 2 == 0)

    if kind == "patrol":
        col = (255, 200, 200) if flash else (196, 98, 128)
        pygame.draw.ellipse(surface, col, r)
        pygame.draw.ellipse(surface, (124, 48, 76), r, 2)
        pygame.draw.polygon(surface, (232, 244, 255), [(r.left + 4, r.top + 4), (r.centerx, r.top - 5), (r.right - 4, r.top + 4)])
        ex = r.centerx + facing * 6
        pygame.draw.circle(surface, theme.WHITE, (ex, r.top + 12), 4)
        pygame.draw.circle(surface, (42, 20, 34), (ex + facing, r.top + 12), 2)
    elif kind == "shield_guard":
        col = (255, 220, 200) if flash else (112, 134, 178)
        pygame.draw.rect(surface, col, r, border_radius=8)
        pygame.draw.rect(surface, (52, 68, 102), r, 2, border_radius=8)
        ex = r.centerx + facing * 5
        pygame.draw.circle(surface, (255, 236, 140), (ex, r.top + 11), 4)
        # Heavy iron front shield
        sh_x = r.right - 2 if facing > 0 else r.left - 8
        srect = pygame.Rect(sh_x, r.top + 2, 10, r.height - 4)
        pygame.draw.rect(surface, (216, 226, 242), srect, border_radius=4)
        pygame.draw.rect(surface, theme.ACCENT_GOLD, srect, 2, border_radius=4)
    elif kind == "flyer":
        col = (255, 220, 220) if flash else (156, 104, 212)
        wing_y = int(math.sin(anim * 2.2) * 8)
        pygame.draw.polygon(surface, (186, 136, 242), [(r.centerx, r.centery), (r.left - 10, r.top + wing_y), (r.left + 4, r.bottom - 6)])
        pygame.draw.polygon(surface, (186, 136, 242), [(r.centerx, r.centery), (r.right + 10, r.top + wing_y), (r.right - 4, r.bottom - 6)])
        pygame.draw.ellipse(surface, col, r)
        pygame.draw.ellipse(surface, (82, 46, 128), r, 2)
        pygame.draw.circle(surface, (255, 238, 120), (r.centerx + facing * 6, r.top + 12), 4)
    elif kind == "boss_frost":
        # Episode 2 Boss: Frost Golem
        col = (255, 240, 240) if flash else (122, 198, 242)
        pygame.draw.rect(surface, col, r, border_radius=12)
        pygame.draw.rect(surface, (52, 108, 158), r, 3, border_radius=12)
        # Ice crown spikes
        for ox in (6, 20, 34):
            pygame.draw.polygon(surface, (216, 246, 255), [(r.left + ox, r.top + 2), (r.left + ox + 5, r.top - 10), (r.left + ox + 10, r.top + 2)])
        # Glowing eyes
        ex = r.centerx + facing * 10
        pygame.draw.circle(surface, (255, 240, 120), (ex, r.top + 18), 5)
        pygame.draw.circle(surface, (255, 240, 120), (ex - facing * 10, r.top + 18), 5)
    elif kind == "boss_magma":
        # Episode 3 Boss: Magma Drake
        col = (255, 240, 210) if flash else (228, 92, 68)
        wing_y = int(math.sin(anim * 2.0) * 12)
        pygame.draw.polygon(surface, (248, 148, 72), [(r.centerx, r.centery), (r.left - 18, r.top + wing_y), (r.left + 4, r.bottom - 6)])
        pygame.draw.polygon(surface, (248, 148, 72), [(r.centerx, r.centery), (r.right + 18, r.top + wing_y), (r.right - 4, r.bottom - 6)])
        pygame.draw.ellipse(surface, col, r)
        pygame.draw.ellipse(surface, (124, 34, 28), r, 3)
        ex = r.centerx + facing * 12
        pygame.draw.circle(surface, (255, 242, 124), (ex, r.top + 14), 5)
        pygame.draw.circle(surface, (112, 24, 18), (ex + facing * 2, r.top + 14), 2)
    else:
        # Shooter turret-troll
        pygame.draw.rect(surface, (132, 108, 188), r, border_radius=8)
        pygame.draw.rect(surface, (76, 56, 128), r, 2, border_radius=8)
        snout_x = r.right - 2 if facing > 0 else r.left - 10
        pygame.draw.rect(surface, (82, 92, 124), (snout_x, r.centery - 5, 12, 10), border_radius=3)
        pygame.draw.circle(surface, (255, 224, 102), (r.centerx + facing * 4, r.top + 10), 4)


def draw_item_icon(surface: pygame.Surface, kind: str, cx: int, cy: int, scale: float = 1.0) -> None:
    r = max(5, int(8 * scale))
    if kind.startswith("key_"):
        color_name = kind.split("_", 1)[1]
        col = theme.DOOR_COLORS.get(color_name, theme.ACCENT_GOLD)
        pygame.draw.circle(surface, col, (cx - int(4 * scale), cy), int(5 * scale), 3)
        pygame.draw.line(surface, col, (cx + int(1 * scale), cy), (cx + int(9 * scale), cy), 3)
        pygame.draw.line(surface, col, (cx + int(6 * scale), cy), (cx + int(6 * scale), cy + int(4 * scale)), 2)
        pygame.draw.line(surface, col, (cx + int(9 * scale), cy), (cx + int(9 * scale), cy + int(4 * scale)), 2)
    elif kind == "fish":
        pygame.draw.ellipse(surface, (92, 184, 242), (cx - r, cy - r // 2, r * 2 - 2, r))
        pygame.draw.polygon(surface, (62, 148, 212), [(cx - r, cy), (cx - r - 5, cy - 5), (cx - r - 5, cy + 5)])
        pygame.draw.circle(surface, theme.WHITE, (cx + r // 2, cy - 1), 2)
    elif kind == "gem":
        pts = [(cx, cy - r - 1), (cx + r, cy), (cx, cy + r + 1), (cx - r, cy)]
        pygame.draw.polygon(surface, (186, 128, 255), pts)
        pygame.draw.polygon(surface, (242, 224, 255), pts, 2)
