"""Test fight 01: purple vs black, ~10s, 9:16.
Beats: clash hook -> leap slam -> two parries -> kick -> standoff -> iaido dash -> delayed slice.
Usage: python fight01.py [sheet|video] [frames...]
"""
import math
import sys

from engine import *
from poses import P, HIP
import sfx

PURPLE = col('#8a3fa0')
BLACK = col('#111111')
N = 300

sc = Scene(N)
pu = sc.add(Character('purple', PURPLE, P))
bk = sc.add(Character('black', BLACK, P))


def k(ch, f, pose, x, y=None, face=1, ease='io', **o):
    if y is None:
        y = HIP.get(pose, .8)
    ch.key(f, pose, x, y, face, ease, **o)


def seg_hit(a0, a1, b0, b1):
    """Intersection of segments, else midpoint of closest tips."""
    d1 = (a1[0] - a0[0], a1[1] - a0[1]); d2 = (b1[0] - b0[0], b1[1] - b0[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) > 1e-9:
        t = ((b0[0] - a0[0]) * d2[1] - (b0[1] - a0[1]) * d2[0]) / den
        s = ((b0[0] - a0[0]) * d1[1] - (b0[1] - a0[1]) * d1[0]) / den
        if 0 <= t <= 1 and 0 <= s <= 1:
            return (a0[0] + d1[0] * t, a0[1] + d1[1] * t)
    return ((a1[0] + b1[0]) / 2, (a1[1] + b1[1]) / 2)


def clash_point(f):
    ja, jb = pu.joints(f), bk.joints(f)
    _, a0, a1 = pu.blade(ja)
    _, b0, b1 = bk.blade(jb)
    return seg_hit(a0, a1, b0, b1)


R, Lf = 1, -1   # facing

# ===================================================================== PURPLE
k(pu, 0, 'guard', -.75, face=R)
k(pu, 6, 'lock', -.75, face=R, ease='snap')
k(pu, 10, 'lock', -.74, face=R)
k(pu, 20, 'lock', -.70, face=R, ease='lin')
k(pu, 24, 'guard_low', -1.35, face=R, ease='out')
k(pu, 32, 'guard_low', -1.70, face=R, ease='out')
k(pu, 46, 'guard_low', -1.70, face=R)
k(pu, 50, 'crouch', -1.75, face=R, ease='snap')
k(pu, 54, 'hop_back', -2.7, 1.25, face=R, ease='out')
k(pu, 58, 'guard_low', -3.7, face=R, ease='in')
k(pu, 64, 'guard', -3.3, face=R)
k(pu, 68, 'guard', -2.75, face=R)
k(pu, 71, 'parry_mid', -2.7, face=R, ease='snap')
k(pu, 74, 'parry_mid', -2.8, face=R, ease='out')
k(pu, 80, 'guard', -2.7, face=R)
k(pu, 85, 'parry_low', -2.6, face=R, ease='snap')
k(pu, 88, 'parry_low', -2.66, face=R, ease='out')
k(pu, 91, 'chamber', -2.3, face=R, ease='snap')
k(pu, 94, 'kick', -1.95, face=R, ease='snap')
k(pu, 100, 'kick', -1.95, face=R)
k(pu, 108, 'guard', -1.95, face=R)
k(pu, 124, 'low_stance', -1.8, face=R, ease='io')
k(pu, 170, 'low_stance', -1.82, face=R, ease='lin')
k(pu, 172, 'dash', -.6, .56, face=R, ease='lin')
k(pu, 174, 'dash', .6, .54, face=R, ease='lin')
k(pu, 177, 'follow', 1.7, face=R, ease='out')
k(pu, 242, 'follow', 1.72, face=R, ease='lin')
k(pu, 246, 'flick', 1.72, face=R, ease='snap')
k(pu, 260, 'stand', 1.72, face=R, ease='io')
k(pu, 268, 'stand', 1.72, face=R)
k(pu, 270, 'stand', 1.72, face=Lf, ease='step')
k(pu, 300, 'stand', 1.72, face=Lf)
pu.tremble = [(10, 20, .012), (150, 170, .004)]
pu.ghosts = [(171, 180)]
pu.trails = [(244, 246)]

# ===================================================================== BLACK
k(bk, 0, 'windup_h', 1.2, face=Lf)
k(bk, 4, 'windup_h', 1.0, face=Lf, ease='lin')
k(bk, 8, 'lock', .75, face=Lf, ease='snap')
k(bk, 20, 'lock', .70, face=Lf, ease='lin')
k(bk, 24, 'guard_low', 1.35, face=Lf, ease='out')
k(bk, 30, 'guard_low', 1.65, face=Lf, ease='out')
k(bk, 36, 'crouch', 1.6, face=Lf, ease='io')
k(bk, 39, 'crouch', 1.6, face=Lf)
k(bk, 44, 'leap', 1.0, 1.7, face=Lf, ease='out')
k(bk, 49, 'overhead_top', .1, 2.35, face=Lf, ease='out')
k(bk, 53, 'overhead_top', -.5, 2.0, face=Lf, ease='in')
k(bk, 58, 'overhead_down', -.9, face=Lf, ease='in', sw=-25)
k(bk, 62, 'overhead_down', -.9, face=Lf, sw=-25)
k(bk, 65, 'pull_sword', -.95, face=Lf, ease='out')
k(bk, 68, 'rise_slash_w', -1.2, face=Lf, ease='io')
k(bk, 72, 'rise_slash', -1.6, face=Lf, ease='snap')
k(bk, 76, 'rise_slash', -1.5, face=Lf, ease='out')
k(bk, 81, 'windup_h', -1.1, face=Lf, ease='io')
k(bk, 86, 'slash_h', -.9, face=Lf, ease='snap')
k(bk, 90, 'guard', -.9, face=Lf, ease='out')
k(bk, 94, 'guard', -.92, face=Lf)
k(bk, 98, 'hit_fly', -.3, 1.25, face=Lf, ease='snap')
k(bk, 104, 'hit_fly', .7, 1.5, face=Lf, ease='lin')
k(bk, 110, 'hit_fly', 1.5, 1.0, face=Lf, ease='in')
k(bk, 113, 'land_skid', 1.95, face=Lf, ease='out')
k(bk, 120, 'land_skid', 2.35, face=Lf, ease='out')
k(bk, 134, 'guard', 2.35, face=Lf, ease='io')
k(bk, 148, 'guard', 2.35, face=Lf)
# charge: alternate run poses
x = 2.35
for i, f in enumerate(range(151, 167, 3)):
    x -= .42
    k(bk, f, 'run_a' if i % 2 == 0 else 'run_b', x, .80, face=Lf, ease='lin')
k(bk, 170, 'charge_slash', -.05, .74, face=Lf, ease='out')
k(bk, 173, 'charge_slash', -.3, .72, face=Lf, ease='out')
k(bk, 177, 'charge_slash', -.36, .72, face=Lf, ease='out')
bk.trails = [(56, 58), (68, 72), (81, 86)]

# delayed slice of black
CUT_P = (-.45, 1.0)
CUT_ANG = 14
sc.slice_char(bk, 204, CUT_P, CUT_ANG,
              top_keys=[(0, 0, 0, 0, CUT_P), (6, -.06, -.02, 2, CUT_P, 'in'), (14, -.40, -.30, 30, CUT_P, 'in'),
                        (22, -.78, -.78, 78, CUT_P, 'in'), (26, -.80, -.80, 84, CUT_P, 'out')],
              bot_keys=[(0, 0, 0, 0, (-.30, .02)), (4, 0, 0, -1.5, (-.30, .02), 'out'), (10, 0, 0, 0, (-.30, .02), 'io')],
              freeze_t=176)

# ===================================================================== CAMERA
sc.camkey(0, .3, 1.25, 470, -9)
sc.camkey(8, 0.0, 1.25, 600, -9, 'out')
sc.camkey(20, 0.0, 1.22, 640, -9, 'lin')
sc.camkey(30, 0.0, 1.10, 330, -6, 'out')
sc.cut(33, .3, 1.55, 300, 6)
sc.camkey(48, -.2, 2.0, 270, 6, 'io')
sc.camkey(58, -2.2, 1.25, 320, 6, 'in')
sc.cut(62, -2.0, 1.15, 360, -5)
sc.camkey(70, -2.1, 1.20, 380, -5)
sc.cut(72, -2.15, 1.25, 420, 4)
sc.camkey(80, -1.9, 1.20, 400, 2)
sc.cut(86, -2.1, 1.10, 430, -7)
sc.camkey(93, -1.6, 1.10, 380, -3)
sc.cut(95, -.6, 1.25, 260, 0)
sc.camkey(118, .4, 1.10, 280, 0, 'out')
sc.cut(120, -1.45, .95, 520, 9)
sc.camkey(150, -1.55, .90, 640, 11, 'io')
sc.cut(151, .1, 1.15, 240, -5)
sc.camkey(170, -.2, 1.05, 270, -5, 'io')
sc.camkey(176, .3, 1.05, 250, -3, 'out')
sc.cut(178, .55, 1.10, 300, -4)
sc.camkey(240, .5, 1.0, 340, 2, 'io')
sc.cut(242, 1.6, 1.15, 420, 5)
sc.camkey(266, 1.4, 1.05, 380, 3, 'io')
sc.cut(270, 1.7, 1.25, 640, -8)
sc.camkey(300, 1.7, 1.25, 720, -9, 'out')

# ===================================================================== FX + SFX
# clash
cp = clash_point(8)
sc.add_fx(Sparks(8, cp, n=26, dur=10, seed=3, scale=1.3))
sc.add_fx(Flash(8, 2, 'invert'))
sc.add_fx(Flash(10, 8, 'radial', center=cp, strength=.9))
sc.add_fx(Ring(8, cp, dur=8, r1=1.4, flat=1.0))
sc.shake(8, 12, 38)
for f in range(11, 20, 3):
    sc.add_fx(Sparks(f, clash_point(f), n=5, dur=5, seed=f, scale=.6))
sc.add_fx(Dust(22, (-1.0, 0), vx=-2.0, n=9, dur=20, seed=21))
sc.add_fx(Dust(22, (1.0, 0), vx=2.0, n=9, dur=20, seed=22))
sc.add_fx(SpeedLines(22, 8, angle=-9, n=20, alpha=.3))
sc.sfx(0, 'step', gain=.6, pan=.5)
sc.sfx(1, 'whoosh', dur=.28, f0=300, f1=2600, gain=.9, pan=.3)
sc.sfx(8, 'clang', f=540, gain=1.0, verb=.45)
sc.sfx(8, 'boom', gain=.8, verb=.3)
sc.sfx(10, 'scrape', dur=.38, gain=.55)
sc.sfx(21, 'whoosh', dur=.3, f0=200, f1=1200, gain=.6)
sc.sfx(22, 'skid', gain=.6, pan=-.4)
sc.sfx(22, 'skid', gain=.6, pan=.4)

# leap slam
sc.add_fx(Dust(39, (1.6, 0), vx=0, n=8, dur=18, seed=31))
sc.sfx(36, 'skid', dur=.2, gain=.4)
sc.sfx(40, 'whoosh', dur=.4, f0=150, f1=1400, gain=.7)
sc.sfx(50, 'whoosh', dur=.22, f0=400, f1=2000, gain=.5, pan=-.5)
sc.sfx(52, 'whoosh', dur=.32, f0=1800, f1=300, gain=.9)
hit = (bk.blade(bk.joints(58))[2][0], .0)
sc.add_fx(Smoke(58, (hit[0] + .3, 0), size=.5, dur=18, seed=5))
sc.add_fx(Debris(58, (hit[0], .05), n=18, seed=6))
sc.add_fx(Ring(58, (hit[0], .02), dur=8, r1=1.2, flat=.15))
sc.add_fx(Flash(58, 2, 'invert'))
sc.add_fx(Dust(58, (-3.7, 0), vx=-1.5, n=6, dur=18, seed=58))
sc.shake(58, 14, 45)
sc.sfx(58, 'boom', gain=1.0, verb=.4)
sc.sfx(58, 'crunch', gain=.7)
sc.sfx(58, 'thud', gain=.6)
sc.sfx(58, 'step', gain=.4, pan=-.6)

# exchange
sc.sfx(63, 'scrape', dur=.25, gain=.4)
sc.sfx(68, 'whoosh', dur=.2, f0=500, f1=3000, gain=.8)
cp2 = clash_point(72)
sc.add_fx(Sparks(72, cp2, n=18, dur=8, seed=72))
sc.add_fx(Flash(72, 1, 'invert'))
sc.shake(72, 8, 26)
sc.sfx(72, 'clang', f=610, gain=.9, verb=.4)
sc.sfx(81, 'whoosh', dur=.22, f0=600, f1=2800, gain=.8)
cp3 = clash_point(86)
sc.add_fx(Sparks(86, cp3, n=18, dur=8, seed=86))
sc.add_fx(Flash(86, 1, 'invert'))
sc.shake(86, 8, 26)
sc.sfx(86, 'clang', f=480, gain=.9, verb=.4)
sc.add_fx(Dust(88, (-2.8, 0), vx=-1.2, n=5, dur=14, seed=88))
# kick
sc.sfx(91, 'whoosh', dur=.15, f0=300, f1=1500, gain=.6)
kp = (-1.05, .86)
sc.add_fx(Ring(94, kp, dur=7, r1=.9, flat=1.0))
sc.add_fx(Flash(94, 2, 'invert'))
sc.add_fx(Flash(96, 8, 'radial', center=kp, strength=.7))
sc.add_fx(SpeedLines(95, 15, angle=0, n=26, alpha=.35))
sc.shake(94, 12, 40)
sc.sfx(94, 'thud', f0=180, gain=1.0, verb=.3)
sc.sfx(94, 'boom', gain=.7, verb=.3)
sc.sfx(97, 'whoosh', dur=.45, f0=200, f1=900, gain=.6)
sc.add_fx(Dust(113, (1.9, 0), vx=2.5, n=10, dur=24, seed=113))
sc.sfx(112, 'thud', f0=120, gain=.7)
sc.sfx(113, 'skid', dur=.55, gain=.7, pan=.4)

# standoff
sc.sfx(120, 'drone', dur=1.75, gain=.55, verb=.2)
sc.sfx(124, 'heartbeat', gain=.6)
sc.sfx(140, 'heartbeat', gain=.7)
sc.sfx(118, 'riser', dur=1.85, gain=.6, verb=.1)
for i, f in enumerate(range(151, 170, 3)):
    sc.sfx(f, 'step', gain=.55 + i * .05, pan=.3 - i * .08)
sc.add_fx(Dust(151, (2.3, 0), vx=1.5, n=5, dur=14, seed=151))

# DASH
sc.add_fx(SpeedLines(170, 9, angle=-4, n=48, alpha=.7))
sc.add_fx(Flash(173, 2, 'invert'))
sc.add_fx(Flash(175, 10, 'radial', center=(.0, 1.0), strength=1.0))
sc.add_fx(SlashLine(173, 20, (-1.3, .92), (1.9, 1.1), width=.05))
sc.add_fx(Dust(172, (-1.6, 0), vx=-3.0, n=10, dur=22, seed=172, size=1.3))
sc.add_fx(Dust(177, (1.8, 0), vx=1.5, n=8, dur=24, seed=177))
sc.shake(173, 10, 34)
sc.sfx(171, 'whoosh', dur=.18, f0=800, f1=5000, gain=1.0)
sc.sfx(173, 'shing', dur=.9, gain=.8, verb=.25)
sc.sfx(173, 'boom', dur=.5, gain=.9, verb=.1)
sc.sfx(177, 'skid', dur=.4, gain=.5, pan=.3)
sc.sfx(178, 'ring', dur=2.6, gain=.3)

# delayed slice
sc.add_fx(GlowLine(196, 9, lambda f: ((CUT_P[0] - .35, CUT_P[1] - .087), (CUT_P[0] + .35, CUT_P[1] + .087))))
sc.sfx(197, 'shing', dur=.6, gain=.35, verb=.5)
top_cut = lambda f: sc.piece_point(bk, 'top', CUT_P, f)
bot_cut = lambda f: sc.piece_point(bk, 'bot', CUT_P, f)
sc.add_fx(Ink(204, CUT_P, dur=60, n=16, vel=(-.8, 1.2), spread=1.0, emit=3, seed=204))
sc.add_fx(Ink(206, bot_cut, dur=90, n=46, vel=(.15, 2.4), spread=.35, emit=40, seed=206))
sc.add_fx(Ink(206, top_cut, dur=50, n=10, vel=(-.6, .8), spread=.4, emit=14, seed=207))
sc.add_fx(Flash(204, 1, 'invert'))
sc.shake(204, 8, 20)
sc.sfx(204, 'splat', gain=.9, verb=.3)
sc.sfx(204, 'boom', f0=70, gain=.8, verb=.4)
sc.sfx(207, 'drips', gain=.45)
sc.sfx(226, 'thud', f0=110, gain=.8, pan=-.3)
sc.add_fx(Dust(226, (-1.5, 0), vx=-1, n=7, dur=20, seed=226))

# flick + end
sc.add_fx(Ink(246, lambda f: bk.blade(pu.joints(246))[2], dur=40, n=14, vel=(1.5, .5), spread=.8, emit=3, seed=246))
sc.sfx(244, 'whoosh', dur=.16, f0=700, f1=3500, gain=.6)
sc.sfx(247, 'drips', dur=.8, gain=.3)
sc.sfx(270, 'taiko', gain=1.0, verb=.6)
sc.sfx(270, 'boom', gain=.7, verb=.6)
sc.add_fx(Flash(270, 10, 'radial', center=(1.7, 1.3), strength=.7))
sc.add_fx(Wedges(286, 14, close=True, angle=-12))
sc.sfx(0, 'wind', dur=10.5, gain=.22, verb=0)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'sheet'
    if mode == 'sheet':
        frames = [int(a) for a in sys.argv[2:]] or list(range(0, N, 10))
        sc.contact_sheet(frames, 'out/sheet.png', cols=6, scale=.22)
    else:
        sfx.mix(sc.audio, N, FPS, 'out/fight01.wav')
        if mode == 'video':
            sc.write_video('out/fight01_v2.mp4', audio='out/fight01.wav')
        print('done')
