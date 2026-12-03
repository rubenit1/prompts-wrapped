"""Original music for the wrapped, generated in code (no samples, no third-party rights).

Soft lo-fi: Fmaj7–Am7–Dm7–Bbmaj7 chords at 92 BPM, bass, arpeggio, kick and hi-hat.
Usage: python3 -I music.py SECONDS out.wav
"""
import sys
import wave

import numpy as np

# Windows consoles default to a legacy code page; keep symbols like ≈ and · from crashing output.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SR = 44100
BPM = 92
BEAT = 60 / BPM
secs = float(sys.argv[1])
out = sys.argv[2]
n = int(secs * SR)
t = np.arange(n) / SR
mix = np.zeros(n)
rng = np.random.default_rng(7)

hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# Chords (MIDI), one 4-beat bar each
CHORDS = [[53, 57, 60, 64], [57, 60, 64, 67], [50, 53, 57, 60], [46, 50, 53, 57]]
BAR = 4 * BEAT


def note(start, dur, freq, amp, kind="pad"):
    a, b = int(start * SR), min(n, int((start + dur) * SR))
    if a >= n:
        return
    tt = np.arange(b - a) / SR
    if kind == "pad":
        w = sum(np.sin(2 * np.pi * freq * k * tt + k) / k ** 1.6 for k in range(1, 5))
        env = np.minimum(1, tt / 0.35) * np.minimum(1, (dur - tt) / 0.5)
    elif kind == "pluck":
        w = np.sin(2 * np.pi * freq * tt) + 0.3 * np.sin(4 * np.pi * freq * tt)
        env = np.exp(-tt * 5) * np.minimum(1, tt / 0.005)
    else:  # bass
        w = np.sin(2 * np.pi * freq * tt) + 0.15 * np.sin(4 * np.pi * freq * tt)
        env = np.minimum(1, tt / 0.02) * np.exp(-tt * 1.2)
    mix[a:b] += amp * w * env


bar = 0
while bar * BAR < secs:
    ch = CHORDS[bar % 4]
    s = bar * BAR
    for m in ch:
        note(s, BAR + 0.1, hz(m + 12), 0.05)
    note(s, BAR, hz(ch[0] - 12), 0.22, "bass")
    note(s + 2.5 * BEAT, 1.5 * BEAT, hz(ch[0] - 12), 0.14, "bass")
    for k in range(8):  # eighth-note arpeggio
        m = ch[[0, 2, 1, 3, 2, 1, 3, 2][k]] + 24
        note(s + k * BEAT / 2, BEAT / 2, hz(m), 0.06 if k % 2 else 0.09, "pluck")
    bar += 1

# Drums: kick on 1 and 3 (and the "and" of 3), swung eighth-note hi-hat
beat = 0
while beat * BEAT < secs:
    s = beat * BEAT
    if beat % 2 == 0 or beat % 4 == 2:
        a = int(s * SR); L = min(n - a, int(0.35 * SR))
        tt = np.arange(L) / SR
        mix[a:a + L] += 0.5 * np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
    if beat % 4 in (1, 3):  # soft rim-like hit
        a = int(s * SR); L = min(n - a, int(0.12 * SR))
        mix[a:a + L] += 0.12 * rng.standard_normal(L) * np.exp(-np.arange(L) / SR * 35)
    for off in (0, 0.58):
        a = int((s + off * BEAT) * SR); L = min(n - a, int(0.05 * SR))
        if L > 0:
            mix[a:a + L] += 0.05 * rng.standard_normal(L) * np.exp(-np.arange(L) / SR * 90)
    beat += 1

# Soft vinyl noise, fade in and out, normalized
mix += 0.004 * rng.standard_normal(n)
fade = np.minimum(1, t / 1.5) * np.minimum(1, (secs - t) / 3.0)
mix *= fade
mix = np.tanh(mix * 1.2)
mix /= np.max(np.abs(mix)) / 0.8
stereo = np.stack([mix, np.roll(mix, int(0.012 * SR))], axis=1)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((stereo * 32767).astype(np.int16).tobytes())
print("done:", out, f"{secs:.1f}s")
