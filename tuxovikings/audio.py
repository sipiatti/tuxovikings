"""Procedural chiptune BGM (one per episode) and SFX for Tuxo Vikings v0.2.0."""
from __future__ import annotations

import numpy as np
import pygame

SAMPLE_RATE = 22050


def _make_sound(samples: np.ndarray, gain: float = 2.4) -> pygame.mixer.Sound:
    boosted = np.tanh(samples * gain) * 0.94
    pcm = (boosted * 32767).astype(np.int16)
    stereo = np.column_stack((pcm, pcm))
    return pygame.sndarray.make_sound(stereo)


def _tone(
    freq: float,
    dur: float,
    vol: float = 0.24,
    wave: str = "square",
    slide: float = 0.0,
    decay: float = 5.0,
) -> np.ndarray:
    n = max(1, int(SAMPLE_RATE * dur))
    t = np.linspace(0.0, dur, n, endpoint=False)
    f = np.maximum(30.0, freq + slide * (t / max(dur, 1e-6)))
    phase = 2.0 * np.pi * np.cumsum(f) / SAMPLE_RATE
    if wave == "square":
        sig = np.sign(np.sin(phase)) * 0.7
    elif wave == "triangle":
        sig = 2.0 * np.abs(2.0 * ((phase / (2 * np.pi)) % 1.0) - 1.0) - 1.0
    elif wave == "noise":
        rng = np.random.default_rng(int(freq) + n)
        sig = rng.uniform(-1.0, 1.0, n)
    else:
        sig = np.sin(phase)
    env = np.exp(-decay * t / max(dur, 1e-6))
    return sig * env * vol


def _build_loop(melody: list[float], bass: list[float], bpm: float, m_wave: str = "square") -> np.ndarray:
    step_dur = 60.0 / bpm / 2.0
    step_n = int(SAMPLE_RATE * step_dur)
    total_n = step_n * len(melody)
    buf = np.zeros(total_n, dtype=np.float64)
    for i, (m_f, b_f) in enumerate(zip(melody, bass)):
        start = i * step_n
        if m_f > 0:
            seg = _tone(m_f, step_dur * 0.92, vol=0.11, wave=m_wave, decay=3.4)
            buf[start : start + len(seg)] += seg[: total_n - start]
        if b_f > 0:
            seg_b = _tone(b_f, step_dur * 0.95, vol=0.14, wave="triangle", decay=2.4)
            buf[start : start + len(seg_b)] += seg_b[: total_n - start]
    return buf


def _build_episode_bgm(ep: str) -> np.ndarray:
    if ep == "ep2":
        # Crystal Ice Mine — shimmering A-minor cavern arpeggios
        melody = [
            440.00, 523.25, 659.25, 523.25, 587.33, 0, 523.25, 440.00,
            392.00, 493.88, 587.33, 493.88, 523.25, 0, 440.00, 0,
            440.00, 659.25, 783.99, 659.25, 698.46, 0, 659.25, 587.33,
            523.25, 493.88, 440.00, 392.00, 440.00, 0, 329.63, 0,
        ]
        bass = [
            110.00, 0, 110.00, 164.81, 146.83, 0, 146.83, 110.00,
            98.00, 0, 98.00, 146.83, 130.81, 0, 110.00, 0,
            110.00, 0, 164.81, 164.81, 174.61, 0, 164.81, 146.83,
            130.81, 123.47, 110.00, 98.00, 110.00, 0, 110.00, 0,
        ]
        return _build_loop(melody, bass, bpm=120.0, m_wave="triangle")
    if ep == "ep3":
        # Volcanic Citadel — driving E-minor fortress march
        melody = [
            329.63, 329.63, 392.00, 493.88, 440.00, 392.00, 369.99, 329.63,
            293.66, 329.63, 369.99, 392.00, 329.63, 0, 246.94, 0,
            329.63, 493.88, 587.33, 493.88, 523.25, 493.88, 440.00, 392.00,
            369.99, 392.00, 440.00, 369.99, 329.63, 0, 329.63, 0,
        ]
        bass = [
            82.41, 82.41, 123.47, 82.41, 110.00, 110.00, 98.00, 82.41,
            73.42, 73.42, 92.50, 98.00, 82.41, 82.41, 123.47, 82.41,
            82.41, 82.41, 146.83, 123.47, 130.81, 123.47, 110.00, 98.00,
            92.50, 98.00, 110.00, 123.47, 82.41, 82.41, 82.41, 0,
        ]
        return _build_loop(melody, bass, bpm=144.0, m_wave="square")
    # Episode 1: Training Fjord — upbeat D-Dorian adventure
    melody = [
        293.66, 0, 349.23, 392.00, 440.00, 0, 392.00, 349.23,
        329.63, 0, 293.66, 261.63, 293.66, 0, 220.00, 0,
        293.66, 349.23, 440.00, 523.25, 493.88, 0, 440.00, 392.00,
        349.23, 329.63, 293.66, 329.63, 293.66, 0, 0, 0,
    ]
    bass = [
        146.83, 146.83, 146.83, 146.83, 174.61, 174.61, 196.00, 196.00,
        130.81, 130.81, 130.81, 130.81, 146.83, 146.83, 110.00, 110.00,
        146.83, 146.83, 174.61, 174.61, 196.00, 196.00, 164.81, 164.81,
        174.61, 174.61, 130.81, 130.81, 146.83, 146.83, 146.83, 0,
    ]
    return _build_loop(melody, bass, bpm=132.0, m_wave="square")


class AudioManager:
    def __init__(self, muted: bool = False) -> None:
        self.available = False
        self.music_on = not muted
        self.sfx_on = not muted
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self.bgm_tracks: dict[str, pygame.mixer.Sound] = {}
        self.current_ep: str = "ep1"
        self._bgm_channel: pygame.mixer.Channel | None = None

        if not muted:
            self._ensure_init()
            if self.music_on:
                self.start_music("ep1")

    def _ensure_init(self) -> bool:
        if self.available:
            return True
        try:
            cur = pygame.mixer.get_init()
            if not cur or cur[0] != SAMPLE_RATE or cur[2] != 2:
                if cur:
                    pygame.mixer.quit()
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(16)
            pygame.mixer.set_reserved(1)
            self._bgm_channel = pygame.mixer.Channel(0)
            self._build_sounds()
            self.available = True
            return True
        except Exception:
            self.available = False
            return False

    def _build_sounds(self) -> None:
        self.sounds["jump"] = _make_sound(_tone(310, 0.14, 0.24, "square", slide=240))
        self.sounds["dash"] = _make_sound(
            np.concatenate([_tone(220, 0.08, 0.28, "noise", decay=6.0), _tone(160, 0.10, 0.22, "square", slide=180)])
        )
        self.sounds["wall_break"] = _make_sound(
            _tone(120, 0.22, 0.34, "noise", decay=4.5) + _tone(95, 0.22, 0.26, "square", slide=-45)
        )
        self.sounds["sword"] = _make_sound(_tone(540, 0.11, 0.24, "noise", decay=7.0) + _tone(420, 0.11, 0.20, "triangle", slide=-220))
        self.sounds["shoot"] = _make_sound(_tone(660, 0.10, 0.20, "square", slide=-280))
        self.sounds["grapple"] = _make_sound(_tone(480, 0.14, 0.22, "triangle", slide=260))
        self.sounds["shield_block"] = _make_sound(_tone(780, 0.12, 0.26, "triangle", slide=-120, decay=6.5))
        self.sounds["switch"] = _make_sound(
            np.concatenate([_tone(420, 0.06, 0.22, "square"), _tone(620, 0.09, 0.24, "square")])
        )
        self.sounds["plate"] = _make_sound(_tone(500, 0.07, 0.20, "triangle", slide=120))
        self.sounds["pickup"] = _make_sound(
            np.concatenate([_tone(523, 0.07, 0.22, "triangle"), _tone(784, 0.12, 0.24, "triangle")])
        )
        self.sounds["gem"] = _make_sound(
            np.concatenate([_tone(659, 0.06, 0.22, "triangle"), _tone(880, 0.07, 0.24, "triangle"), _tone(1174, 0.14, 0.26, "triangle")])
        )
        self.sounds["checkpoint"] = _make_sound(
            np.concatenate([_tone(440, 0.08, 0.22, "triangle"), _tone(554, 0.08, 0.22, "triangle"), _tone(659, 0.16, 0.25, "triangle")])
        )
        self.sounds["icicle"] = _make_sound(_tone(920, 0.14, 0.22, "noise", decay=6.0) + _tone(640, 0.14, 0.18, "triangle", slide=-360))
        self.sounds["door_open"] = _make_sound(
            np.concatenate([_tone(260, 0.09, 0.22, "square"), _tone(390, 0.09, 0.22, "square"), _tone(520, 0.14, 0.24, "triangle")])
        )
        self.sounds["hurt"] = _make_sound(_tone(210, 0.18, 0.30, "square", slide=-110))
        self.sounds["boss_hit"] = _make_sound(_tone(180, 0.16, 0.32, "square", slide=-80) + _tone(320, 0.16, 0.22, "noise"))
        self.sounds["boss_defeat"] = _make_sound(
            np.concatenate([
                _tone(220, 0.10, 0.28, "noise"),
                _tone(330, 0.10, 0.24, "square"),
                _tone(440, 0.10, 0.24, "square"),
                _tone(660, 0.26, 0.28, "triangle", decay=2.8),
            ])
        )
        self.sounds["death"] = _make_sound(
            np.concatenate([_tone(260, 0.12, 0.26, "square", slide=-60), _tone(160, 0.22, 0.28, "square", slide=-70)])
        )
        self.sounds["level_win"] = _make_sound(
            np.concatenate([
                _tone(392, 0.09, 0.22, "square"),
                _tone(493.88, 0.09, 0.22, "square"),
                _tone(587.33, 0.09, 0.24, "square"),
                _tone(783.99, 0.24, 0.26, "triangle", decay=3.0),
            ])
        )
        self.sounds["ui_click"] = _make_sound(_tone(540, 0.05, 0.18, "triangle", slide=80))
        for ep in ("ep1", "ep2", "ep3"):
            self.bgm_tracks[ep] = _make_sound(_build_episode_bgm(ep), gain=1.55)

    def start_music(self, ep: str | None = None) -> None:
        if ep is not None and ep in ("ep1", "ep2", "ep3"):
            changed = ep != self.current_ep
            self.current_ep = ep
        else:
            changed = False
        if not self.music_on:
            return
        if not self._ensure_init():
            return
        snd = self.bgm_tracks.get(self.current_ep)
        if self._bgm_channel and snd:
            if changed or not self._bgm_channel.get_busy():
                self._bgm_channel.stop()
                self._bgm_channel.set_volume(0.34)
                self._bgm_channel.play(snd, loops=-1)

    def stop_music(self) -> None:
        if self._bgm_channel:
            self._bgm_channel.stop()

    def toggle_music(self) -> bool:
        self.music_on = not self.music_on
        if self.music_on:
            self.start_music(self.current_ep)
        else:
            self.stop_music()
        return self.music_on

    def toggle_sfx(self) -> bool:
        self.sfx_on = not self.sfx_on
        if self.sfx_on:
            self._ensure_init()
            self.play("ui_click")
        return self.sfx_on

    def play(self, name: str) -> None:
        if not self.sfx_on:
            return
        if not self._ensure_init():
            return
        snd = self.sounds.get(name)
        if snd is not None:
            snd.play()
