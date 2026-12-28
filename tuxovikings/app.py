"""Main pygame application for Tuxo Vikings v0.2.0 (3 Episodes, 15 Levels)."""
from __future__ import annotations

import argparse
import pygame

from . import __version__, theme
from .audio import AudioManager
from .engine import GameEngine
from .i18n import I18n
from .level_data import LevelSpec, load_all_levels
from .progress import EPISODE_RANGES, ProgressData, load_progress, save_progress
from .renderer import (
    draw_episode_select,
    draw_game_screen,
    draw_main_menu,
    draw_modal_card,
)
from .sprites import SpriteBank


class TuxoVikingsApp:
    def __init__(self, *, muted: bool = False, lang: str | None = None) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((theme.WIDTH, theme.HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption(f"Tuxo Vikings v{__version__}")
        self.clock = pygame.time.Clock()

        self.progress: ProgressData = load_progress()
        chosen_lang = lang if lang in ("hu", "en") else self.progress.lang
        self.i18n = I18n(lang=chosen_lang)
        self.progress.lang = self.i18n.lang

        self.audio = AudioManager(muted=muted)
        self.sprites = SpriteBank(theme.TILE_SIZE)
        self.levels: list[LevelSpec] = load_all_levels()

        self.mode: str = "menu"  # "menu", "episodes", "level_intro", "playing"
        self.selected_ep: int = 1
        self.overlay: str | None = None  # None, "help", "confirm_menu", "confirm_quit"
        self.current_level_idx: int = 0
        self.engine: GameEngine | None = None
        self.clickable: dict[str, pygame.Rect] = {}
        self.running: bool = True

    def start_level(self, level_num: int, *, show_intro: bool = True) -> None:
        idx = max(0, min(len(self.levels) - 1, level_num - 1))
        self.current_level_idx = idx
        spec = self.levels[idx]
        self.selected_ep = spec.episode
        self.engine = GameEngine(spec, self.i18n, sfx_cb=self.audio.play)
        self.audio.start_music(spec.theme_id)
        self.overlay = None
        self.mode = "level_intro" if show_intro else "playing"

    def _retry_current(self, *, full_restart: bool = False) -> None:
        if self.engine is not None and not full_restart and self.engine.has_checkpoint():
            self.engine.restore_checkpoint()
            self.audio.play("ui_click")
        else:
            self.start_level(self.current_level_idx + 1, show_intro=False)

    def _toggle_language(self) -> None:
        new_lang = self.i18n.toggle()
        self.progress.lang = new_lang
        save_progress(self.progress)
        self.audio.play("ui_click")

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(theme.FPS) / 1000.0
            self._handle_events()
            self._update(dt)
            self._render()
            pygame.display.flip()
        pygame.quit()

    def _handle_events(self) -> None:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.running = False
                return
            if ev.type == pygame.VIDEORESIZE:
                nw = max(theme.MIN_WIDTH, ev.w)
                nh = max(theme.MIN_HEIGHT, ev.h)
                self.screen = pygame.display.set_mode((nw, nh), pygame.RESIZABLE)
            elif ev.type == pygame.KEYDOWN:
                self._on_keydown(ev)
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self._on_click(ev.pos)

    def _on_keydown(self, ev: pygame.event.Event) -> None:
        k = ev.key
        mods = ev.mod

        if k == pygame.K_m:
            self.audio.toggle_music()
            return
        if k == pygame.K_s and (mods & pygame.KMOD_SHIFT):
            self.audio.toggle_sfx()
            return

        if self.overlay == "help":
            if k in (pygame.K_ESCAPE, pygame.K_F1, pygame.K_RETURN, pygame.K_SPACE):
                self.overlay = None
                self.audio.play("ui_click")
            return
        if self.overlay == "confirm_menu":
            if k in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_1):
                self.overlay = None
                self.audio.play("ui_click")
            elif k == pygame.K_2:
                self.overlay = None
                self.mode = "menu"
                self.audio.start_music("ep1")
                self.audio.play("ui_click")
            return
        if self.overlay == "confirm_quit":
            if k == pygame.K_ESCAPE:
                self.overlay = None
                self.audio.play("ui_click")
            elif k in (pygame.K_RETURN, pygame.K_y):
                self.running = False
            return

        if k == pygame.K_F1:
            self.overlay = "help"
            self.audio.play("ui_click")
            return

        if self.mode == "menu":
            if k == pygame.K_ESCAPE:
                self.overlay = "confirm_quit"
                self.audio.play("ui_click")
            elif k in (pygame.K_RETURN, pygame.K_SPACE):
                self.start_level(1)
            return

        if self.mode == "episodes":
            if k == pygame.K_ESCAPE:
                self.mode = "menu"
                self.audio.play("ui_click")
            return

        if self.mode == "level_intro":
            if k in (pygame.K_RETURN, pygame.K_SPACE):
                self.mode = "playing"
                self.audio.play("ui_click")
            elif k == pygame.K_ESCAPE:
                self.mode = "menu"
                self.audio.play("ui_click")
            return

        if self.mode == "playing" and self.engine is not None:
            if self.engine.status == "won":
                if k in (pygame.K_RETURN, pygame.K_SPACE):
                    if self.current_level_idx + 1 < len(self.levels):
                        self.start_level(self.current_level_idx + 2)
                    else:
                        self.mode = "menu"
                        self.audio.start_music("ep1")
                elif k == pygame.K_ESCAPE:
                    self.mode = "menu"
                    self.audio.start_music("ep1")
                return
            if self.engine.status == "failed":
                if k in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE):
                    self._retry_current(full_restart=bool(mods & pygame.KMOD_SHIFT))
                elif k == pygame.K_ESCAPE:
                    self.mode = "menu"
                    self.audio.start_music("ep1")
                return

            if k == pygame.K_ESCAPE:
                self.overlay = "confirm_menu"
                self.audio.play("ui_click")
            elif k == pygame.K_TAB:
                self.engine.switch_penguin()
            elif k == pygame.K_1:
                self.engine.switch_penguin(0)
            elif k == pygame.K_2:
                self.engine.switch_penguin(1)
            elif k == pygame.K_3:
                self.engine.switch_penguin(2)
            elif k in (pygame.K_f, pygame.K_z, pygame.K_j):
                self.engine.trigger_primary()
            elif k in (pygame.K_g, pygame.K_x, pygame.K_k):
                self.engine.trigger_secondary()
            elif k in (pygame.K_e, pygame.K_c, pygame.K_l):
                self.engine.trigger_interact_or_grapple()
            elif k == pygame.K_t:
                self.engine.pass_item()
            elif k == pygame.K_q:
                self.engine.use_food()
            elif k == pygame.K_r:
                self._retry_current(full_restart=bool(mods & pygame.KMOD_SHIFT))
            elif k in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                self._jump_queued = True

    def _on_click(self, pos: tuple[int, int]) -> None:
        if self.overlay == "help":
            self.overlay = None
            self.audio.play("ui_click")
            return
        if self.overlay == "confirm_menu":
            if self.clickable.get("stay") and self.clickable["stay"].collidepoint(pos):
                self.overlay = None
                self.audio.play("ui_click")
            elif self.clickable.get("go_menu") and self.clickable["go_menu"].collidepoint(pos):
                self.overlay = None
                self.mode = "menu"
                self.audio.start_music("ep1")
                self.audio.play("ui_click")
            return
        if self.overlay == "confirm_quit":
            if self.clickable.get("cancel") and self.clickable["cancel"].collidepoint(pos):
                self.overlay = None
                self.audio.play("ui_click")
            elif self.clickable.get("quit_yes") and self.clickable["quit_yes"].collidepoint(pos):
                self.running = False
            return

        if self.clickable.get("music") and self.clickable["music"].collidepoint(pos):
            self.audio.toggle_music()
            return
        if self.clickable.get("sfx") and self.clickable["sfx"].collidepoint(pos):
            self.audio.toggle_sfx()
            return

        if self.mode == "menu":
            if self.clickable.get("new_game") and self.clickable["new_game"].collidepoint(pos):
                self.audio.play("ui_click")
                self.start_level(1)
            elif self.clickable.get("continue") and self.clickable["continue"].collidepoint(pos):
                if self.progress.unlocked_level > 1 or self.progress.completed_levels:
                    self.audio.play("ui_click")
                    self.start_level(min(self.progress.unlocked_level, len(self.levels)))
            elif self.clickable.get("episodes") and self.clickable["episodes"].collidepoint(pos):
                self.audio.play("ui_click")
                self.mode = "episodes"
            elif self.clickable.get("language") and self.clickable["language"].collidepoint(pos):
                self._toggle_language()
            elif self.clickable.get("help") and self.clickable["help"].collidepoint(pos):
                self.audio.play("ui_click")
                self.overlay = "help"
            elif self.clickable.get("quit") and self.clickable["quit"].collidepoint(pos):
                self.audio.play("ui_click")
                self.overlay = "confirm_quit"
            return

        if self.mode == "episodes":
            if self.clickable.get("back") and self.clickable["back"].collidepoint(pos):
                self.audio.play("ui_click")
                self.mode = "menu"
                return
            for ep_num in (1, 2, 3):
                r = self.clickable.get(f"ep_{ep_num}")
                if r and r.collidepoint(pos):
                    self.selected_ep = ep_num
                    self.audio.play("ui_click")
                    return
            for lv in self.levels:
                r = self.clickable.get(f"level_{lv.num}")
                if r and r.collidepoint(pos) and lv.num <= self.progress.unlocked_level:
                    self.audio.play("ui_click")
                    self.start_level(lv.num)
                    return
            return

        if self.mode == "level_intro":
            if self.clickable.get("start") and self.clickable["start"].collidepoint(pos):
                self.audio.play("ui_click")
                self.mode = "playing"
            elif self.clickable.get("back") and self.clickable["back"].collidepoint(pos):
                self.audio.play("ui_click")
                self.mode = "menu"
                self.audio.start_music("ep1")
            return

        if self.mode == "playing" and self.engine is not None:
            if self.engine.status == "won":
                if self.clickable.get("next") and self.clickable["next"].collidepoint(pos):
                    self.start_level(self.current_level_idx + 2)
                elif self.clickable.get("go_menu") and self.clickable["go_menu"].collidepoint(pos):
                    self.mode = "menu"
                    self.audio.start_music("ep1")
                return
            if self.engine.status == "failed":
                if self.clickable.get("retry") and self.clickable["retry"].collidepoint(pos):
                    self._retry_current(full_restart=False)
                elif self.clickable.get("go_menu") and self.clickable["go_menu"].collidepoint(pos):
                    self.mode = "menu"
                    self.audio.start_music("ep1")
                return

            if self.clickable.get("lang") and self.clickable["lang"].collidepoint(pos):
                self._toggle_language()
                return
            if self.clickable.get("menu") and self.clickable["menu"].collidepoint(pos):
                self.overlay = "confirm_menu"
                self.audio.play("ui_click")
                return
            for idx in range(3):
                r = self.clickable.get(f"hero_{idx}")
                if r and r.collidepoint(pos):
                    self.engine.switch_penguin(idx)
                    return

    def _update(self, dt: float) -> None:
        if self.mode != "playing" or self.engine is None or self.overlay is not None:
            return
        keys = pygame.key.get_pressed()
        move_x = (1 if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) else 0) - (
            1 if (keys[pygame.K_LEFT] or keys[pygame.K_a]) else 0
        )
        move_y = (1 if (keys[pygame.K_DOWN] or keys[pygame.K_s]) else 0) - (
            1 if (keys[pygame.K_UP] or keys[pygame.K_w]) else 0
        )
        jump = getattr(self, "_jump_queued", False)
        self._jump_queued = False

        prev_status = self.engine.status
        self.engine.step(dt, move_x=move_x, move_y=move_y, jump_pressed=jump)
        if prev_status == "playing" and self.engine.status == "won":
            got_gem = self.engine.gems_total > 0 and self.engine.gems_collected >= self.engine.gems_total
            self.progress.mark_completed(self.engine.spec.num, len(self.levels), got_gem=got_gem)
            save_progress(self.progress)

    def _render(self) -> None:
        mouse_pos = pygame.mouse.get_pos()
        self.clickable = {}

        if self.mode == "menu":
            self.clickable = draw_main_menu(
                self.screen,
                self.i18n,
                self.progress,
                music_on=self.audio.music_on,
                sfx_on=self.audio.sfx_on,
                mouse_pos=mouse_pos,
                version=__version__,
            )
        elif self.mode == "episodes":
            self.clickable = draw_episode_select(
                self.screen, self.selected_ep, self.levels, self.progress, self.i18n, mouse_pos
            )
        elif self.engine is not None:
            self.clickable = draw_game_screen(
                self.screen,
                self.engine,
                self.sprites,
                self.i18n,
                music_on=self.audio.music_on,
                sfx_on=self.audio.sfx_on,
                mouse_pos=mouse_pos,
            )
            if self.mode == "level_intro":
                lv = self.engine.spec
                ep_first = EPISODE_RANGES[lv.episode][0]
                lines = []
                if lv.num == ep_first:
                    lines.append(self.i18n.t(f"ep{lv.episode}_intro"))
                    lines.append("")
                lines.append(lv.hint(self.i18n.lang))
                lines.append("")
                lines.append(f"1. {self.i18n.t('hero_villam_name')}: {self.i18n.t('hero_villam_desc')}")
                lines.append(f"2. {self.i18n.t('hero_bardos_name')}: {self.i18n.t('hero_bardos_desc')}")
                lines.append(f"3. {self.i18n.t('hero_pajzsi_name')}: {self.i18n.t('hero_pajzsi_desc')}")
                self.clickable = draw_modal_card(
                    self.screen,
                    lv.title(self.i18n.lang),
                    lines,
                    [
                        ("start", self.i18n.t("start_level"), theme.BTN_MINT),
                        ("back", self.i18n.t("main_menu"), theme.BTN_GREY),
                    ],
                    mouse_pos,
                    width=780,
                )
            elif self.engine.status == "won":
                lv = self.engine.spec
                ep_last = EPISODE_RANGES[lv.episode][1]
                is_ep_end = lv.num == ep_last
                is_game_end = self.current_level_idx + 1 >= len(self.levels)
                title = (
                    self.i18n.t("episode_complete_title", ep=self.i18n.t(f"ep{lv.episode}_name"))
                    if is_ep_end
                    else self.i18n.t("level_complete_title")
                )
                body = [self.i18n.t(f"ep{lv.episode}_outro") if is_ep_end else self.i18n.t("level_complete_body")]
                if self.engine.gems_total > 0:
                    body.append(self.i18n.t("gem_bonus", got=self.engine.gems_collected, total=self.engine.gems_total))
                btns = [("go_menu", self.i18n.t("main_menu"), theme.BTN_BLUE)]
                if not is_game_end:
                    btns.insert(0, ("next", self.i18n.t("next_level"), theme.BTN_MINT))
                self.clickable = draw_modal_card(self.screen, title, body, btns, mouse_pos, width=680)
            elif self.engine.status == "failed":
                retry_lbl = self.i18n.t("retry_checkpoint" if self.engine.has_checkpoint() else "retry_level")
                self.clickable = draw_modal_card(
                    self.screen,
                    self.i18n.t("penguin_fallen_title"),
                    [self.i18n.t("penguin_fallen_body", name=self.engine.fallen_name)],
                    [
                        ("retry", retry_lbl, theme.BTN_ORANGE),
                        ("go_menu", self.i18n.t("main_menu"), theme.BTN_GREY),
                    ],
                    mouse_pos,
                    width=640,
                )

        if self.overlay == "help":
            lines = self.i18n.t("help_lines").split("\n")
            lines.append("")
            lines.append(self.i18n.t("press_any_close"))
            draw_modal_card(self.screen, self.i18n.t("help_title"), lines, [], mouse_pos, width=780)
        elif self.overlay == "confirm_menu":
            self.clickable = draw_modal_card(
                self.screen,
                self.i18n.t("confirm_menu_title"),
                [self.i18n.t("confirm_menu_body")],
                [
                    ("stay", self.i18n.t("continue_play"), theme.BTN_MINT),
                    ("go_menu", self.i18n.t("main_menu"), theme.BTN_PINK),
                ],
                mouse_pos,
            )
        elif self.overlay == "confirm_quit":
            self.clickable = draw_modal_card(
                self.screen,
                self.i18n.t("confirm_quit_title"),
                [self.i18n.t("confirm_quit_body")],
                [
                    ("cancel", self.i18n.t("cancel"), theme.BTN_GREY),
                    ("quit_yes", self.i18n.t("yes_quit"), theme.BTN_PINK),
                ],
                mouse_pos,
            )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Tuxo Vikings - co-op penguin puzzle platformer")
    parser.add_argument("--mute", action="store_true", help="Start with music and SFX muted")
    parser.add_argument("--lang", choices=["hu", "en"], default=None, help="UI language (hu or en)")
    args = parser.parse_args(argv)
    app = TuxoVikingsApp(muted=args.mute, lang=args.lang)
    app.run()


if __name__ == "__main__":
    main()
