"""Fight 02: ~40s showcase. Purple vs three black swordsmen.
All timing is in STORY frames (30/s); slo-mo windows stretch them in the output.
Usage: python fight02.py sheet [output frames...] | audio | video
"""
import math
import os
import sys

from engine import *
from poses import P, HIP
import sfx

FIG = os.environ.get('FIG', 'matte')
STYLE['figure'] = FIG
PURPLE = col('#8a3fa0') if FIG == 'shiny' else col('#7b4c90')
BLACK = col('#161616') if FIG == 'shiny' else col('#222224')
R, Lf = 1, -1

sc = Scene(0)
pu = sc.add(Character('purple', PURPLE, P))
e1 = sc.add(Character('e1', BLACK, P))
e2 = sc.add(Character('e2', BLACK, P))
e3 = sc.add(Character('e3', BLACK, P))
for ch in (pu, e1, e2, e3):
    ch.trails, ch.ghosts, ch.tremble = [], [], []


def k(ch, f, pose, x, y=None, face=1, ease='io', **o):
    if y is None:
        y = HIP.get(pose, .8)
    ch.key(f, pose, x, y, face, ease, **o)


def run(ch, f0, f1, x0, x1, face, step=4, y=.80):
    fs = list(range(f0, f1 + 1, step))
    for i, f in enumerate(fs):
        u = (f - f0) / max(1, f1 - f0)
        k(ch, f, 'run_a' if i % 2 == 0 else 'run_b', lerp(x0, x1, u), y, face, 'lin')
        if i % 2 == 0:
            sc.sfx(f, 'step', gain=.35)


def seg_hit(a0, a1, b0, b1):
    d1 = (a1[0] - a0[0], a1[1] - a0[1]); d2 = (b1[0] - b0[0], b1[1] - b0[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) > 1e-9:
        t = ((b0[0] - a0[0]) * d2[1] - (b0[1] - a0[1]) * d2[0]) / den
        s = ((b0[0] - a0[0]) * d1[1] - (b0[1] - a0[1]) * d1[0]) / den
        if 0 <= t <= 1 and 0 <= s <= 1:
            return (a0[0] + d1[0] * t, a0[1] + d1[1] * t)
    # closest pair of blade points
    best = None
    for i in range(11):
        p = lerp2(a0, a1, i / 10)
        for j in range(11):
            q = lerp2(b0, b1, j / 10)
            d = math.hypot(p[0] - q[0], p[1] - q[1])
            if best is None or d < best[0]:
                best = (d, lerp2(p, q, .5))
    return best[1]


def clash_point(a, b, f):
    _, a0, a1 = a.blade(a.joints(f))
    _, b0, b1 = b.blade(b.joints(f))
    return seg_hit(a0, a1, b0, b1)


def clash(f, a, b, big=False, slow=False, freq=540):
    p = clash_point(a, b, f)
    sc.add_fx(Sparks(f, p, n=26 if big else 16, dur=10 if big else 7, seed=int(f * 7), scale=1.3 if big else 1.0))
    sc.add_fx(Flash(f, 2 if big else 1, 'invert'))
    if big:
        sc.add_fx(Flash(f + 2, 10, 'radial', center=p, strength=.9))
        sc.add_fx(Ring(f, p, dur=9, r1=1.5, flat=1.0))
    sc.shake(f, 10 if big else 7, 40 if big else 24)
    sc.sfx(f, 'swordhit', f=freq * (.7 if slow else 1), gain=1.0 if big else .85, verb=.3 if slow else .18)
    if big:
        sc.sfx(f, 'boom', gain=.7, verb=.35)
    return p


def impact(f, pos, big=False):
    sc.add_fx(Ring(f, pos, dur=8, r1=1.0 if big else .7, flat=1.0))
    sc.add_fx(Flash(f, 2, 'invert'))
    if big:
        sc.add_fx(Flash(f + 2, 8, 'radial', center=pos, strength=.75))
    sc.shake(f, 12, 44 if big else 30)
    sc.sfx(f, 'thud', f0=180, gain=1.0)
    sc.sfx(f, 'boom', gain=.75 if big else .5, verb=.3)


def swing_sfx(f, slow=False, gain=.75):
    if slow:
        sc.sfx(f, 'whoosh', dur=1.1, f0=120, f1=700, gain=gain, verb=.4)
    else:
        sc.sfx(f, 'whoosh', dur=.2, f0=500, f1=2800, gain=gain)


ATTACKS = [('windup_h', 'slash_h', 'parry_low'), ('rise_slash_w', 'rise_slash', 'parry_mid'),
           ('windup_h', 'overhead_mid', 'parry_high')]


def exchange(f0, a, b, xa, xb, beats, gap=8, start=0, freqs=(520, 600, 470, 640)):
    """Alternating attacks between a (at xa) and b (at xb). Returns end frame and final x positions."""
    f = f0
    for i in range(beats):
        att, dfn = (a, b) if i % 2 == 0 else (b, a)
        xatt, xdef = (xa, xb) if att is a else (xb, xa)
        fa = 1 if xatt < xdef else -1
        wind, strike, parry = ATTACKS[(i + start) % len(ATTACKS)]
        step = .18 * fa
        k(att, f + 2, wind, xatt, face=fa, ease='snap')
        k(att, f + 5, strike, xatt + step, face=fa, ease='snap')
        k(dfn, f + 4, parry, xdef, face=-fa, ease='snap')
        k(dfn, f + 7, parry, xdef + step * .6, face=-fa, ease='out')
        att.trails.append((f + 2, f + 5))
        swing_sfx(f + 2)
        clash(f + 5, att, dfn, freq=freqs[i % len(freqs)])
        if att is a:
            xa += step; xb += step * .6
        else:
            xb += step; xa += step * .6
        f += gap
    return f, xa, xb


def bed(f0, f1, beat=15, gain=.4):
    for f in range(f0, f1, beat):
        sc.sfx(f, 'taiko', gain=gain, verb=.25)


# =====================================================================================
# ACT 1  RUN (dark, tilted band)
sc.theme(0, 'dark')
for ch, x in ((e1, 1.4), (e2, 2.6), (e3, 3.8)):
    k(ch, 0, 'bow', x, face=Lf)
run(pu, 0, 44, -40, -31.5, R, step=4)
k(pu, 48, 'crouch', -30.9, face=R, ease='out')
k(pu, 52, 'leap', -29.8, 1.5, face=R, ease='out')
k(pu, 60, 'dash', -27.5, 2.8, face=R, ease='lin')
sc.camkey(0, -39.2, 1.25, 330, -20)
sc.camkey(48, -30.6, 1.2, 330, -20, 'lin')
sc.camkey(60, -29.6, 1.6, 330, -20, 'out')
sc.add_fx(Mask(0, 62, size=720, kind='h', angle=-20))
sc.add_fx(SpeedLines(0, 62, angle=-20, n=26, color='#9a9a9a', alpha=.35, band=(.33, .67)))
for f in range(4, 46, 8):
    sc.add_fx(Dust(f, (lerp(-40, -31.5, f / 44) - .2, 0), vx=-1.5, n=3, dur=12, seed=f, size=.6, color='#5a5a5a'))
sc.sfx(48, 'skid', dur=.2, gain=.4)
sc.sfx(50, 'whoosh', dur=.45, f0=200, f1=1500, gain=.8)
bed(0, 60, beat=8, gain=.85)
sc.sfx(0, 'boom', gain=1.0, verb=.4)
sc.sfx(0, 'whoosh', dur=.6, f0=150, f1=3000, gain=.9)
sc.sfx(30, 'riser', dur=1.0, gain=.7)

# ACT 2  DROP into the arena (light, vertical band)
sc.theme(60, 'light')
k(pu, 60.001, 'leap', -2.0, 7.5, face=R, ease='step')
k(pu, 71, 'leap', -2.0, 1.3, face=R, ease='in')
k(pu, 73, 'land', -2.0, face=R, ease='snap')
k(pu, 86, 'land', -2.0, face=R)
k(pu, 98, 'guard', -2.0, face=R, ease='io')
sc.cut(60, -2.0, 6.2, 340, 0)
sc.camkey(71, -2.0, 1.6, 340, 0, 'in')
sc.camkey(84, -2.0, 1.3, 380, 0, 'out')
sc.add_fx(Mask(60, 26, size=560, kind='v'))
sc.add_fx(SpeedLines(60, 12, angle=90, n=22, alpha=.3))
sc.sfx(60, 'whoosh', dur=.4, f0=1800, f1=250, gain=.8)
sc.add_fx(Ring(73, (-2.0, .02), dur=10, r1=1.8, flat=.15))
sc.add_fx(Dust(73, (-2.3, 0), vx=-2.2, n=8, dur=22, seed=73))
sc.add_fx(Dust(73, (-1.7, 0), vx=2.2, n=8, dur=22, seed=74))
sc.add_fx(Debris(73, (-2.0, .05), n=14, seed=75, spread=.8))
sc.add_fx(Flash(73, 2, 'invert'))
sc.shake(73, 14, 50)
sc.sfx(73, 'boom', gain=1.0, verb=.4)
sc.sfx(73, 'crunch', gain=.6)
sc.slowmo(76, 77, 1 / 55)
sc.add_fx(Text(76, 1, 'TILLIMAAN', y=H * .70, size=150, color='#ffffff', fade=.12))
sc.add_fx(Text(76.1, .9, 'THE MATCHSTICK BLADE', y=H * .70 + 70, size=48, color='#d9a521', fade=.12))
sc.add_fx(Flash(76, 1, 'radial', center=(-2.0, .8), strength=.8))
sc.sfx(76, 'taiko', gain=1.0, verb=.6)
sc.sfx(76, 'boom', gain=1.0, verb=.6)
sc.sfx(76, 'shing', dur=1.2, gain=.4, verb=.5)

# ACT 3  ESTABLISH: three bowed enemies (cinemascope band closes in)
sc.add_fx(Mask(86, 60, size=980, kind='h', anim=10, size0=1920))
sc.cut(86, .8, 1.35, 165, 0)
sc.camkey(132, .9, 1.35, 190, 0, 'io')
sc.sfx(86, 'drone', dur=2.0, gain=.5, verb=.2)
for i, (ch, x, f) in enumerate(((e1, 1.4, 104), (e2, 2.6, 110), (e3, 3.8, 116))):
    k(ch, f - 2, 'bow', x, face=Lf)
    k(ch, f, 'stand', x, face=Lf, ease='snap', sw=-80)
    sc.sfx(f, 'thud', f0=90, gain=.45, verb=.3)
for ch, x in ((e1, 1.4), (e2, 2.6), (e3, 3.8)):
    k(ch, 122, 'stand', x, face=Lf, sw=-80)
    k(ch, 127, 'guard', x, face=Lf, ease='snap')
sc.sfx(127, 'shing', dur=.8, gain=.55, verb=.3)
sc.cut(132, 1.25, 1.45, 560, -6)
k(e1, 134, 'guard', 1.4, face=Lf)
k(e1, 140, 'crouch', 1.4, face=Lf, ease='io')

# ACT 4  E1 DASH SLASH, purple ducks (slo-mo), kick
k(e1, 142, 'windup_h', .7, .85, face=Lf, ease='snap')
k(e1, 146, 'slash_h', -1.5, .85, face=Lf, ease='lin')
k(e1, 150, 'slash_h_end', -3.7, face=Lf, ease='out')
e1.trails.append((142, 150))
e1.ghosts.append((141, 149))
k(pu, 140, 'guard', -2.0, face=R)
k(pu, 144, 'land', -2.0, face=R, ease='snap')
k(pu, 150, 'land', -2.0, face=R)
sc.slowmo(143.5, 148, .15)
sc.cut(141, -1.9, .95, 520, 7)
sc.camkey(149, -2.1, .95, 600, 9, 'io')
sc.add_fx(SpeedLines(141, 9, angle=7, n=20, alpha=.25))
swing_sfx(142)
sc.sfx(144, 'whoosh', dur=1.1, f0=110, f1=520, gain=.9, verb=.4)
sc.sfx(144, 'heartbeat', gain=.6)
# counter
k(pu, 151, 'guard', -2.0, face=Lf, ease='snap')
k(e1, 152, 'guard', -3.6, face=Lf)
k(e1, 153, 'guard', -3.6, face=R, ease='step')
k(pu, 153, 'chamber', -2.25, face=Lf, ease='snap')
k(pu, 156, 'kick', -2.55, face=Lf, ease='snap')
k(pu, 162, 'kick', -2.55, face=Lf)
k(pu, 170, 'guard', -2.5, face=Lf)
impact(156, (-3.45, .86), big=True)
k(e1, 156, 'guard', -3.62, face=R)
k(e1, 159, 'hit_fly', -4.5, 1.25, face=R, ease='snap')
k(e1, 165, 'hit_fly', -5.5, .9, face=R, ease='in')
k(e1, 168, 'lie', -5.9, face=R, ease='out')
k(e1, 180, 'lie', -6.8, face=R, ease='out')
sc.add_fx(SpeedLines(157, 12, angle=0, n=24, alpha=.35))
sc.add_fx(Dust(168, (-6.0, 0), vx=-2.0, n=10, dur=22, seed=168))
sc.sfx(159, 'whoosh', dur=.4, f0=250, f1=900, gain=.6)
sc.sfx(168, 'thud', f0=120, gain=.8)
sc.sfx(168, 'skid', dur=.5, gain=.7)
sc.cut(153, -3.0, 1.15, 380, -5)
sc.camkey(160, -4.6, 1.05, 320, -3, 'out')
sc.camkey(180, -5.6, .95, 320, -2, 'io')

# ACT 5  DUO ATTACK: alternating exchange, then spin knocks both back
sc.cut(182, -.9, 1.25, 280, 4)
k(pu, 182, 'guard', -2.5, face=Lf)
k(pu, 184, 'guard', -2.5, face=R, ease='step')
run(e2, 184, 196, 2.6, -1.05, Lf, step=4)
run(e3, 188, 204, 3.8, .4, Lf, step=4)
k(e2, 198, 'guard', -1.05, face=Lf, ease='out')
k(e3, 206, 'guard', .5, face=Lf, ease='out')
bed(182, 300, beat=15, gain=.4)
# P vs E2 exchange
fe, xp, x2 = exchange(198, e2, pu, -1.05, -2.5, beats=7, gap=8)
# E3 joins: thrust from behind E2's line
k(e3, fe - 4, 'guard', -.4, face=Lf)
k(e3, fe + 2, 'windup_h', -.55, face=Lf, ease='snap')
k(e3, fe + 6, 'slash_h', -1.0, face=Lf, ease='snap')
e3.trails.append((fe + 2, fe + 6))
k(e2, fe + 1, 'guard', x2 + .35, face=Lf, ease='out')
k(pu, fe + 5, 'parry_low', xp, face=R, ease='snap')
k(pu, fe + 8, 'parry_low', xp - .08, face=R, ease='out')
swing_sfx(fe + 2)
clash(fe + 6, e3, pu, big=True, freq=480)
# spin attack hits both back
fs = fe + 10
for i, nm in enumerate(('spin0', 'spin1', 'spin2', 'spin3', 'spin4')):
    k(pu, fs + i * 2, nm, xp + .1, face=R, ease='lin' if i else 'snap')
pu.trails.append((fs, fs + 8))
swing_sfx(fs, gain=.9)
sc.sfx(fs + 4, 'whoosh', dur=.25, f0=400, f1=2400, gain=.8)
k(e2, fs + 4, 'guard', x2 + .35, face=Lf)
k(e3, fs + 4, 'slash_h_end', -1.0, face=Lf)
k(e2, fs + 7, 'hit_fly', x2 + 1.2, 1.1, face=Lf, ease='snap')
k(e3, fs + 7, 'hit_fly', .2, 1.2, face=Lf, ease='snap')
k(e2, fs + 13, 'land_skid', x2 + 2.2, face=Lf, ease='out')
k(e3, fs + 13, 'land_skid', 1.3, face=Lf, ease='out')
k(e2, fs + 20, 'land_skid', x2 + 2.6, face=Lf, ease='out')
k(e3, fs + 20, 'land_skid', 1.7, face=Lf, ease='out')
impact(fs + 6, (xp + .9, 1.0), big=True)
sc.add_fx(Dust(fs + 13, (x2 + 2.2, 0), vx=2, n=7, dur=18, seed=fs))
sc.add_fx(Dust(fs + 13, (1.3, 0), vx=2, n=7, dur=18, seed=fs + 1))
sc.sfx(fs + 13, 'skid', dur=.5, gain=.6)
k(pu, fs + 16, 'guard', xp + .1, face=R)
# camera cuts on the exchange beats
sc.cut(199, -1.8, 1.25, 430, -6)
sc.cut(207, -1.7, 1.30, 450, 5)
sc.cut(215, -1.6, 1.25, 430, -4)
sc.cut(223, -1.6, 1.30, 470, 6)
sc.cut(231, -1.7, 1.25, 430, -5)
sc.cut(239, -1.6, 1.30, 460, 4)
sc.cut(247, -1.5, 1.25, 430, -6)
sc.cut(fe, -1.4, 1.20, 380, -3)
sc.cut(fs + 6, -.6, 1.25, 270, 2)
sc.camkey(fs + 20, -.2, 1.2, 280, 0, 'out')
X2_END = x2 + 2.6
XP = xp + .1
F_HOP = fs + 24

# ACT 6  HEAD HOP over E3 (slo-mo flip)
f = F_HOP
k(e3, f, 'guard', 1.7, face=Lf)
k(e2, f, 'guard', X2_END, face=Lf)
run(e3, f + 2, f + 12, 1.7, -.6, Lf, step=3)
k(pu, f + 2, 'guard', XP, face=R)
run(pu, f + 4, f + 10, XP, XP + .9, R, step=3)
k(pu, f + 13, 'leap', XP + 1.3, 1.6, face=R, ease='out')
k(pu, f + 16, 'tuck', -.55, 2.05, face=R, ease='out')
k(e3, f + 14, 'rise_slash_w', -.6, face=Lf, ease='snap')
k(e3, f + 21, 'rise_slash', -.75, face=Lf, ease='snap')
e3.trails.append((f + 15, f + 21))
k(pu, f + 20, 'tuck', .2, 2.9, face=R, ease='lin', rot=-180)
k(pu, f + 25, 'tuck', 1.1, 1.8, face=R, ease='lin', rot=-340)
k(pu, f + 28, 'land', 1.4, face=R, ease='snap')
k(pu, f + 36, 'guard', 1.4, face=R)
k(pu, f + 38, 'guard', 1.4, face=Lf, ease='step')
k(e3, f + 30, 'guard', -.75, face=Lf)
k(e3, f + 36, 'guard', -.75, face=R, ease='step')
k(e2, f + 34, 'guard', X2_END, face=Lf)
sc.slowmo(f + 16, f + 24, .17)
sc.cut(f + 2, .6, 1.3, 270, -4)
sc.cut(f + 14, -.3, 1.9, 330, -9)
sc.camkey(f + 24, .3, 2.1, 380, -5, 'io')
sc.cut(f + 28, 1.0, 1.2, 330, 4)
sc.add_fx(Ring(f + 28, (1.4, .02), dur=8, r1=1.1, flat=.15))
sc.add_fx(Dust(f + 28, (1.4, 0), vx=1.5, n=6, dur=16, seed=f))
sc.sfx(f + 13, 'whoosh', dur=.3, f0=250, f1=1400, gain=.6)
sc.sfx(f + 16, 'whoosh', dur=1.2, f0=100, f1=600, gain=.8, verb=.5)
sc.sfx(f + 16, 'heartbeat', gain=.5)
sc.sfx(f + 28, 'thud', f0=110, gain=.6)
F_SMOKE = f + 40

# ACT 7  SMOKE COLLISION: E1 is back
f = F_SMOKE
k(e1, f - 30, 'lie', -6.8, face=R)
k(e1, f - 20, 'land', -6.6, face=R, ease='io')
k(e1, f - 8, 'guard', -6.4, face=R)
k(e1, f - 2, 'crouch', -6.3, face=R, ease='io')
k(e1, f + 2, 'dash', -3.0, .56, face=R, ease='lin')
k(e1, f + 5, 'dash', .2, .56, face=R, ease='lin')
e1.ghosts.append((f + 1, f + 6))
k(pu, f + 3, 'guard', 1.4, face=Lf)
k(pu, f + 5, 'parry_mid', 1.3, face=Lf, ease='snap')
sc.add_fx(Smoke(f + 5, (.8, 0), size=1.25, dur=30, seed=f))
sc.add_fx(Debris(f + 5, (.8, .1), n=20, seed=f + 3, spread=1.2))
sc.add_fx(Sparks(f + 5, (.85, 1.1), n=24, dur=10, seed=f, scale=1.4))
sc.add_fx(Flash(f + 5, 2, 'invert'))
sc.add_fx(Flash(f + 7, 10, 'radial', center=(.8, 1.0), strength=.8))
sc.shake(f + 5, 16, 55)
sc.sfx(f + 2, 'whoosh', dur=.2, f0=600, f1=4000, gain=.9)
sc.sfx(f + 5, 'boom', gain=1.0, verb=.5)
sc.sfx(f + 5, 'swordhit', f=430, gain=.9, verb=.25)
sc.sfx(f + 5, 'crunch', gain=.6)
k(e1, f + 9, 'dash', .2, .56, face=R)
k(e1, f + 12, 'hit_fly', -1.6, 1.7, face=R, ease='snap')
k(e1, f + 18, 'hit_fly', -3.4, 1.2, face=R, ease='lin')
k(e1, f + 22, 'lie', -4.2, face=R, ease='in')
k(e1, f + 30, 'lie', -4.9, face=R, ease='out')
k(pu, f + 12, 'land_skid', 2.0, face=Lf, ease='snap')
k(pu, f + 20, 'land_skid', 2.5, face=Lf, ease='out')
k(pu, f + 30, 'guard', 2.5, face=Lf)
k(e2, f + 10, 'guard', X2_END + .6, face=Lf)
sc.add_fx(Dust(f + 22, (-4.2, 0), vx=-2, n=8, dur=18, seed=f + 22))
sc.sfx(f + 12, 'whoosh', dur=.4, f0=300, f1=1000, gain=.6)
sc.sfx(f + 22, 'thud', f0=110, gain=.7)
sc.sfx(f + 12, 'skid', dur=.5, gain=.6)
sc.cut(f - 4, -2.2, 1.35, 240, 0)
sc.camkey(f + 5, -.6, 1.3, 250, 0, 'out')
sc.camkey(f + 30, -.8, 1.25, 230, 0, 'io')
bed(f - 4, f + 34, beat=15, gain=.4)
F_DARK = f + 34

# ACT 8  DARK ARENA: duel with E2, spin cut (slo-mo)
f = F_DARK
sc.add_fx(Wedges(f, 6, close=True, angle=-14))
sc.theme(f + 6, 'dark')
sc.add_fx(Wedges(f + 6, 6, close=False, angle=-14))
sc.sfx(f, 'whoosh', dur=.35, f0=300, f1=2000, gain=.7)
D = 20.0
k(pu, f + 5.99, 'guard', 2.5, face=Lf)
k(pu, f + 6, 'stand', D, face=R, ease='step')
k(e2, f + 5.99, 'guard', X2_END + .6, face=Lf)
k(e2, f + 6, 'guard', D + 2.6, face=Lf, ease='step')
for ch, x in ((e1, -4.9), (e3, -.75)):
    k(ch, f + 6, 'lie' if ch is e1 else 'guard', x, face=R)
sc.cut(f + 6, D + 1.3, 1.25, 280, 0)
sc.camkey(f + 30, D + 1.3, 1.25, 330, -3, 'io')
sc.sfx(f + 6, 'drone', dur=1.6, gain=.5, verb=.3)
sc.sfx(f + 6, 'wind', dur=3, gain=.3, verb=0)
k(pu, f + 20, 'stand', D, face=R)
k(pu, f + 26, 'guard', D, face=R, ease='snap')
sc.sfx(f + 26, 'shing', dur=.7, gain=.5, verb=.4)
fe, xp, x2 = exchange(f + 32, e2, pu, D + 1.45, D, beats=8, gap=8, start=1, freqs=(600, 480, 650, 520))
sc.cut(f + 33, D + .7, 1.25, 420, 6)
sc.cut(f + 41, D + .8, 1.30, 450, -5)
sc.cut(f + 49, D + .7, 1.25, 430, 4)
sc.cut(f + 57, D + .8, 1.30, 470, -6)
sc.cut(f + 65, D + .9, 1.25, 430, 5)
sc.cut(f + 73, D + 1.0, 1.30, 460, -4)
sc.cut(f + 81, D + 1.1, 1.25, 440, 6)
sc.cut(f + 89, D + 1.2, 1.30, 470, -5)
# E2 leaps for a finisher, P spins through him
g = fe + 2
k(e2, g, 'crouch', x2 + .5, face=Lf, ease='out')
k(e2, g + 5, 'charge_slash', x2 - .1, 1.25, face=Lf, ease='out')
k(e2, g + 9, 'overhead_top', x2 - .55, 1.35, face=Lf, ease='lin')
for i, nm in enumerate(('spin0', 'spin1', 'spin2', 'spin3', 'spin4')):
    k(pu, g + 4 + i * 2.5, nm, xp, face=R, ease='lin' if i else 'snap')
pu.trails.append((g + 4, g + 14))
sc.slowmo(g + 6, g + 13, .14)
sc.cut(g, xp + .7, 1.4, 380, 3)
sc.camkey(g + 13, xp + .6, 1.4, 460, -2, 'io')
SPLIT2 = (xp + .45, 1.55)
sc.slice_char(e2, g + 10, SPLIT2, -20,
              top_keys=[(0, 0, 0, 0, SPLIT2), (8, .35, .25, -40, SPLIT2, 'out'), (20, 1.1, -1.2, -150, SPLIT2, 'in'),
                        (24, 1.15, -1.3, -160, SPLIT2, 'out')],
              bot_keys=[(0, 0, 0, 0, (x2 - .55, .3)), (6, .2, .2, -15, (x2 - .55, .3), 'out'), (18, .9, -.25, -85, (x2 - .55, .3), 'in'),
                        (22, .95, -.25, -90, (x2 - .55, .3), 'out')],
              freeze_t=g + 9)
sc.add_fx(Ink(g + 10, SPLIT2, dur=50, n=30, vel=(1.2, 1.6), spread=1.2, emit=8, seed=g, color='#050505'))
sc.add_fx(Flash(g + 10, 2, 'invert'))
sc.add_fx(SlashLine(g + 10, 14, (xp - .9, 1.2), (xp + 1.9, 2.0), width=.06))
sc.shake(g + 10, 10, 34)
sc.sfx(g + 6, 'whoosh', dur=1.3, f0=90, f1=500, gain=1.0, verb=.5)
sc.sfx(g + 10, 'splat', gain=.9, verb=.4)
sc.sfx(g + 10, 'boom', f0=70, gain=.9, verb=.5)
sc.sfx(g + 10, 'shing', dur=1.0, gain=.6, verb=.5)
sc.sfx(g + 30, 'thud', f0=100, gain=.7)
k(pu, g + 16, 'follow', xp + .1, face=R, ease='out')
k(pu, g + 34, 'follow', xp + .1, face=R)
k(pu, g + 38, 'flick', xp + .1, face=R, ease='snap')
k(pu, g + 48, 'stand', xp + .1, face=R, ease='io')
sc.add_fx(Ink(g + 38, lambda ff: pu.blade(pu.joints(g + 38))[2], dur=36, n=12, vel=(1.4, .5), spread=.7, emit=3, seed=g + 38))
sc.sfx(g + 37, 'whoosh', dur=.16, f0=700, f1=3500, gain=.6)
sc.sfx(g + 39, 'drips', dur=.8, gain=.3)
sc.cut(g + 16, xp + .8, 1.15, 300, -4)
sc.camkey(g + 48, xp + .6, 1.1, 340, 2, 'io')
F_CLASH = g + 50

# ACT 9  RADIAL CLASH with E3 (back in the light)
f = F_CLASH
sc.add_fx(Wedges(f, 6, close=True, angle=14))
sc.theme(f + 6, 'light')
sc.add_fx(Wedges(f + 6, 6, close=False, angle=14))
sc.sfx(f, 'whoosh', dur=.35, f0=300, f1=2000, gain=.7)
k(pu, f + 5.99, 'stand', xp + .1, face=R)
k(pu, f + 6, 'guard', 1.5, face=Lf, ease='step')
k(e3, f + 6, 'guard', -1.6, face=R)
k(e1, f + 6, 'lie', -4.9, face=R)
sc.cut(f + 6, -.05, 1.3, 300, 0)
k(e3, f + 10, 'crouch', -1.6, face=R, ease='io')
k(e3, f + 14, 'lock', .02, face=R, ease='lin')
k(pu, f + 10, 'guard', 1.5, face=Lf)
k(pu, f + 14, 'lock', .82, face=Lf, ease='snap')
k(e3, f + 34, 'lock', .06, face=R, ease='lin')
k(pu, f + 34, 'lock', .86, face=Lf, ease='lin')
e3.ghosts.append((f + 10, f + 14))
e3.tremble.append((f + 15, f + 34, .012))
pu.tremble.append((f + 15, f + 34, .012))
cp = clash(f + 14, e3, pu, big=True, freq=500)
for ff in range(f + 17, f + 34, 4):
    sc.add_fx(Sparks(ff, clash_point(e3, pu, ff), n=6, dur=5, seed=ff, scale=.7))
sc.sfx(f + 16, 'scrape', dur=.9, gain=.5)
sc.add_fx(Flash(f + 14, 22, 'radial', center=cp, strength=1.0))
sc.slowmo(f + 14, f + 20, .15)
sc.cut(f + 13, cp[0], cp[1] - .1, 520, -8)
sc.camkey(f + 34, cp[0], cp[1] - .05, 680, -10, 'io')
k(e3, f + 38, 'guard_low', -1.0, face=R, ease='out')
k(pu, f + 38, 'guard_low', 1.9, face=Lf, ease='out')
k(e3, f + 44, 'guard_low', -1.3, face=R, ease='out')
k(pu, f + 44, 'guard_low', 2.2, face=Lf, ease='out')
sc.add_fx(Dust(f + 36, (-.8, 0), vx=-2, n=6, dur=16, seed=f + 36))
sc.add_fx(Dust(f + 36, (1.7, 0), vx=2, n=6, dur=16, seed=f + 37))
sc.sfx(f + 36, 'whoosh', dur=.3, f0=200, f1=1200, gain=.6)
sc.sfx(f + 36, 'skid', dur=.4, gain=.5)
sc.cut(f + 36, .4, 1.25, 280, 3)
# E1 gets up behind E3
k(e1, f + 30, 'lie', -4.9, face=R)
k(e1, f + 40, 'land', -4.6, face=R, ease='io')
k(e1, f + 50, 'guard', -2.6, face=R, ease='io')
F_2V1 = f + 52

# ACT 9b  TWO ON ONE: E3 then E1 trade blows, purple kicks E1 into E3
f = F_2V1
run(e3, f, f + 8, -1.3, .75, R, step=4)
k(pu, f, 'guard_low', 2.2, face=Lf)
k(pu, f + 8, 'guard', 2.2, face=Lf)
fe1, xp, x3 = exchange(f + 10, e3, pu, .75, 2.2, beats=4, gap=8, start=2)
k(e3, fe1 + 2, 'hop_back', x3 - .9, 1.1, face=R, ease='out')
k(e3, fe1 + 6, 'guard_low', x3 - 1.7, face=R, ease='in')
run(e1, fe1 - 10, fe1 + 2, -2.6, xp - 1.45, R, step=4)
k(e1, fe1 + 4, 'guard', xp - 1.45, face=R)
fe2, xp2, x1 = exchange(fe1 + 4, e1, pu, xp - 1.45, xp, beats=4, gap=8, start=0)
k(pu, fe2 + 1, 'chamber', xp2 - .1, face=Lf, ease='snap')
k(pu, fe2 + 4, 'kick', xp2 - .35, face=Lf, ease='snap')
k(pu, fe2 + 10, 'kick', xp2 - .35, face=Lf)
k(pu, fe2 + 16, 'guard', xp2 - .3, face=Lf)
X3B = x3 - 1.7
k(e3, fe2, 'guard_low', X3B, face=R)
k(e1, fe2 + 3, 'guard', x1, face=R)
k(e1, fe2 + 6, 'hit_fly', x1 - 1.0, 1.3, face=R, ease='snap')
k(e1, fe2 + 10, 'hit_fly', X3B + .3, 1.0, face=R, ease='lin')
impact(fe2 + 4, (x1 + .2, .86), big=True)
impact(fe2 + 10, (X3B + .2, 1.0))
k(e3, fe2 + 10, 'guard_low', X3B, face=R)
k(e3, fe2 + 14, 'hit_fly', X3B - .9, 1.0, face=R, ease='snap')
k(e3, fe2 + 19, 'lie', X3B - 1.7, face=R, ease='in')
k(e1, fe2 + 15, 'hit_fly', X3B - .6, .9, face=R, ease='lin')
k(e1, fe2 + 19, 'lie', X3B - .9, face=R, ease='in')
for ch, x in ((e3, X3B - 2.3), (e1, X3B - 1.4)):
    k(ch, fe2 + 26, 'lie', x, face=R, ease='out')
    k(ch, fe2 + 36, 'land', x + .2, face=R, ease='io')
    k(ch, fe2 + 44, 'guard', x + .3, face=R, ease='io')
sc.add_fx(Dust(fe2 + 19, (X3B - 1.3, 0), vx=-2, n=10, dur=20, seed=fe2))
sc.sfx(fe2 + 10, 'crunch', gain=.5)
sc.sfx(fe2 + 19, 'thud', f0=110, gain=.8)
sc.sfx(fe2 + 20, 'skid', dur=.5, gain=.6)
k(pu, fe2 + 40, 'guard_low', 2.2, face=Lf, ease='io')
sc.cut(f, .6, 1.25, 280, 0)
for i in range(8):
    sc.cut(f + 11 + i * 8, (.75 + 2.2) / 2 + (0 if i < 4 else -.3), 1.25 + .05 * (i % 2), 420 + 30 * (i % 2), (-5, 5, -3, 6)[i % 4])
sc.cut(fe2, x1 + .3, 1.2, 330, -3)
sc.camkey(fe2 + 20, X3B, 1.15, 260, 0, 'out')
sc.camkey(fe2 + 44, 0.0, 1.2, 240, 0, 'io')
bed(f, fe2 + 20, beat=15, gain=.4)
X1S, X3S = X3B - 1.1, X3B - 2.0
F_SPLIT = fe2 + 46

# ACT 10  SPLIT PANELS: both charge, purple waits (slo-mo leap)
f = F_SPLIT
run(e1, f, f + 24, X1S, -.4, R, step=4)
run(e3, f + 2, f + 24, X3S, .5, R, step=4)
k(pu, f, 'guard_low', 2.2, face=Lf)
k(pu, f + 10, 'low_stance', 2.2, face=Lf, ease='io')
top = [(0, 0), (W, 0), (W, H * .42), (0, H * .56)]
bot = [(0, H * .56), (W, H * .42), (W, H), (0, H)]
sc.add_fx(SplitView(f, 24, [
    (top, lambda ff: (lerp(X1S, -.4, (ff - F_SPLIT) / 24) + .4, 1.0, 330, -8)),
    (bot, lambda ff: (2.0, .9, lerp(480, 560, (ff - F_SPLIT) / 24), 6)),
]))
sc.cut(f, .2, 1.2, 260, 0)
sc.sfx(f, 'riser', dur=2.4, gain=.6, verb=.1)
k(e1, f + 26, 'crouch', -.3, face=R, ease='io')
k(e3, f + 26, 'crouch', .6, face=R, ease='io')
k(e1, f + 31, 'charge_slash', .3, 1.3, face=R, ease='out')
k(e3, f + 31, 'charge_slash', 1.0, 1.5, face=R, ease='out')
k(e1, f + 39, 'charge_slash', .55, 1.45, face=R, ease='lin')
k(e3, f + 39, 'charge_slash', 1.3, 1.6, face=R, ease='lin')
k(pu, f + 39, 'low_stance', 2.2, face=Lf)
sc.slowmo(f + 31, f + 39, .15)
sc.cut(f + 24, 1.0, 1.35, 300, -6)
sc.camkey(f + 39, 1.5, 1.2, 420, -9, 'io')
sc.sfx(f + 31, 'whoosh', dur=1.4, f0=90, f1=450, gain=.8, verb=.5)
sc.sfx(f + 31, 'heartbeat', gain=.7)
sc.sfx(f + 36, 'heartbeat', gain=.8)
F_FIN = f + 40

# ACT 11  FINAL DOUBLE CUT, delayed slices (slo-mo), end
f = F_FIN
k(pu, f + 1, 'dash', .6, .56, face=Lf, ease='lin')
k(pu, f + 3, 'dash', -1.4, .54, face=Lf, ease='lin')
k(pu, f + 6, 'follow', -2.5, face=Lf, ease='out')
pu.ghosts.append((f, f + 8))
k(e1, f + 4, 'charge_slash', .75, 1.2, face=R, ease='lin')
k(e3, f + 4, 'charge_slash', 1.55, 1.25, face=R, ease='lin')
k(e1, f + 9, 'land', 1.0, face=R, ease='in')
k(e3, f + 9, 'land', 1.85, face=R, ease='in')
sc.add_fx(SpeedLines(f, 8, angle=0, n=44, alpha=.65))
sc.add_fx(Flash(f + 2, 2, 'invert'))
sc.add_fx(Flash(f + 4, 10, 'radial', center=(.6, 1.0), strength=1.0))
sc.add_fx(SlashLine(f + 2, 30, (2.4, 1.15), (-2.3, .85), width=.05))
sc.add_fx(Dust(f + 6, (-2.5, 0), vx=-2.5, n=9, dur=20, seed=f))
sc.add_fx(Dust(f + 9, (1.0, 0), vx=1, n=5, dur=16, seed=f + 1))
sc.add_fx(Dust(f + 9, (1.85, 0), vx=1, n=5, dur=16, seed=f + 2))
sc.shake(f + 2, 12, 40)
sc.sfx(f, 'whoosh', dur=.18, f0=800, f1=5000, gain=1.0)
sc.sfx(f + 2, 'shing', gain=.9, verb=.3)
sc.sfx(f + 2, 'boom', dur=.5, gain=.9, verb=.1)
sc.sfx(f + 9, 'thud', f0=100, gain=.5)
sc.sfx(f + 9, 'ring', dur=2.8, gain=.3)
sc.cut(f, .4, 1.2, 300, -3)
sc.camkey(f + 9, -.2, 1.15, 270, -2, 'out')
sc.cut(f + 12, -.5, 1.2, 185, 4)
sc.camkey(f + 44, -.4, 1.2, 205, 1, 'io')
# delayed slices
ja = e1.joints(f + 9); jb = e3.joints(f + 9)
C1 = lerp2(ja['hip'], ja['neck'], .55)
C3 = lerp2(jb['hip'], jb['neck'], .5)
for ch, C, t0, seed in ((e3, C3, f + 34, 1), (e1, C1, f + 40, 2)):
    sc.add_fx(GlowLine(t0 - 8, 9, lambda ff, C=C: ((C[0] - .35, C[1] + .06), (C[0] + .35, C[1] - .06))))
    sc.sfx(t0 - 7, 'shing', dur=.5, gain=.3, verb=.5)
    sc.slice_char(ch, t0, C, -10,
                  top_keys=[(0, 0, 0, 0, C), (6, .08, -.02, -3, C, 'in'), (14, .45, -.45, -40, C, 'in'),
                            (22, .9, -.85, -86, C, 'in'), (26, .92, -.86, -90, C, 'out')],
                  bot_keys=[(0, 0, 0, 0, (C[0], .02)), (4, 0, 0, 1.5, (C[0], .02), 'out'), (10, 0, 0, 0, (C[0], .02), 'io')],
                  freeze_t=f + 10)
    bot = (lambda ff, ch=ch, C=C: sc.piece_point(ch, 'bot', C, ff))
    sc.add_fx(Ink(t0, C, dur=60, n=16, vel=(.6, 1.2), spread=1.0, emit=3, seed=t0))
    sc.add_fx(Ink(t0 + 2, bot, dur=80, n=40, vel=(-.1, 2.4), spread=.35, emit=36, seed=t0 + 1))
    sc.add_fx(Flash(t0, 1, 'invert'))
    sc.shake(t0, 8, 22)
    sc.sfx(t0, 'splat', gain=.85, verb=.4)
    sc.sfx(t0, 'boom', f0=70, gain=.8, verb=.5)
    sc.sfx(t0 + 3, 'drips', gain=.4)
    sc.sfx(t0 + 22, 'thud', f0=110, gain=.7)
sc.slowmo(f + 33, f + 46, .3)
k(pu, f + 60, 'follow', -2.5, face=Lf)
k(pu, f + 64, 'flick', -2.5, face=Lf, ease='snap')
k(pu, f + 78, 'stand', -2.5, face=Lf, ease='io')
k(pu, f + 86, 'stand', -2.5, face=Lf)
k(pu, f + 88, 'stand', -2.5, face=R, ease='step')
sc.add_fx(Ink(f + 64, lambda ff: pu.blade(pu.joints(f + 64))[2], dur=36, n=12, vel=(-1.4, .5), spread=.7, emit=3, seed=f + 64))
sc.sfx(f + 63, 'whoosh', dur=.16, f0=700, f1=3500, gain=.6)
sc.cut(f + 60, -2.0, 1.15, 360, 3)
sc.camkey(f + 86, -2.2, 1.1, 400, 1, 'io')
sc.cut(f + 88, -2.4, 1.3, 640, -9)
sc.camkey(f + 160, -2.4, 1.3, 760, -10, 'out')
sc.sfx(f + 88, 'taiko', gain=1.0, verb=.6)
sc.sfx(f + 88, 'boom', gain=.8, verb=.6)
sc.add_fx(Flash(f + 88, 10, 'radial', center=(-2.4, 1.3), strength=.7))
sc.add_fx(Text(f + 104, 56, 'TO BE CONTINUED', y=H * .74, size=70, color='#ffffff', fade=8))
sc.add_fx(Wedges(f + 146, 14, close=True, angle=-12))
END = f + 160

sc.sfx(0, 'wind', dur=60, gain=.15, verb=0)
sc.frames = int(round(sc.out_of(END)))

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'sheet'
    print('story', END, 'output frames', sc.frames, 'seconds', sc.frames / FPS)
    if mode == 'sheet':
        frames = [int(a) for a in sys.argv[2:]] or list(range(0, sc.frames, 30))
        sc.contact_sheet(frames, 'out/sheet2.png', cols=8, scale=.18)
    elif mode == 'audio':
        sfx.mix(sc.audio_out(), sc.frames, FPS, f'out/fight02_{FIG}.wav')
    else:
        sfx.mix(sc.audio_out(), sc.frames, FPS, f'out/fight02_{FIG}.wav')
        render_parallel('fight02', sc, f'out/fight02_{FIG}.mp4', f'out/fight02_{FIG}.wav', workers=7)
        print('done')
