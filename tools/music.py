#!/usr/bin/env python3
"""מוזיקת רקע מקורית (ללא זכויות יוצרים) לסרטוני הדירות – מולחנת בקוד.

python3 tools/music.py <out.wav> [seconds] [style]
style: pop (קליל ושמח), house (מודרני, קצבי), warm (רגוע וחם), luxury (יוקרתי, לפנטהאוז/בית)
"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
NOTE = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
def hz(name, octave): return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)

STYLES = {
    # bpm, chords (root, minor?), drums
    "pop":    dict(bpm=118, chords=[("C", 0), ("G", 0), ("A", 1), ("F", 0)], four=True, arp=True, bright=1.0),
    "house":  dict(bpm=122, chords=[("A", 1), ("F", 0), ("C", 0), ("G", 0)], four=True, arp=True, bright=0.8),
    "warm":   dict(bpm=96,  chords=[("F", 0), ("C", 0), ("D", 1), ("A#", 0)], four=False, arp=True, bright=0.6),
    "luxury": dict(bpm=90,  chords=[("D", 1), ("A#", 0), ("F", 0), ("C", 0)], four=False, arp=False, bright=0.5),
}

def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)

def lp(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)

def chord_notes(root, minor, octave=4):
    r = NOTE[root] + 12 * (octave + 1)
    return [440 * 2 ** ((m - 69) / 12) for m in (r, r + (3 if minor else 4), r + 7, r + 12)]

def make(seconds=15.0, style="pop", seed=0):
    s = STYLES[style]; rng = np.random.default_rng(seed)
    beat = 60 / s["bpm"]; bar = 4 * beat; n = int(seconds * SR)
    L = np.zeros(n); R = np.zeros(n)
    def add(sig, start, pan=0.0, gain=1.0):
        i = int(start * SR)
        if i >= n: return
        sig = sig[: n - i] * gain
        L[i:i + len(sig)] += sig * (1 - max(pan, 0)); R[i:i + len(sig)] += sig * (1 + min(pan, 0))
    nbars = int(np.ceil(seconds / bar))
    for b in range(nbars):
        root, minor = s["chords"][b % len(s["chords"])]
        notes = chord_notes(root, minor); t0 = b * bar
        # פד – אקורד רך
        m = int(bar * SR); t = np.arange(m) / SR
        pad = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t) for f in notes[:3])
        pad *= np.minimum(1, t / 0.25) * np.minimum(1, (bar - t) / 0.2)
        add(lp(pad, 1800 * s["bright"] + 600) * 0.05, t0)
        # בס – שמיניות
        bf = hz(root, 2)
        for k in range(8):
            mm = int(beat / 2 * SR); tt = np.arange(mm) / SR
            sig = np.sin(2 * np.pi * bf * tt) + 0.3 * np.sin(4 * np.pi * bf * tt)
            add(sig * env(mm, 0.004, 0.18) * (1 if k % 2 == 0 else 0.7), t0 + k * beat / 2, gain=0.16)
        # ארפג׳יו – פליק
        if s["arp"]:
            seq = [0, 1, 2, 3, 2, 1, 2, 3] if b % 2 == 0 else [0, 2, 1, 3, 2, 3, 1, 2]
            for k, idx in enumerate(seq):
                f = notes[idx] * 2; mm = int(0.35 * SR); tt = np.arange(mm) / SR
                sig = sum(np.sin(2 * np.pi * f * h * tt) / h for h in (1, 2, 3))
                add(lp(sig * env(mm, 0.002, 0.12), 5000 * s["bright"] + 1500), t0 + k * beat / 2,
                    pan=0.35 if k % 2 else -0.35, gain=0.06)
        # תופים
        for k in range(4):
            tb = t0 + k * beat
            if s["four"] or k in (0, 2):     # קיק
                mm = int(0.35 * SR); tt = np.arange(mm) / SR
                fr = 50 + 90 * np.exp(-tt * 30)
                add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 9), tb, gain=0.55)
            if k in (1, 3):                  # קלאפ
                mm = int(0.18 * SR)
                nz = sosfilt(butter(2, [900, 3500], "band", fs=SR, output="sos"), rng.standard_normal(mm))
                add(nz * env(mm, 0.001, 0.05), tb, gain=0.22)
            mm = int(0.06 * SR)              # היי-האט על האוף-ביט
            add(hp(rng.standard_normal(mm), 7000) * env(mm, 0.001, 0.02), tb + beat / 2, pan=0.2, gain=0.09)
    st = np.stack([L, R], 1)
    t = np.arange(n) / SR
    st *= np.minimum(1, t / 0.15)[:, None] * np.minimum(1, (seconds - t) / 1.5)[:, None]   # פייד אין/אאוט
    st = np.tanh(st * 1.4) ; st *= 0.85 / (np.abs(st).max() + 1e-9)
    return st

def write(path, seconds=15.0, style="pop", seed=0):
    st = make(seconds, style, seed)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    write(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 15.0, sys.argv[3] if len(sys.argv) > 3 else "pop")
