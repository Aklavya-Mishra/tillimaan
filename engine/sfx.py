"""Procedural SFX for stick fights (numpy). All sounds are synthesized here, so
there are no licensing issues. mix(events, frames, fps, path) writes a wav."""
import math

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
_rng = np.random.default_rng(7)


def _t(sec):
    return np.arange(int(sec * SR)) / SR


def noise(sec):
    return _rng.uniform(-1, 1, int(sec * SR))


def filt(x, kind, f):
    sos = butter(4, f, kind, fs=SR, output='sos')
    return sosfilt(sos, x)


def svf_bp(x, fc, q=1.2):
    """Bandpass with time-varying cutoff (array fc)."""
    out = np.zeros_like(x)
    low = band = 0.0
    damp = 1.0 / q
    for i in range(len(x)):
        f = 2 * math.sin(math.pi * min(fc[i], SR / 6) / SR)
        high = x[i] - low - damp * band
        band += f * high
        low += f * band
        out[i] = band
    return out


def adsr(n, a=.005, d=.3, shape=1.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d) ** shape
    return e


def norm(x, peak=1.0):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak


# ------------------------------------------------------------------ sounds

def whoosh(dur=.32, f0=250, f1=2200, amp=.8, q=1.6):
    n = int(dur * SR)
    x = noise(dur)
    u = np.linspace(0, 1, n)
    fc = f0 * (f1 / f0) ** (u ** .7)
    y = svf_bp(x, fc, q)
    env = np.sin(np.pi * np.clip(u ** .55, 0, 1)) ** 2
    return norm(y * env, amp)


def clang(f=520, dur=1.6, amp=1.0, bright=1.0):
    t = _t(dur)
    ratios = [1, 1.004, 2.32, 2.76, 3.87, 5.43, 7.1, 9.03]
    amps = [1, .8, .7, .45, .5, .35, .25 * bright, .2 * bright]
    decs = [.9, .85, .55, .5, .35, .25, .18, .12]
    y = sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t / d) for r, a, d in zip(ratios, amps, decs))
    tr = filt(noise(.05), 'highpass', 2500) * adsr(int(.05 * SR), .001, .012)
    y[:len(tr)] += tr * 2.5
    y = np.tanh(y * 1.6)
    return norm(y, amp)


def swordhit(f=520, amp=1.0, dur=.55):
    """Blade-on-blade clash: sharp bright transient, short metallic body, low thunk and a quick scrape.
    No long bell ring. f only varies the timbre between hits."""
    t = _t(dur)
    r = np.random.default_rng(int(f * 13))
    base = 900 + (f % 300) * 2.2
    body = sum(a * np.sin(2 * np.pi * base * m * (1 + r.uniform(-.02, .02)) * t + r.uniform(0, 6)) * np.exp(-t / d)
               for m, a, d in ((1.0, 1.0, .09), (1.47, .7, .07), (2.09, .5, .05), (2.76, .35, .035)))
    hit = filt(noise(dur), 'bandpass', [1200, 6500]) * np.exp(-t / .006)
    scr = filt(noise(dur), 'bandpass', [1800, 4500]) * np.exp(-t / .07) * (0.6 + .4 * np.sin(2 * np.pi * 60 * t))
    thunk = np.sin(2 * np.pi * 170 * t) * np.exp(-t / .035)
    y = body * .55 + hit * 1.3 + scr * .35 + thunk * .7
    y = filt(y, 'lowpass', 7500)
    return norm(np.tanh(y * 1.4), amp)


def shing(dur=1.2, amp=.7):
    t = _t(dur)
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
            for f, a, d in ((1900, 1, .28), (2650, .6, .2), (3400, .35, .14)))
    nz = filt(noise(dur), 'bandpass', [2500, 6000]) * np.exp(-t / .07)
    up = np.minimum(1, t / .03)
    return norm(filt((y * .5 + nz), 'lowpass', 7000) * up, amp)


def thud(dur=.45, f0=150, f1=42, amp=1.0):
    t = _t(dur)
    f = f1 + (f0 - f1) * np.exp(-t / .05)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / .14)
    cl = filt(noise(dur), 'lowpass', 900) * np.exp(-t / .02)
    return norm(np.tanh((y + cl * .6) * 2.2), amp)


def boom(dur=2.6, amp=1.0, f0=95, f1=38):
    t = _t(dur)
    f = f1 + (f0 - f1) * np.exp(-t / .12)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / .7)
    nz = filt(noise(dur), 'lowpass', 300) * np.exp(-t / .5)
    cr = filt(noise(dur), 'bandpass', [800, 5000]) * np.exp(-t / .03)
    return norm(np.tanh((y * 1.3 + nz * .8 + cr * .4) * 1.8), amp)


def crunch(dur=.7, amp=.6, n=40):
    y = np.zeros(int(dur * SR))
    for _ in range(n):
        p = int(_rng.uniform(0, .6) ** 1.8 * len(y) * .9)
        ln = int(_rng.uniform(.004, .02) * SR)
        c = _rng.uniform(-1, 1, ln) * np.exp(-np.arange(ln) / (ln / 4)) * _rng.uniform(.2, 1)
        y[p:p + ln] += c[:len(y) - p]
    return norm(filt(y, 'bandpass', [600, 6000]), amp)


def scrape(dur=.45, amp=.6):
    t = _t(dur)
    nz = filt(noise(dur), 'bandpass', [1800, 7000])
    am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * t + 3 * np.sin(2 * np.pi * 3 * t)))
    tone = np.sin(2 * np.pi * (2100 + 300 * np.sin(2 * np.pi * 7 * t)) * t) * .5
    env = np.minimum(1, t / .03) * np.minimum(1, (dur - t) / .1)
    return norm((nz * am + tone) * env, amp)


def skid(dur=.45, amp=.5):
    t = _t(dur)
    y = filt(noise(dur), 'bandpass', [250, 2200]) * (np.exp(-t / .18)) * (0.7 + .3 * np.sin(2 * np.pi * 31 * t))
    return norm(y, amp)


def step(amp=.35):
    t = _t(.12)
    y = np.sin(2 * np.pi * 85 * t) * np.exp(-t / .03) + filt(noise(.12), 'lowpass', 1800) * np.exp(-t / .012) * .8
    return norm(y, amp)


def splat(dur=.6, amp=.8):
    t = _t(dur)
    nz = filt(noise(dur), 'bandpass', [250, 2200])
    am = np.clip(np.sin(2 * np.pi * (38 + 25 * _rng.uniform()) * t + 4 * np.sin(2 * np.pi * 9 * t)), 0, 1) ** 2
    y = nz * am * np.exp(-t / .18) + np.sin(2 * np.pi * 70 * t) * np.exp(-t / .07) * .7
    return norm(np.tanh(y * 2), amp)


def drips(dur=1.2, amp=.3, n=14):
    y = np.zeros(int(dur * SR))
    for _ in range(n):
        p = int(_rng.uniform(0, 1) * len(y) * .85)
        f = _rng.uniform(900, 2200)
        tt = _t(.05)
        c = np.sin(2 * np.pi * f * tt * (1 + tt * 8)) * np.exp(-tt / .012) * _rng.uniform(.3, 1)
        y[p:p + len(c)] += c[:len(y) - p]
    return norm(y, amp)


def riser(dur=1.7, amp=.55):
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    y = svf_bp(noise(dur), 200 * (25 ** u), 2.5) * u ** 2
    ph = 2 * np.pi * np.cumsum(70 * (5 ** u)) / SR
    y += np.sin(ph) * .35 * u ** 1.5 + np.sin(ph * 1.5) * .15 * u ** 2
    return norm(y, amp)


def ring(dur=2.5, amp=.15, f=1900):
    t = _t(dur)
    return norm(np.sin(2 * np.pi * f * t) * np.exp(-t / 1.1) * np.minimum(1, t / .05), amp)


def drone(dur=2.0, amp=.35):
    t = _t(dur)
    y = sum(np.sin(2 * np.pi * f * t + i) / (i + 1) for i, f in enumerate((55, 82.4, 110, 164.8)))
    y *= (0.8 + .2 * np.sin(2 * np.pi * .7 * t))
    env = np.minimum(1, t / .6)
    return norm(filt(y, 'lowpass', 400) * env, amp)


def heartbeat(amp=.7):
    a = thud(.3, 90, 40, 1)
    b = thud(.3, 80, 38, .7)
    y = np.zeros(int(.6 * SR))
    y[:len(a)] += a
    o = int(.2 * SR)
    y[o:o + len(b)] += b[:len(y) - o]
    return norm(y, amp)


def wind(dur=10.0, amp=.12):
    t = _t(dur)
    y = filt(noise(dur), 'bandpass', [150, 900]) * (0.6 + .4 * np.sin(2 * np.pi * .23 * t) * np.sin(2 * np.pi * .11 * t + 1))
    return norm(y, amp)


def taiko(amp=.9):
    t = _t(1.2)
    y = np.sin(2 * np.pi * (62 + 40 * np.exp(-t / .03)) * t) * np.exp(-t / .3)
    y += filt(noise(1.2), 'lowpass', 500) * np.exp(-t / .06) * .6
    return norm(np.tanh(y * 1.8), amp)


SOUNDS = dict(whoosh=whoosh, clang=clang, swordhit=swordhit, shing=shing, thud=thud, boom=boom, crunch=crunch,
              scrape=scrape, skid=skid, step=step, splat=splat, drips=drips, riser=riser,
              ring=ring, drone=drone, heartbeat=heartbeat, wind=wind, taiko=taiko)


def reverb_ir(sec=2.2, decay=.55):
    t = _t(sec)
    ir = noise(sec) * np.exp(-t / decay)
    ir = filt(ir, 'lowpass', 5000)
    return ir / np.sqrt(np.sum(ir ** 2))


def mix(events, frames, fps, path, tail=1.0, music=None, music_gain=.42):
    """events: (frame, name, kwargs) - kwargs may hold gain, pan (-1..1), verb (0..1)."""
    n = int((frames / fps + tail) * SR)
    dry = np.zeros((n, 2))
    send = np.zeros(n)
    for fr, name, kw in events:
        kw = dict(kw)
        gain = kw.pop('gain', 1.0)
        pan = kw.pop('pan', 0.0)
        verb = kw.pop('verb', .25)
        x = SOUNDS[name](**kw) * gain
        p = int(fr / fps * SR)
        if p >= n:
            continue
        x = x[:n - p]
        lg, rg = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
        dry[p:p + len(x), 0] += x * lg * 1.414
        dry[p:p + len(x), 1] += x * rg * 1.414
        send[p:p + len(x)] += x * verb
    wet = fftconvolve(send, reverb_ir())[:n] * .5
    out = dry + wet[:, None]
    out = out / (np.max(np.abs(out)) + 1e-9)
    if music is not None:
        m = np.zeros((n, 2))
        L = min(n, len(music))
        m[:L] = music[:L]
        # duck the score under loud hits
        env = np.abs(out).max(1)
        k = int(.05 * SR)
        env = np.convolve(env, np.ones(k) / k, 'same')
        duck = 1 - .55 * np.clip(env * 2.2, 0, 1)
        out = out + m * music_gain * duck[:, None]
        out = out / (np.max(np.abs(out)) + 1e-9)
    out = np.tanh(out * 1.25) / np.tanh(1.25)
    out *= .89
    # fade tail
    fl = int(.3 * SR)
    out[-fl:] *= np.linspace(1, 0, fl)[:, None]
    wavfile.write(path, SR, (out * 32767).astype(np.int16))


# ---------------------------------------------------------------- recorded CC0 samples (OpenGameArt)
# sword_clash.* + sword.* by StarNinjas (CC0), swishes by artisticdude (CC0)
import glob as _glob
import os as _os
from scipy.io import wavfile as _wf
from scipy.signal import resample as _resample, butter as _butter, sosfilt as _sosfilt

_SDIR = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'sfx_samples')
_BANK = {}
_srng = np.random.default_rng(7)


def _load(kind):
    if kind not in _BANK:
        xs = []
        for p in sorted(_glob.glob(_os.path.join(_SDIR, kind, '*.wav'))):
            sr, x = _wf.read(p)
            x = x.astype(float) / 32768.0
            if x.ndim > 1:
                x = x.mean(1)
            xs.append(x / (np.max(np.abs(x)) + 1e-9))
        _BANK[kind] = xs
    return _BANK[kind]


def _sample(kind, maxlen=.6, pitch=1.0, lp=None, fade=.12):
    bank = _load(kind)
    if not bank:
        return None
    x = bank[_srng.integers(len(bank))]
    p = pitch * _srng.uniform(.92, 1.08)
    x = _resample(x, max(16, int(len(x) / p)))
    x = x[:int(maxlen * SR)].copy()
    fl = min(len(x), int(fade * SR))
    x[-fl:] *= np.linspace(1, 0, fl)
    if lp:
        x = _sosfilt(_butter(2, lp, 'lowpass', fs=SR, output='sos'), x)
    return x


_synth_hit, _synth_whoosh, _synth_shing = SOUNDS['swordhit'], SOUNDS['whoosh'], SOUNDS['shing']


def _rec_swordhit(f=520, amp=1.0, dur=.55):
    s = _sample('clash', maxlen=.5, pitch=(f / 540) ** .25, lp=9000, fade=.18)
    body = _synth_hit(f=f, amp=amp, dur=dur) * .35
    if s is None:
        return body / .35
    out = np.zeros(max(len(s), len(body)))
    out[:len(s)] += s * amp
    out[:len(body)] += body
    return out


def _rec_whoosh(dur=.3, f0=400, f1=2500, amp=1.0, **kw):
    syn = _synth_whoosh(dur=dur, f0=f0, f1=f1, amp=amp, **kw)
    if dur > .35 or f1 < f0:
        return syn
    s = _sample('swish', maxlen=.25, pitch=1.0, fade=.05)
    if s is None:
        return syn
    out = np.zeros(max(len(s), len(syn)))
    out[:len(s)] += s * amp * .9
    out[:len(syn)] += syn * .35
    return out


def _rec_shing(dur=.6, amp=1.0, **kw):
    s = _sample('attack', maxlen=min(.7, dur + .15), lp=10000, fade=.15)
    if s is None:
        return _synth_shing(dur=dur, amp=amp, **kw)
    return s * amp


SOUNDS['swordhit'] = _rec_swordhit
SOUNDS['whoosh'] = _rec_whoosh
SOUNDS['shing'] = _rec_shing
