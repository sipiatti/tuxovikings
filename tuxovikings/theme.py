"""Pastel Nordic-Antarctic Tuxo theme, episode palettes, fonts, and layout constants."""
from __future__ import annotations

import os
import pygame

WIDTH, HEIGHT = 1280, 760
MIN_WIDTH, MIN_HEIGHT = 1024, 640
FPS = 60
TILE_SIZE = 40
HUD_HEIGHT = 86

# Base UI palette
BG_SKY_TOP = (196, 228, 255)
BG_SKY_BOTTOM = (232, 245, 255)
BG_MOUNTAIN_FAR = (166, 202, 236)
BG_MOUNTAIN_NEAR = (138, 180, 222)

# Episode-specific visual themes
EPISODE_THEMES: dict[str, dict[str, tuple[int, int, int]]] = {
    "ep1": {
        "sky_top": (196, 228, 255),
        "sky_bottom": (232, 245, 255),
        "bg_far": (166, 202, 236),
        "bg_near": (138, 180, 222),
        "cap": (240, 248, 255),
        "stone_top": (108, 134, 168),
        "stone_bot": (90, 114, 148),
        "stone_line": (132, 160, 194),
        "stone_dark": (70, 92, 124),
        "accent": (76, 148, 236),
    },
    "ep2": {
        "sky_top": (48, 66, 112),
        "sky_bottom": (88, 124, 174),
        "bg_far": (64, 92, 144),
        "bg_near": (52, 78, 126),
        "cap": (196, 242, 255),
        "stone_top": (76, 118, 168),
        "stone_bot": (58, 92, 142),
        "stone_line": (122, 182, 228),
        "stone_dark": (40, 64, 104),
        "accent": (84, 214, 228),
    },
    "ep3": {
        "sky_top": (82, 46, 68),
        "sky_bottom": (152, 82, 76),
        "bg_far": (108, 56, 72),
        "bg_near": (86, 44, 58),
        "cap": (250, 152, 84),
        "stone_top": (98, 76, 86),
        "stone_bot": (74, 56, 66),
        "stone_line": (146, 104, 96),
        "stone_dark": (48, 34, 44),
        "accent": (244, 134, 68),
    },
}

PANEL_BG = (246, 250, 255)
PANEL_CARD = (255, 255, 255)
PANEL_BORDER = (190, 210, 236)
PANEL_SHADOW = (166, 188, 220)

TEXT = (42, 50, 82)
TEXT_SOFT = (102, 116, 152)
TEXT_LIGHT = (244, 249, 255)
WHITE = (255, 255, 255)

ACCENT_BLUE = (76, 148, 236)
ACCENT_TEAL = (54, 178, 176)
ACCENT_MINT = (68, 194, 134)
ACCENT_GOLD = (234, 172, 52)
ACCENT_ORANGE = (236, 132, 64)
ACCENT_CORAL = (232, 82, 104)
ACCENT_PURPLE = (146, 114, 224)

GOOD = (46, 168, 112)
WARN = (226, 148, 42)
BAD = (224, 72, 96)

BTN_MINT = ((102, 212, 156), (48, 156, 106))
BTN_BLUE = ((112, 182, 255), (62, 128, 212))
BTN_PURPLE = ((176, 142, 255), (124, 92, 212))
BTN_ORANGE = ((255, 172, 108), (218, 118, 56))
BTN_PINK = ((255, 138, 168), (212, 86, 122))
BTN_TEAL = ((94, 206, 210), (46, 152, 158))
BTN_GREY = ((216, 222, 236), (166, 176, 202))
BTN_YELLOW = ((255, 214, 112), (214, 162, 46))

HERO_COLORS = {
    "villam": (64, 196, 178),
    "bardos": (236, 108, 118),
    "pajzsi": (106, 158, 242),
}

DOOR_COLORS = {
    "gold": (240, 190, 62),
    "blue": (78, 156, 242),
    "red": (234, 94, 112),
    "green": (72, 196, 132),
}

FONT_DIR = os.path.join(os.path.dirname(__file__), "assets", "fonts")
_FONT_CACHE: dict[tuple[str, int], pygame.font.Font] = {}


def get_font(size: int, weight: str = "medium") -> pygame.font.Font:
    """Return cached Baloo 2 font (medium, bold, extrabold)."""
    key = (weight, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    fname_map = {
        "medium": "Baloo2-Medium.ttf",
        "bold": "Baloo2-Bold.ttf",
        "extrabold": "Baloo2-ExtraBold.ttf",
    }
    fpath = os.path.join(FONT_DIR, fname_map.get(weight, "Baloo2-Medium.ttf"))
    if os.path.exists(fpath):
        font = pygame.font.Font(fpath, size)
    else:
        font = pygame.font.SysFont("dejavusans", size, bold=(weight != "medium"))
    _FONT_CACHE[key] = font
    return font
