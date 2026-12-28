"""Renderer for Tuxo Vikings v0.2.0: themed episodes, new mechanics, bosses, menus & Esc dialogs."""
from __future__ import annotations

import math
import pygame

from .engine import GameEngine
from .i18n import I18n
from .level_data import LevelSpec
from .progress import EPISODE_RANGES, ProgressData
from .sprites import SpriteBank, draw_enemy, draw_item_icon, draw_penguin
from . import theme


def draw_button(
    surface: pygame.Surface,
    rect: pygame.Rect,
    label: str,
    palette: tuple[tuple[int, int, int], tuple[int, int, int]],
    hovered: bool = False,
    disabled: bool = False,
    font_size: int = 22,
) -> None:
    face, border = palette if not disabled else theme.BTN_GREY
    if hovered and not disabled:
        face = tuple(min(255, c + 16) for c in face)
    pygame.draw.rect(surface, border, rect.move(0, 3), border_radius=12)
    pygame.draw.rect(surface, face, rect, border_radius=12)
    pygame.draw.rect(surface, border, rect, 2, border_radius=12)
    font = theme.get_font(font_size, "bold")
    txt_col = theme.TEXT_SOFT if disabled else (theme.TEXT if palette in (theme.BTN_GREY, theme.BTN_YELLOW) else theme.WHITE)
    surf = font.render(label, True, txt_col)
    surface.blit(surf, surf.get_rect(center=rect.center))


def draw_audio_pill(
    surface: pygame.Surface,
    rect: pygame.Rect,
    kind: str,
    enabled: bool,
    label: str,
    hovered: bool = False,
) -> None:
    if enabled:
        bg = (74, 198, 152) if kind == "music" else (84, 168, 242)
        border = (42, 138, 102) if kind == "music" else (48, 118, 196)
        fg = theme.WHITE
    else:
        bg = (224, 230, 240)
        border = (168, 178, 198)
        fg = theme.TEXT_SOFT
    if hovered:
        bg = tuple(min(255, c + 14) for c in bg)
    pygame.draw.rect(surface, bg, rect, border_radius=14)
    pygame.draw.rect(surface, border, rect, 2, border_radius=14)

    ix, iy = rect.left + 16, rect.centery
    if kind == "music":
        pygame.draw.circle(surface, fg, (ix - 2, iy + 4), 4)
        pygame.draw.line(surface, fg, (ix + 1, iy + 4), (ix + 1, iy - 7), 2)
        pygame.draw.line(surface, fg, (ix + 1, iy - 7), (ix + 8, iy - 5), 3)
    else:
        pygame.draw.polygon(surface, fg, [(ix - 6, iy - 3), (ix - 2, iy - 3), (ix + 3, iy - 7), (ix + 3, iy + 7), (ix - 2, iy + 3), (ix - 6, iy + 3)])
        if enabled:
            pygame.draw.arc(surface, fg, (ix + 2, iy - 6, 8, 12), -0.9, 0.9, 2)
    if not enabled:
        pygame.draw.line(surface, theme.BAD, (ix - 7, iy - 7), (ix + 8, iy + 7), 2)

    font = theme.get_font(15, "bold")
    txt = font.render(label, True, fg)
    surface.blit(txt, (rect.left + 30, rect.centery - txt.get_height() // 2))


def draw_episode_backdrop(surface: pygame.Surface, ep: str = "ep1", cam_x: float = 0.0) -> None:
    w, h = surface.get_size()
    pal = theme.EPISODE_THEMES.get(ep, theme.EPISODE_THEMES["ep1"])
    bands = 16
    for i in range(bands):
        t = i / max(1, bands - 1)
        col = tuple(int(pal["sky_top"][c] * (1 - t) + pal["sky_bottom"][c] * t) for c in range(3))
        y0 = int(i * h / bands)
        y1 = int((i + 1) * h / bands) + 1
        pygame.draw.rect(surface, col, (0, y0, w, y1 - y0))

    off_far = -int(cam_x * 0.14) % 420
    for bx in range(-420, w + 420, 420):
        px = bx + off_far
        pts = [(px, h), (px + 140, h - 290), (px + 290, h - 160), (px + 420, h)]
        pygame.draw.polygon(surface, pal["bg_far"], pts)
        if ep == "ep1":
            cap = [(px + 140, h - 290), (px + 106, h - 220), (px + 174, h - 220)]
            pygame.draw.polygon(surface, (238, 248, 255), cap)
        elif ep == "ep2":
            # Glowing crystal spires
            spire = [(px + 140, h - 290), (px + 124, h - 230), (px + 156, h - 230)]
            pygame.draw.polygon(surface, (142, 224, 248), spire)
        elif ep == "ep3":
            # Volcanic glow rim
            rim = [(px + 124, h - 268), (px + 140, h - 290), (px + 156, h - 268)]
            pygame.draw.polygon(surface, (255, 160, 74), rim)

    off_near = -int(cam_x * 0.28) % 360
    for bx in range(-360, w + 360, 360):
        px = bx + off_near
        pts = [(px, h), (px + 170, h - 195), (px + 360, h)]
        pygame.draw.polygon(surface, pal["bg_near"], pts)


def draw_heart(surface: pygame.Surface, cx: int, cy: int, filled: bool) -> None:
    col = theme.ACCENT_CORAL if filled else (210, 218, 232)
    pygame.draw.circle(surface, col, (cx - 4, cy - 2), 4)
    pygame.draw.circle(surface, col, (cx + 4, cy - 2), 4)
    pygame.draw.polygon(surface, col, [(cx - 8, cy - 1), (cx + 8, cy - 1), (cx, cy + 7)])


def draw_game_screen(
    surface: pygame.Surface,
    engine: GameEngine,
    sprites: SpriteBank,
    i18n: I18n,
    *,
    music_on: bool,
    sfx_on: bool,
    mouse_pos: tuple[int, int],
) -> dict[str, pygame.Rect]:
    w, h = surface.get_size()
    ts = engine.ts
    hud_h = theme.HUD_HEIGHT
    viewport = pygame.Rect(0, hud_h, w, h - hud_h)
    ep = engine.spec.theme_id
    tileset = sprites.get_tiles(ep)

    world_w = engine.width * ts
    world_h = engine.height * ts
    cam_left = max(0.0, min(max(0.0, world_w - viewport.width), engine.cam_x - viewport.width * 0.5))
    cam_top = max(0.0, min(max(0.0, world_h - viewport.height), engine.cam_y - viewport.height * 0.5))
    if world_w < viewport.width:
        cam_left = -(viewport.width - world_w) * 0.5
    if world_h < viewport.height:
        cam_top = -(viewport.height - world_h) * 0.5

    clip_prev = surface.get_clip()
    surface.set_clip(viewport)
    draw_episode_backdrop(surface, ep, cam_left)

    def to_screen(wx: float, wy: float) -> tuple[int, int]:
        return (int(round(wx - cam_left)), int(round(wy - cam_top + viewport.top)))

    tx0 = max(0, int(cam_left // ts) - 1)
    tx1 = min(engine.width - 1, int((cam_left + viewport.width) // ts) + 1)
    ty0 = max(0, int(cam_top // ts) - 1)
    ty1 = min(engine.height - 1, int((cam_top + viewport.height) // ts) + 1)

    for ty in range(ty0, ty1 + 1):
        row = engine.tiles[ty]
        for tx in range(tx0, tx1 + 1):
            code = row[tx]
            if code == ".":
                continue
            spr = tileset.get(code)
            if spr is not None:
                sx, sy = to_screen(tx * ts, ty * ts)
                surface.blit(spr, (sx, sy))

    # Exit zone sign
    exit_xs = [tx for ty in range(engine.height) for tx in range(engine.width) if engine.tiles[ty][tx] == "E"]
    exit_ys = [ty for ty in range(engine.height) for tx in range(engine.width) if engine.tiles[ty][tx] == "E"]
    if exit_xs and exit_ys:
        ex_cx = ((min(exit_xs) + max(exit_xs) + 1) * 0.5) * ts
        ex_top = min(exit_ys) * ts
        esx, esy = to_screen(ex_cx, ex_top - 16)
        ef = theme.get_font(14, "extrabold")
        lbl = ef.render("KIJÁRAT" if i18n.lang == "hu" else "EXIT", True, theme.WHITE)
        br = lbl.get_rect(center=(esx, esy)).inflate(14, 6)
        pygame.draw.rect(surface, theme.GOOD, br, border_radius=8)
        pygame.draw.rect(surface, (32, 128, 86), br, 2, border_radius=8)
        surface.blit(lbl, lbl.get_rect(center=br.center))

    # Checkpoints
    for cp in engine.checkpoints:
        sx, sy = to_screen(cp.tx * ts + ts * 0.5, (cp.ty + 1) * ts)
        pygame.draw.line(surface, (116, 86, 58), (sx, sy), (sx, sy - 34), 4)
        fcol = theme.GOOD if cp.reached else theme.ACCENT_GOLD
        pygame.draw.polygon(surface, fcol, [(sx + 2, sy - 34), (sx + 22, sy - 27), (sx + 2, sy - 20)])
        pygame.draw.circle(surface, theme.WHITE, (sx, sy - 35), 3)

    # Pressure plates
    for pl in engine.plates:
        pr = pl.rect(ts)
        sx, sy = to_screen(pr.x, pr.y)
        h_off = 5 if pl.pressed else 0
        col = theme.GOOD if pl.pressed else theme.ACCENT_ORANGE
        pygame.draw.rect(surface, col, (sx, sy + h_off, pr.w, pr.h - h_off), border_radius=3)
        pygame.draw.rect(surface, theme.TEXT, (sx, sy + h_off, pr.w, pr.h - h_off), 2, border_radius=3)

    # Doors
    for d in engine.doors:
        dr = d.rect(ts)
        sx, sy = to_screen(dr.x, dr.y)
        col = theme.DOOR_COLORS.get(d.color, theme.ACCENT_GOLD)
        if d.is_open:
            pygame.draw.rect(surface, col, (sx, sy, dr.w, 8), border_radius=3)
        else:
            pygame.draw.rect(surface, col, (sx, sy, dr.w, dr.h), border_radius=5)
            pygame.draw.rect(surface, theme.TEXT, (sx, sy, dr.w, dr.h), 2, border_radius=5)
            pygame.draw.circle(surface, theme.WHITE, (sx + dr.w // 2, sy + dr.h // 2), 5)

    # Switches / timed levers
    for sw in engine.switches:
        sx, sy = to_screen(sw.tx * ts + ts * 0.5, sw.ty * ts + ts)
        pygame.draw.rect(surface, (110, 126, 154), (sx - 12, sy - 8, 24, 8), border_radius=3)
        angle = 0.55 if sw.toggled else -0.55
        hx = sx + int(math.sin(angle) * 20)
        hy = sy - 8 - int(math.cos(angle) * 20)
        pygame.draw.line(surface, (70, 82, 108), (sx, sy - 8), (hx, hy), 4)
        knob_col = theme.GOOD if sw.toggled else (theme.ACCENT_GOLD if sw.duration > 0 else theme.ACCENT_CORAL)
        pygame.draw.circle(surface, knob_col, (hx, hy), 6)
        if sw.duration > 0 and sw.toggled and sw.timer > 0:
            frac = max(0.0, min(1.0, sw.timer / sw.duration))
            pygame.draw.rect(surface, (40, 48, 72), (sx - 16, sy - 38, 32, 6), border_radius=3)
            pygame.draw.rect(surface, theme.ACCENT_GOLD, (sx - 16, sy - 38, int(32 * frac), 6), border_radius=3)

    # Crushers
    for cr in engine.crushers:
        crect = cr.rect(ts)
        sx, sy = to_screen(crect.x, crect.y)
        col = theme.BAD if cr.extended else (theme.WARN if cr.warning else (120, 134, 162))
        pygame.draw.rect(surface, col, (sx, sy, crect.w, crect.h), border_radius=4)
        pygame.draw.rect(surface, theme.TEXT, (sx, sy, crect.w, crect.h), 2, border_radius=4)
        if cr.extended:
            for ox in (4, 14, 24):
                pygame.draw.polygon(surface, theme.WHITE, [(sx + ox, sy + crect.h - 2), (sx + ox + 4, sy + crect.h + 6), (sx + ox + 8, sy + crect.h - 2)])

    # Icicles
    for ic in engine.icicles:
        if ic.state == "broken":
            continue
        shake = int(math.sin(engine.time_elapsed * 45) * 2) if ic.state == "shaking" else 0
        sx, sy = to_screen(ic.x + shake, ic.y)
        pts = [(sx, sy), (sx + ic.w, sy), (sx + ic.w // 2, sy + ic.h)]
        pygame.draw.polygon(surface, (194, 238, 255), pts)
        pygame.draw.polygon(surface, (92, 152, 206), pts, 2)

    # Elevators
    for el in engine.elevators:
        sx, sy = to_screen(el.x, el.y)
        col = (94, 198, 168) if el.active else (170, 182, 204)
        pygame.draw.rect(surface, col, (sx, sy, el.width_px, el.height_px), border_radius=5)
        pygame.draw.rect(surface, theme.TEXT, (sx, sy, el.width_px, el.height_px), 2, border_radius=5)

    # Crates
    for c in engine.crates:
        sx, sy = to_screen(c.x, c.y)
        pygame.draw.rect(surface, (198, 146, 92), (sx, sy, c.w, c.h), border_radius=5)
        pygame.draw.rect(surface, (124, 82, 46), (sx, sy, c.w, c.h), 2, border_radius=5)
        pygame.draw.line(surface, (148, 102, 58), (sx + 4, sy + 4), (sx + c.w - 4, sy + c.h - 4), 2)
        pygame.draw.line(surface, (148, 102, 58), (sx + c.w - 4, sy + 4), (sx + 4, sy + c.h - 4), 2)

    # Items
    for it in engine.items:
        if it.collected:
            continue
        bob = int(math.sin(engine.time_elapsed * 4.5 + it.x) * 3)
        sx, sy = to_screen(it.x + 13, it.y + 13 + bob)
        pygame.draw.circle(surface, (255, 255, 255, 190), (sx, sy), 13)
        draw_item_icon(surface, it.kind, sx, sy, 1.05)

    # Enemies & Bosses
    for e in engine.enemies:
        if not e.alive:
            continue
        sx, sy = to_screen(e.x, e.y)
        draw_enemy(surface, e.kind, pygame.Rect(sx, sy, e.w, e.h), e.facing, e.anim, hurt=(e.hurt_timer > 0.0))

    # Grapple ropes
    for p in engine.penguins:
        if p.grapple_active:
            p0 = to_screen(*p.center)
            p1 = to_screen(p.grapple_tx, p.grapple_ty)
            pygame.draw.line(surface, (112, 86, 62), p0, p1, 3)
            pygame.draw.circle(surface, theme.ACCENT_GOLD, p1, 5)
        elif p.grapple_visual_timer > 0.0:
            p0 = to_screen(*p.center)
            p1 = to_screen(*p.grapple_visual_end)
            pygame.draw.line(surface, theme.ACCENT_GOLD, p0, p1, 3)

    # Penguins
    for idx, p in enumerate(engine.penguins):
        if not p.alive:
            continue
        sx, sy = to_screen(p.x, p.y)
        draw_penguin(
            surface,
            p.hid,
            sx,
            sy,
            p.facing,
            walk_phase=p.walk_anim,
            shield_up=p.shield_up,
            dashing=p.dash_timer > 0.0,
            sword_swing=p.sword_timer > 0.0,
            invuln=p.invuln_timer > 0.0,
            is_active=(idx == engine.active_idx),
        )
        if idx == engine.active_idx:
            ay = sy - (16 if p.shield_up else 10)
            pts = [(sx + 13, ay + 6), (sx + 7, ay - 2), (sx + 19, ay - 2)]
            pygame.draw.polygon(surface, theme.HERO_COLORS[p.hid], pts)
            pygame.draw.polygon(surface, theme.WHITE, pts, 1)

    # Projectiles
    for pr in engine.projectiles:
        sx, sy = to_screen(pr.x, pr.y)
        if pr.from_player:
            pygame.draw.ellipse(surface, (112, 214, 255), (sx - 9, sy - 4, 18, 8))
            pygame.draw.ellipse(surface, theme.WHITE, (sx - 6, sy - 2, 12, 4))
        elif pr.kind == "fireball":
            pygame.draw.circle(surface, (255, 134, 52), (sx, sy), pr.radius)
            pygame.draw.circle(surface, (255, 232, 112), (sx, sy), max(3, pr.radius - 3))
        elif pr.kind == "boulder":
            pygame.draw.circle(surface, (148, 214, 250), (sx, sy), pr.radius)
            pygame.draw.circle(surface, (62, 118, 172), (sx, sy), pr.radius, 2)
        else:
            pygame.draw.circle(surface, (242, 248, 255), (sx, sy), pr.radius)
            pygame.draw.circle(surface, (132, 158, 198), (sx, sy), pr.radius, 2)

    # Particles
    for pt in engine.particles:
        sx, sy = to_screen(pt.x, pt.y)
        pygame.draw.circle(surface, pt.color, (sx, sy), max(2, int(pt.size * (pt.life / pt.max_life))))

    # Active Boss HP Bar at top of viewport
    boss = engine.active_boss
    if boss is not None:
        bw = 360
        bx = w // 2 - bw // 2
        by = hud_h + 12
        bar_bg = pygame.Rect(bx, by, bw, 30)
        pygame.draw.rect(surface, (34, 42, 66), bar_bg, border_radius=10)
        fill_w = int((bw - 8) * (boss.hp / max(1, boss.max_hp)))
        pygame.draw.rect(surface, theme.ACCENT_CORAL, (bx + 4, by + 4, fill_w, 22), border_radius=7)
        pygame.draw.rect(surface, theme.WHITE, bar_bg, 2, border_radius=10)
        bf = theme.get_font(15, "extrabold")
        btxt = bf.render(f"{i18n.t(f'{boss.kind}_name')}  ({boss.hp}/{boss.max_hp})", True, theme.WHITE)
        surface.blit(btxt, btxt.get_rect(center=bar_bg.center))

    # Bottom hint / toast banner
    banner_text = engine.toast if engine.toast_timer > 0.0 else engine.spec.hint(i18n.lang)
    if banner_text:
        bf = theme.get_font(16, "bold")
        tsurf = bf.render(banner_text, True, theme.TEXT)
        br = tsurf.get_rect(midbottom=(w // 2, h - 10)).inflate(26, 10)
        pygame.draw.rect(surface, (250, 253, 255), br, border_radius=12)
        border_col = theme.ACCENT_GOLD if engine.toast_timer > 0.0 else theme.PANEL_BORDER
        pygame.draw.rect(surface, border_col, br, 2, border_radius=12)
        surface.blit(tsurf, tsurf.get_rect(center=br.center))

    surface.set_clip(clip_prev)

    # --- Top HUD Bar ---
    clickable: dict[str, pygame.Rect] = {}
    pygame.draw.rect(surface, theme.PANEL_BG, (0, 0, w, hud_h))
    pygame.draw.line(surface, theme.PANEL_BORDER, (0, hud_h - 1), (w, hud_h - 1), 2)

    card_w, card_h = 212, 68
    for idx, p in enumerate(engine.penguins):
        cx = 12 + idx * (card_w + 8)
        cy = 9
        crect = pygame.Rect(cx, cy, card_w, card_h)
        clickable[f"hero_{idx}"] = crect
        is_act = idx == engine.active_idx
        hcol = theme.HERO_COLORS[p.hid]
        bg = theme.PANEL_CARD if is_act else (236, 243, 252)
        pygame.draw.rect(surface, bg, crect, border_radius=12)
        pygame.draw.rect(surface, hcol if is_act else theme.PANEL_BORDER, crect, 3 if is_act else 2, border_radius=12)

        draw_penguin(surface, p.hid, cx + 10, cy + 16, 1, shield_up=p.shield_up)
        nf = theme.get_font(18, "bold")
        name_txt = nf.render(f"{idx + 1}. {engine.hero_name(p.hid)}", True, theme.TEXT)
        surface.blit(name_txt, (cx + 46, cy + 6))

        for hi in range(p.max_hp):
            draw_heart(surface, cx + 54 + hi * 20, cy + 40, hi < p.hp)
        for ii, kind in enumerate(p.inventory[:4]):
            draw_item_icon(surface, kind, cx + 130 + ii * 19, cy + 40, 0.85)
        if p.hid == "pajzsi":
            sf = theme.get_font(12, "bold")
            st = sf.render("↑" if p.shield_up else "→", True, hcol)
            surface.blit(st, (crect.right - 20, cy + 8))

    rx = w - 12
    menu_r = pygame.Rect(rx - 84, 12, 84, 32)
    clickable["menu"] = menu_r
    draw_button(surface, menu_r, "Menü" if i18n.lang == "hu" else "Menu", theme.BTN_GREY, menu_r.collidepoint(mouse_pos), font_size=16)

    lang_r = pygame.Rect(menu_r.left - 56, 12, 48, 32)
    clickable["lang"] = lang_r
    draw_button(surface, lang_r, i18n.lang.upper(), theme.BTN_PURPLE, lang_r.collidepoint(mouse_pos), font_size=15)

    sfx_r = pygame.Rect(lang_r.left - 82, 12, 74, 32)
    clickable["sfx"] = sfx_r
    draw_audio_pill(surface, sfx_r, "sfx", sfx_on, i18n.t("sfx_label"), sfx_r.collidepoint(mouse_pos))

    mus_r = pygame.Rect(sfx_r.left - 90, 12, 82, 32)
    clickable["music"] = mus_r
    draw_audio_pill(surface, mus_r, "music", music_on, i18n.t("music_label"), mus_r.collidepoint(mouse_pos))

    at_exit_cnt = sum(1 for p in engine.penguins if p.alive and p.at_exit)
    ef = theme.get_font(15, "bold")
    gem_part = f"  •  ◆ {engine.gems_collected}/{engine.gems_total}" if engine.gems_total > 0 else ""
    exit_txt = ef.render(
        f"{engine.spec.title(i18n.lang)}  •  {i18n.t('exit_progress', count=at_exit_cnt)}{gem_part}",
        True,
        theme.GOOD if at_exit_cnt == 3 else theme.TEXT,
    )
    surface.blit(exit_txt, (w - exit_txt.get_width() - 14, 52))

    return clickable


def draw_main_menu(
    surface: pygame.Surface,
    i18n: I18n,
    progress: ProgressData,
    *,
    music_on: bool,
    sfx_on: bool,
    mouse_pos: tuple[int, int],
    version: str,
) -> dict[str, pygame.Rect]:
    w, h = surface.get_size()
    draw_episode_backdrop(surface, "ep1", pygame.time.get_ticks() * 0.015)

    clickable: dict[str, pygame.Rect] = {}
    sfx_r = pygame.Rect(w - 94, 16, 78, 34)
    mus_r = pygame.Rect(sfx_r.left - 94, 16, 86, 34)
    clickable["sfx"] = sfx_r
    clickable["music"] = mus_r
    draw_audio_pill(surface, mus_r, "music", music_on, i18n.t("music_label"), mus_r.collidepoint(mouse_pos))
    draw_audio_pill(surface, sfx_r, "sfx", sfx_on, i18n.t("sfx_label"), sfx_r.collidepoint(mouse_pos))

    card = pygame.Rect(0, 0, 560, 568)
    card.center = (w // 2, h // 2)
    pygame.draw.rect(surface, theme.PANEL_SHADOW, card.move(0, 6), border_radius=24)
    pygame.draw.rect(surface, theme.PANEL_BG, card, border_radius=24)
    pygame.draw.rect(surface, theme.PANEL_BORDER, card, 3, border_radius=24)

    tf = theme.get_font(48, "extrabold")
    tsurf = tf.render(i18n.t("title"), True, theme.TEXT)
    surface.blit(tsurf, tsurf.get_rect(midtop=(card.centerx, card.top + 20)))

    sf = theme.get_font(18, "medium")
    ssurf = sf.render(i18n.t("subtitle"), True, theme.TEXT_SOFT)
    surface.blit(ssurf, ssurf.get_rect(midtop=(card.centerx, card.top + 76)))

    t_anim = pygame.time.get_ticks() * 0.004
    for i, hid in enumerate(["villam", "bardos", "pajzsi"]):
        px = card.centerx - 110 + i * 96
        py = card.top + 118
        draw_penguin(surface, hid, px, py, 1, walk_phase=t_anim + i, shield_up=(hid == "pajzsi"))
        nf = theme.get_font(15, "bold")
        nt = nf.render(i18n.t(f"hero_{hid}_name"), True, theme.HERO_COLORS[hid])
        surface.blit(nt, nt.get_rect(midtop=(px + 13, py + 38)))

    btn_w, btn_h = 340, 46
    bx = card.centerx - btn_w // 2
    by = card.top + 194
    buttons = [
        ("new_game", i18n.t("menu_new_game"), theme.BTN_MINT, False),
        ("continue", i18n.t("menu_continue"), theme.BTN_BLUE, progress.unlocked_level <= 1 and not progress.completed_levels),
        ("episodes", i18n.t("menu_episodes"), theme.BTN_TEAL, False),
        ("language", i18n.t("menu_language"), theme.BTN_PURPLE, False),
        ("help", i18n.t("menu_help"), theme.BTN_YELLOW, False),
        ("quit", i18n.t("menu_quit"), theme.BTN_PINK, False),
    ]
    for idx, (key, label, pal, disabled) in enumerate(buttons):
        r = pygame.Rect(bx, by + idx * 54, btn_w, btn_h)
        clickable[key] = r
        draw_button(surface, r, label, pal, r.collidepoint(mouse_pos), disabled=disabled, font_size=20)

    ff = theme.get_font(14, "medium")
    ft = ff.render(f"v{version}  •  MIT © 2026 Siposs Attila", True, theme.TEXT_SOFT)
    surface.blit(ft, ft.get_rect(midbottom=(card.centerx, card.bottom - 12)))

    return clickable


def draw_episode_select(
    surface: pygame.Surface,
    selected_ep: int,
    levels: list[LevelSpec],
    progress: ProgressData,
    i18n: I18n,
    mouse_pos: tuple[int, int],
) -> dict[str, pygame.Rect]:
    w, h = surface.get_size()
    draw_episode_backdrop(surface, f"ep{selected_ep}", 160.0)
    clickable: dict[str, pygame.Rect] = {}

    card = pygame.Rect(0, 0, 920, 620)
    card.center = (w // 2, h // 2)
    pygame.draw.rect(surface, theme.PANEL_SHADOW, card.move(0, 6), border_radius=22)
    pygame.draw.rect(surface, theme.PANEL_BG, card, border_radius=22)
    pygame.draw.rect(surface, theme.PANEL_BORDER, card, 3, border_radius=22)

    tf = theme.get_font(34, "extrabold")
    tsurf = tf.render(i18n.t("menu_episodes"), True, theme.TEXT)
    surface.blit(tsurf, tsurf.get_rect(midtop=(card.centerx, card.top + 18)))

    # 3 Episode Tabs
    tab_w = 274
    ep_pals = {1: theme.BTN_BLUE, 2: theme.BTN_TEAL, 3: theme.BTN_ORANGE}
    for ep_num in (1, 2, 3):
        unlocked = progress.is_episode_unlocked(ep_num)
        done = progress.is_episode_completed(ep_num)
        tx = card.left + 32 + (ep_num - 1) * (tab_w + 17)
        tr = pygame.Rect(tx, card.top + 74, tab_w, 54)
        clickable[f"ep_{ep_num}"] = tr
        pal = theme.BTN_MINT if (done and ep_num == selected_ep) else (ep_pals[ep_num] if unlocked else theme.BTN_GREY)
        prefix = "✓ " if done else ("" if unlocked else "[!] ")
        draw_button(surface, tr, f"{prefix}{i18n.t(f'ep{ep_num}_name')}", pal, tr.collidepoint(mouse_pos), disabled=False, font_size=16)
        if ep_num == selected_ep:
            pygame.draw.rect(surface, theme.TEXT, tr.inflate(4, 4), 3, border_radius=14)

    # Selected episode description & intro
    ep_unlocked = progress.is_episode_unlocked(selected_ep)
    df = theme.get_font(17, "bold")
    desc = i18n.t(f"ep{selected_ep}_desc") if ep_unlocked else i18n.t("ep_locked_hint")
    dsurf = df.render(desc, True, theme.TEXT if ep_unlocked else theme.BAD)
    surface.blit(dsurf, dsurf.get_rect(midtop=(card.centerx, card.top + 142)))

    inf = theme.get_font(15, "medium")
    isurf = inf.render(i18n.t(f"ep{selected_ep}_intro"), True, theme.TEXT_SOFT)
    surface.blit(isurf, isurf.get_rect(midtop=(card.centerx, card.top + 170)))

    # Levels for selected episode
    lo, hi = EPISODE_RANGES[selected_ep]
    ep_levels = [lv for lv in levels if lo <= lv.num <= hi]
    for idx, lv in enumerate(ep_levels):
        unlocked = lv.num <= progress.unlocked_level
        done = lv.num in progress.completed_levels
        got_gem = lv.num in progress.gem_levels
        r = pygame.Rect(card.left + 44, card.top + 208 + idx * 56, card.width - 88, 46)
        clickable[f"level_{lv.num}"] = r
        pal = theme.BTN_MINT if done else (ep_pals[selected_ep] if unlocked else theme.BTN_GREY)
        status = i18n.t("completed") if done else (i18n.t("unlocked") if unlocked else i18n.t("locked"))
        gem_tag = "  ◆" if got_gem else ""
        draw_button(surface, r, f"{lv.title(i18n.lang)}   [{status}]{gem_tag}", pal, r.collidepoint(mouse_pos), disabled=not unlocked, font_size=18)

    back_r = pygame.Rect(card.centerx - 110, card.bottom - 58, 220, 42)
    clickable["back"] = back_r
    draw_button(surface, back_r, i18n.t("back"), theme.BTN_GREY, back_r.collidepoint(mouse_pos), font_size=19)
    return clickable


def draw_modal_card(
    surface: pygame.Surface,
    title: str,
    body_lines: list[str],
    buttons: list[tuple[str, str, tuple[tuple[int, int, int], tuple[int, int, int]]]],
    mouse_pos: tuple[int, int],
    *,
    width: int = 620,
) -> dict[str, pygame.Rect]:
    w, h = surface.get_size()
    dim = pygame.Surface((w, h), pygame.SRCALPHA)
    dim.fill((22, 32, 54, 150))
    surface.blit(dim, (0, 0))

    line_h = 28
    card_h = 156 + len(body_lines) * line_h
    card = pygame.Rect(0, 0, width, min(h - 60, card_h))
    card.center = (w // 2, h // 2)
    pygame.draw.rect(surface, theme.PANEL_SHADOW, card.move(0, 6), border_radius=20)
    pygame.draw.rect(surface, theme.PANEL_BG, card, border_radius=20)
    pygame.draw.rect(surface, theme.PANEL_BORDER, card, 3, border_radius=20)

    tf = theme.get_font(28, "extrabold")
    tsurf = tf.render(title, True, theme.TEXT)
    surface.blit(tsurf, tsurf.get_rect(midtop=(card.centerx, card.top + 22)))

    bf = theme.get_font(17, "medium")
    for idx, line in enumerate(body_lines):
        lsurf = bf.render(line, True, theme.TEXT_SOFT)
        surface.blit(lsurf, lsurf.get_rect(midtop=(card.centerx, card.top + 72 + idx * line_h)))

    clickable: dict[str, pygame.Rect] = {}
    if buttons:
        gap = 16
        bw = min(250, (card.width - 56 - gap * (len(buttons) - 1)) // len(buttons))
        total_w = bw * len(buttons) + gap * (len(buttons) - 1)
        sx = card.centerx - total_w // 2
        by = card.bottom - 66
        for i, (key, label, pal) in enumerate(buttons):
            r = pygame.Rect(sx + i * (bw + gap), by, bw, 44)
            clickable[key] = r
            draw_button(surface, r, label, pal, r.collidepoint(mouse_pos), font_size=17)

    return clickable
