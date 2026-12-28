"""JSON level loader and episode metadata for Tuxo Vikings v0.2.0."""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
from typing import Any

LEVELS_DIR = os.path.join(os.path.dirname(__file__), "levels")

SOLID_TILES = {"#", "B", "I", "<", ">"}
ONE_WAY_TILES = {"="}


@dataclass
class LevelSpec:
    num: int
    lid: str
    title_hu: str
    title_en: str
    hint_hu: str
    hint_en: str
    width: int
    height: int
    tiles: list[list[str]]
    spawns: dict[str, tuple[int, int]]
    objects: list[dict[str, Any]] = field(default_factory=list)
    episode: int = 1

    @property
    def theme_id(self) -> str:
        return f"ep{self.episode}"

    def title(self, lang: str) -> str:
        return self.title_en if lang == "en" else self.title_hu

    def hint(self, lang: str) -> str:
        return self.hint_en if lang == "en" else self.hint_hu


def list_level_files() -> list[str]:
    if not os.path.isdir(LEVELS_DIR):
        return []
    return [
        os.path.join(LEVELS_DIR, fn)
        for fn in sorted(os.listdir(LEVELS_DIR))
        if fn.endswith(".json")
    ]


def load_level_file(path: str) -> LevelSpec:
    with open(path, "r", encoding="utf-8") as fh:
        raw = json.load(fh)
    rows: list[str] = raw["grid"]
    height = len(rows)
    width = max(len(r) for r in rows)
    tiles = [list(r.ljust(width, ".")) for r in rows]
    spawns_raw = raw["spawns"]
    spawns = {k: (int(v[0]), int(v[1])) for k, v in spawns_raw.items()}
    num = int(raw["num"])
    default_ep = 1 if num <= 4 else (2 if num <= 9 else 3)
    return LevelSpec(
        num=num,
        lid=str(raw["id"]),
        title_hu=str(raw["title_hu"]),
        title_en=str(raw["title_en"]),
        hint_hu=str(raw.get("hint_hu", "")),
        hint_en=str(raw.get("hint_en", "")),
        width=width,
        height=height,
        tiles=tiles,
        spawns=spawns,
        objects=list(raw.get("objects", [])),
        episode=int(raw.get("episode", default_ep)),
    )


def load_all_levels() -> list[LevelSpec]:
    levels = [load_level_file(p) for p in list_level_files()]
    levels.sort(key=lambda lv: lv.num)
    return levels
