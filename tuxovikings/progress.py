"""Persistent episode/level unlock and bonus gem storage in ~/.local/share/tuxovikings/."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field

DEFAULT_DATA_DIR = os.path.join(os.path.expanduser("~"), ".local", "share", "tuxovikings")

EPISODE_RANGES: dict[int, tuple[int, int]] = {
    1: (1, 4),
    2: (5, 9),
    3: (10, 15),
}


@dataclass
class ProgressData:
    unlocked_level: int = 1
    completed_levels: list[int] = field(default_factory=list)
    gem_levels: list[int] = field(default_factory=list)
    lang: str = "hu"

    def mark_completed(self, level_num: int, total_levels: int, got_gem: bool = False) -> None:
        if level_num not in self.completed_levels:
            self.completed_levels.append(level_num)
            self.completed_levels.sort()
        if got_gem and level_num not in self.gem_levels:
            self.gem_levels.append(level_num)
            self.gem_levels.sort()
        if level_num + 1 <= total_levels and self.unlocked_level < level_num + 1:
            self.unlocked_level = level_num + 1

    def is_episode_unlocked(self, ep_num: int) -> bool:
        if ep_num <= 1:
            return True
        first_lv, _ = EPISODE_RANGES.get(ep_num, (1, 1))
        return self.unlocked_level >= first_lv

    def is_episode_completed(self, ep_num: int) -> bool:
        lo, hi = EPISODE_RANGES.get(ep_num, (1, 1))
        return all(lv in self.completed_levels for lv in range(lo, hi + 1))


def progress_path(data_dir: str = DEFAULT_DATA_DIR) -> str:
    return os.path.join(data_dir, "progress.json")


def load_progress(data_dir: str = DEFAULT_DATA_DIR) -> ProgressData:
    path = progress_path(data_dir)
    if not os.path.exists(path):
        return ProgressData()
    try:
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        return ProgressData(
            unlocked_level=max(1, int(raw.get("unlocked_level", 1))),
            completed_levels=[int(x) for x in raw.get("completed_levels", [])],
            gem_levels=[int(x) for x in raw.get("gem_levels", [])],
            lang=str(raw.get("lang", "hu")),
        )
    except Exception:
        return ProgressData()


def save_progress(prog: ProgressData, data_dir: str = DEFAULT_DATA_DIR) -> None:
    os.makedirs(data_dir, exist_ok=True)
    path = progress_path(data_dir)
    payload = {
        "unlocked_level": prog.unlocked_level,
        "completed_levels": sorted(set(prog.completed_levels)),
        "gem_levels": sorted(set(prog.gem_levels)),
        "lang": prog.lang,
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
