"""Season 1 score, synthesized. One theme (D Bhairav flute motif over tanpura) in several moods.
build(sections, total_sec) -> stereo float array at sfx.SR.
sections: list of (start_sec, end_sec, mood) with mood in
  calm | tension | fight | boss | sad | heroic | sting | silence
"""
import math

import numpy as np
from scipy.signal import lfilter, butter, sosfilt

SR = 48000
rng = np.random.default_rng(42)

# D Bhairav: D Eb F# G A Bb C#
NOTE = {'D2': 73.42, 'Eb2': 77.78, 'F#2': 92.50, 'G2': 98.00, 'A2': 110.0, 'Bb2': 116.54, 'C#3': 138.59,
        'D3': 146.83, 'Eb3': 155.56, 'F#3': 185.0, 'G3': 196.0, 'A3': 220.0, 'Bb3': 233.08, 'C#4': 277.18,
        'D4': 293.66, 'Eb4': 311.13, 'F#4': 369.99, 'G4': 392.0, 'A4': 440.0, 'Bb4': 466.16, 'C#5': 554.37,
        'D5': 587.33, 'Eb5': 622.25, 'F#5': 739.99, 'A1': 55.0, 'D1': 36.71}

# motif in beats: (note, start_beat, length_beats)
MOTIF = [('D4', 0, 1), ('Eb4', 1, .5), ('F#4', 1.5, .5), ('G4', 2, 1), ('A4', 3, 2),
         ('Bb4', 5, .5), ('A4', 5.5, .5), ('G4', 6, 1), ('F#4', 7, .5), ('Eb4', 7.5, .5), ('D4', 8, 3)]
STING = [('D4', 0, .5), ('Eb4', .5, .5), ('D4', 1, 3)]


def _filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)


def t_(sec):
    return np.arange(int(sec * SR)) / SR


# ------------------------------------------------------------------ instruments

def flute(f, dur, amp=.5, vib=True):
    t = t_(dur + .25)
    vb = (1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .3)) if vib else 1
    ph = 2 * np.pi * np.cumsum(f * vb) / SR
    y = np.sin(ph) + .25 * np.sin(2 * ph) + .08 * np.sin(3 * ph)
    breath = _filt(rng.uniform(-1, 1, len(t)), 'bandpass', [f * .9, min(f * 3.5, 9000)]) * .25
    env = np.minimum(1, t / .07) * np.where(t < dur, 1, np.exp(-(t - dur) / .08))
    return (y + breath * (1.2 - .7 * np.minimum(1, t / .2))) * env * amp


def pluck(f, dur=1.2, amp=.5, bright=.5):
    """Karplus-Strong pluck (sitar-ish with a little buzz)."""
    n = int(dur * SR)
    N = max(2, int(SR / f))
    x = np.zeros(n)
    x[:N] = rng.uniform(-1, 1, N)
    d = .996
    a = np.zeros(N + 2); a[0] = 1; a[N] = -d * (1 - bright * .5); a[N + 1] = -d * bright * .5
    y = lfilter([1], a, x)
    y = np.tanh(y * 1.5)            # jawari buzz
    return y / (np.max(np.abs(y)) + 1e-9) * amp


def bass(f, dur, amp=.6):
    t = t_(dur)
    ph = 2 * np.pi * f * t
    y = np.sin(ph) + .5 * np.sin(2 * ph) + .3 * ((ph / np.pi) % 2 - 1)
    y = _filt(y, 'lowpass', 400)
    env = np.minimum(1, t / .01) * np.exp(-t / max(.12, dur * .7))
    return y * env * amp


def dhol_low(amp=.9):
    t = t_(.4)
    y = np.sin(2 * np.pi * (70 + 60 * np.exp(-t / .02)) * t) * np.exp(-t / .16)
    return np.tanh(y * 2) * amp


def dhol_slap(amp=.5):
    t = t_(.15)
    y = _filt(rng.uniform(-1, 1, len(t)), 'bandpass', [900, 5000]) * np.exp(-t / .025)
    y += np.sin(2 * np.pi * 420 * t) * np.exp(-t / .04) * .6
    return y * amp


def taiko(amp=1.0):
    t = t_(1.2)
    y = np.sin(2 * np.pi * (55 + 45 * np.exp(-t / .03)) * t) * np.exp(-t / .35)
    y += _filt(rng.uniform(-1, 1, len(t)), 'lowpass', 600) * np.exp(-t / .05) * .5
    return np.tanh(y * 1.8) * amp


def pad(freqs, dur, amp=.25, vowel=(700, 1150)):
    t = t_(dur)
    y = np.zeros(len(t))
    for f in freqs:
        for det in (-.006, 0, .006):
            ph = 2 * np.pi * f * (1 + det) * t + rng.uniform(0, 6)
            y += ((ph / np.pi) % 2 - 1)
    y = _filt(y, 'bandpass', [vowel[0] * .6, vowel[0] * 1.3]) + .6 * _filt(y, 'bandpass', [vowel[1] * .8, vowel[1] * 1.25])
    env = np.minimum(1, t / .8) * np.minimum(1, (dur - t) / .6)
    return y / (np.max(np.abs(y)) + 1e-9) * env * amp


def brass(f, dur, amp=.4):
    t = t_(dur)
    y = np.zeros(len(t))
    for det in (-.004, .004):
        ph = 2 * np.pi * f * (1 + det) * t
        y += (ph / np.pi) % 2 - 1
    cut = 300 + 900 * np.minimum(1, t / .15)
    y = _filt(y, 'lowpass', 900) * .7 + _filt(y, 'lowpass', 250)
    env = np.minimum(1, t / .05) * np.minimum(1, np.maximum(0, (dur - t)) / .1 + .001)
    return y / (np.max(np.abs(y)) + 1e-9) * env * amp


def tanpura(dur, root='D2'):
    """Pa Sa Sa Sa cycle, long decaying plucks."""
    y = np.zeros(int(dur * SR) + SR * 3)
    cyc = [NOTE['A2'], NOTE['D3'], NOTE['D3'], NOTE['D2']]
    step = .55
    t = 0.0
    i = 0
    while t < dur:
        p = pluck(cyc[i % 4], 2.6, .35, bright=.8)
        a = int(t * SR)
        y[a:a + len(p)] += p
        t += step if i % 4 != 3 else step * 1.8
        i += 1
    return y[:int(dur * SR)]


def place(buf, x, at):
    a = int(at * SR)
    if a >= len(buf):
        return
    x = x[:len(buf) - a]
    buf[a:a + len(x)] += x


# ------------------------------------------------------------------ moods

def mood(kind, dur):
    n = int(dur * SR)
    y = np.zeros(n + SR * 2)
    if kind == 'silence':
        return y[:n]
    if kind in ('calm', 'sad', 'tension', 'heroic', 'boss'):
        place(y, tanpura(dur) * (.5 if kind != 'boss' else .3), 0)
    if kind in ('calm', 'sad'):
        bpm = 72 if kind == 'calm' else 56
        b = 60 / bpm
        place(y, pad([NOTE['D3'], NOTE['A3']], dur, .12 if kind == 'calm' else .18), 0)
        t0 = .6
        while t0 < dur - 1:
            for nm, st, ln in MOTIF:
                if t0 + st * b < dur - .3:
                    place(y, flute(NOTE[nm], ln * b * .95, .32 if kind == 'calm' else .28), t0 + st * b)
            t0 += 12 * b
    if kind == 'tension':
        b = 60 / 100
        k = 0
        while k * b < dur:
            place(y, bass(NOTE['D2'], .35, .55), k * b)
            if k % 4 == 3:
                place(y, dhol_low(.4), k * b)
            k += 1
        place(y, pad([NOTE['D3'], NOTE['Eb3']], dur, .14 * 1.0), 0)
    if kind in ('fight', 'heroic'):
        bpm = 140 if kind == 'fight' else 120
        b = 60 / bpm
        ost = ['D2', 'D2', 'Eb2', 'D2', 'F#2', 'D2', 'G2', 'F#2']
        k = 0
        while k * b / 2 < dur:
            t = k * b / 2
            place(y, bass(NOTE[ost[k % 8]], b / 2 * .9, .5), t)
            if k % 8 in (0, 3, 4):
                place(y, dhol_low(.8), t)
            if k % 2 == 1:
                place(y, dhol_slap(.35 if k % 4 == 1 else .5), t)
            if k % 16 == 0:
                place(y, taiko(.7), t)
            k += 1
        t0 = 0.0
        mel_amp = .3 if kind == 'fight' else .38
        while t0 < dur - .5:
            for nm, st, ln in MOTIF:
                at = t0 + st * b
                if at < dur - .2:
                    if kind == 'fight':
                        place(y, pluck(NOTE[nm] * 2 if nm[-1] == '4' else NOTE[nm], .6, mel_amp), at)
                    else:
                        place(y, flute(NOTE[nm] * 2, ln * b * .95, mel_amp), at)
            t0 += 12 * b
        if kind == 'heroic':
            place(y, pad([NOTE['D3'], NOTE['F#3'], NOTE['A3']], dur, .2), 0)
    if kind == 'boss':
        b = 60 / 80
        k = 0
        while k * b < dur:
            if k % 2 == 0:
                place(y, taiko(1.0), k * b)
            else:
                place(y, dhol_low(.6), k * b)
            k += 1
        line = [('D2', 2), ('Eb2', 1), ('D2', 1), ('C#3', 2), ('D2', 2)]
        t0 = 0.0
        while t0 < dur - .5:
            tt = t0
            for nm, ln in line:
                f = NOTE[nm] if nm != 'C#3' else NOTE['C#3'] / 2
                place(y, brass(f, ln * b * .95, .45), tt)
                tt += ln * b
            t0 = tt
        place(y, pad([NOTE['D3'], NOTE['Eb3'], NOTE['A3']], dur, .2, vowel=(500, 900)), 0)
    if kind == 'sting':
        place(y, taiko(1.0), 0)
        place(y, pad([NOTE['D3'], NOTE['A3'], NOTE['D4']], max(dur, 2.5), .3), 0)
        b = .45
        for nm, st, ln in STING:
            place(y, flute(NOTE[nm] * 2, ln * b, .45), .15 + st * b)
    return y[:n]


def build(sections, total_sec, xfade=.35):
    n = int(total_sec * SR)
    out = np.zeros(n)
    for a, b, kind in sections:
        seg = mood(kind, b - a + xfade)
        L = len(seg)
        env = np.ones(L)
        f = int(xfade * SR)
        env[:f] = np.linspace(0, 1, f)
        env[-f:] = np.minimum(env[-f:], np.linspace(1, 0, f))
        place(out, seg * env, a)
    # gentle stereo width via short delay
    d = int(.012 * SR)
    left = out
    right = np.concatenate([np.zeros(d), out[:-d]])
    st = np.stack([left, right], 1)
    st = _filt(st.T, 'highpass', 30).T
    return st / (np.max(np.abs(st)) + 1e-9)
