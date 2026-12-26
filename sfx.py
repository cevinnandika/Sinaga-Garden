"""
sfx.py
Audio & Musik Latar Akustik Kalimba Nusantara lembut (tanpa square-wave kasar) untuk Pygame.
Tekan [M] kapan saja untuk mute/unmute musik latar.
"""

import array
import math
import random
import pygame


class SoundManager:
    def __init__(self):
        self.enabled = False
        self.bgm_muted = False
        self.sounds = {}
        self.bgm_sound = None
        self.bgm_channel = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=1024)
            self.enabled = True
            self._build_all()
        except Exception:
            self.enabled = False

    def _make_soft_tone(self, freq_start, freq_end, dur, vol=0.14, warm_harm=0.12):
        sr = 22050
        n = int(sr * dur)
        buf = array.array("h", [0] * n)
        phase = 0.0
        for i in range(n):
            t = i / max(1, n)
            freq = freq_start + (freq_end - freq_start) * t
            phase += math.tau * freq / sr
            env = min(1.0, t * 28.0) * ((1.0 - t) ** 1.6)
            s = math.sin(phase) * (1.0 - warm_harm) + math.sin(phase * 2.0) * warm_harm
            buf[i] = int(max(-32767, min(32767, s * env * vol * 32767)))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _make_thud(self, f_start, f_end, dur, vol=0.18):
        """Ketukan kayu/tanah lembut dan natural."""
        sr = 22050
        n = int(sr * dur)
        buf = array.array("h", [0] * n)
        phase = 0.0
        lp = 0.0
        for i in range(n):
            t = i / max(1, n)
            freq = f_start + (f_end - f_start) * t
            phase += math.tau * freq / sr
            lp = lp * 0.82 + random.uniform(-1.0, 1.0) * 0.18
            env = min(1.0, t * 35.0) * math.exp(-t * 5.2)
            s = math.sin(phase) * 0.78 + lp * 0.22
            buf[i] = int(max(-32767, min(32767, s * env * vol * 32767)))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _make_water_drop(self, dur=0.14, vol=0.13):
        """Percikan air lembut low-pass."""
        sr = 22050
        n = int(sr * dur)
        buf = array.array("h", [0] * n)
        lp = 0.0
        phase = 0.0
        for i in range(n):
            t = i / max(1, n)
            lp = lp * 0.78 + random.uniform(-1.0, 1.0) * 0.22
            phase += math.tau * (320.0 + 380.0 * t) / sr
            env = math.sin(t * math.pi)
            s = lp * 0.55 + math.sin(phase) * 0.45 * (1.0 - t)
            buf[i] = int(max(-32767, min(32767, s * env * vol * 32767)))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _make_kalimba_chime(self, notes, note_dur=0.085, vol=0.14):
        sr = 22050
        per = int(sr * note_dur)
        tail = int(sr * 0.14)
        total = per * len(notes) + tail
        acc = [0.0] * total
        for idx, freq in enumerate(notes):
            start = idx * per
            span = per + tail
            for j in range(span):
                if start + j >= total:
                    break
                t = j / sr
                nt = j / max(1, span)
                env = min(1.0, nt * 24.0) * math.exp(-nt * 4.2)
                s = math.sin(math.tau * freq * t) * 0.85 + math.sin(math.tau * freq * 2.0 * t) * 0.15
                acc[start + j] += s * env * vol
        buf = array.array("h", [int(max(-32767, min(32767, v * 32767))) for v in acc])
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _make_bgm(self):
        """Musik desa santai ala kalimba/angklung akustik (32 ketukan lembut dengan jeda bernapas)."""
        sr = 22050
        # 0.0 = jeda bernapas agar rileks & tidak bikin pusing
        melody = [
            329.63, 0.0, 392.00, 440.00, 392.00, 0.0, 329.63, 293.66,
            261.63, 0.0, 293.66, 329.63, 293.66, 0.0, 0.0, 0.0,
            392.00, 0.0, 440.00, 523.25, 440.00, 0.0, 392.00, 329.63,
            293.66, 329.63, 392.00, 0.0, 329.63, 0.0, 0.0, 0.0,
        ]
        bass_seq = [
            130.81, 0.0, 0.0, 0.0, 196.00, 0.0, 0.0, 0.0,
            174.61, 0.0, 0.0, 0.0, 196.00, 0.0, 0.0, 0.0,
            130.81, 0.0, 0.0, 0.0, 220.00, 0.0, 0.0, 0.0,
            174.61, 0.0, 196.00, 0.0, 130.81, 0.0, 0.0, 0.0,
        ]
        step_dur = 0.46
        per_step = int(sr * step_dur)
        total = per_step * len(melody)
        acc = [0.0] * total
        ring_m = int(sr * 1.15)
        ring_b = int(sr * 1.85)
        for idx in range(len(melody)):
            base = idx * per_step
            mf = melody[idx]
            if mf > 0.0:
                for j in range(ring_m):
                    t = j / sr
                    env = min(1.0, t * 40.0) * math.exp(-t * 3.4)
                    val = (math.sin(math.tau * mf * t) * 0.88 + math.sin(math.tau * mf * 2.0 * t) * 0.12) * env * 0.055
                    acc[(base + j) % total] += val
            bf = bass_seq[idx]
            if bf > 0.0:
                for j in range(ring_b):
                    t = j / sr
                    env = min(1.0, t * 14.0) * math.exp(-t * 1.6)
                    val = math.sin(math.tau * bf * t) * env * 0.042
                    acc[(base + j) % total] += val
        buf = array.array("h", [int(max(-32767, min(32767, v * 32767))) for v in acc])
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _build_all(self):
        self.sounds["click"] = self._make_soft_tone(420, 340, 0.032, 0.09, 0.05)
        self.sounds["till"] = self._make_thud(125, 58, 0.09, 0.16)
        self.sounds["plant"] = self._make_soft_tone(270, 410, 0.075, 0.12, 0.08)
        self.sounds["water"] = self._make_water_drop(0.15, 0.14)
        self.sounds["harvest"] = self._make_kalimba_chime([523.25, 659.25], 0.075, 0.14)
        self.sounds["coin"] = self._make_kalimba_chime([659.25, 880.0], 0.07, 0.13)
        self.sounds["mine"] = self._make_kalimba_chime([587.33, 440.0], 0.045, 0.13)
        self.sounds["meow"] = self._make_soft_tone(540, 690, 0.15, 0.12, 0.14)
        self.sounds["sleep"] = self._make_kalimba_chime([261.63, 329.63, 392.0, 523.25], 0.11, 0.13)
        self.sounds["error"] = self._make_soft_tone(205, 155, 0.095, 0.12, 0.04)
        self.bgm_sound = self._make_bgm()
        self.bgm_channel = self.bgm_sound.play(loops=-1)

    def play(self, name):
        if not self.enabled:
            return
        snd = self.sounds.get(name)
        if snd is not None:
            try:
                snd.play()
            except Exception:
                pass

    def toggle_bgm(self):
        self.bgm_muted = not self.bgm_muted
        if self.enabled and self.bgm_channel is not None:
            try:
                self.bgm_channel.set_volume(0.0 if self.bgm_muted else 1.0)
            except Exception:
                pass
        return not self.bgm_muted
