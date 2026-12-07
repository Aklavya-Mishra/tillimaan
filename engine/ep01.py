"""TILLIMAAN S1E1 - PAHAAD (The Mountain).
Story frames at 30/s. Edit: cold open -> village -> tower -> giant fight (with flashback) -> cliffhanger.
Usage: python ep01.py sheet [out frames] | audio | video
"""
import math
import sys

from engine import *
from poses import P, HIP
import sfx
import music

STYLE['figure'] = 'matte'
PURPLE = col('#7b4c90')
LILAC = col('#b394c4')
CHAR = col('#222224')
RED = col('#ff3b2f')
R, Lf = 1, -1

sc = Scene(0)
tilli = sc.add(Character('tilli', PURPLE, P))
chhoti = sc.add(Character('chhoti', LILAC, P, scale=.62))
mask = sc.add(Character('mask', CHAR, P, sword=False, mask=True, scale=1.08))
g1 = sc.add(Character('g1', CHAR, P))
g2 = sc.add(Character('g2', CHAR, P))
g3 = sc.add(Character('g3', CHAR, P, sword=False))
giant = sc.add(Character('pahaad', CHAR, P, scale=1.9, eyes=RED, weapon='cleaver'))
for ch in sc.chars:
    ch.trails, ch.ghosts, ch.tremble = [], [], []


def k(ch, f, pose, x, y=None, face=1, ease='io', **o):
    if y is None:
        y = HIP.get(pose, .8) * ch.scale
    ch.key(f, pose, x, y, face, ease, **o)


def walk(ch, f0, f1, x0, x1, face, step=6, run=False, **o):
    fs = list(range(int(f0), int(f1) + 1, step))
    for i, f in enumerate(fs):
        u = (f - f0) / max(1, f1 - f0)
        if run:
            k(ch, f, 'run_a' if i % 2 == 0 else 'run_b', lerp(x0, x1, u), .8 * ch.scale, face, 'lin', **o)
        else:
            k(ch, f, 'walk_a' if i % 2 == 0 else 'walk_b', lerp(x0, x1, u), face=face, ease='lin', **o)
        if i % 2 == 0:
            sc.sfx(f, 'step' if ch.scale < 1.5 else 'thud', **({'gain': .35} if ch.scale < 1.5 else {'f0': 70, 'gain': .55}))


def J(ch, f):
    return ch.joints(f)


def hit_hero(f, pos, big=False, dirx=-1):
    """Tilli takes a hit: red flash, purple ink, shake, thud."""
    sc.add_fx(Flash(f, 2, 'invert'))
    sc.add_fx(Flash(f + 2, 10, 'red', strength=.9 if big else .6))
    sc.add_fx(Ring(f, pos, dur=8, r1=1.2 if big else .8, flat=1.0))
    sc.add_fx(Ink(f, pos, dur=50, n=16 if big else 9, vel=(dirx * 1.6, 1.2), spread=1.0, emit=3, seed=int(f)))
    sc.shake(f, 14, 55 if big else 38)
    sc.sfx(f, 'thud', f0=170, gain=1.0)
    sc.sfx(f, 'boom', gain=.9 if big else .6, verb=.35)
    if big:
        sc.sfx(f, 'crunch', gain=.6)


def spark_hit(f, pos, freq=380):
    sc.add_fx(Sparks(f, pos, n=14, dur=7, seed=int(f * 3)))
    sc.add_fx(Flash(f, 1, 'invert'))
    sc.shake(f, 6, 22)
    sc.sfx(f, 'swordhit', f=freq, gain=.8, verb=.2)


# =============================================================== A. VILLAGE (S0-270)
# title card over the opening
sc.add_fx(Flash(0, 3, 'white'))
sc.add_fx(Text(2, 50, 'TILLIMAAN', y=H * .30, size=140, color='#2a2a2a', fade=8))
sc.add_fx(Text(6, 46, 'EPISODE 1  ·  PAHAAD', y=H * .30 + 70, size=46, color='#8a1c1c', fade=8))
sc.add_fx(Tower(0, 300, 7.5, w=1.8, h=10, lit=0))
sc.cut(0, .1, 1.5, 260, 0)
sc.camkey(60, .2, 1.4, 300, 0, 'io')
# playful sparring: Chhoti "wins"
k(tilli, 0, 'guard', -.7, face=R)
k(chhoti, 0, 'guard', .5, face=Lf)
k(chhoti, 12, 'windup_h', .55, face=Lf, ease='io')
k(chhoti, 17, 'slash_h', .25, face=Lf, ease='snap')
k(tilli, 16, 'parry_mid', -.7, face=R, ease='snap')
sc.sfx(17, 'swordhit', f=900, gain=.25, verb=.1)
k(chhoti, 24, 'windup_h', .45, face=Lf, ease='io')
k(chhoti, 29, 'overhead_mid', .15, face=Lf, ease='snap')
k(tilli, 28, 'parry_high', -.75, face=R, ease='snap')
sc.sfx(29, 'swordhit', f=950, gain=.25, verb=.1)
k(tilli, 32, 'stagger', -.95, face=R, ease='snap')
k(tilli, 36, 'sit', -1.05, face=R, ease='in')
k(tilli, 41, 'lie', -1.0, face=R, ease='out')
tilli.tremble.append((40, 62, .006))           # laughing
k(chhoti, 40, 'guard', .1, face=Lf)
k(chhoti, 44, 'cheer', .1, .62, face=Lf, ease='out')
k(chhoti, 50, 'stand', .1, face=Lf, ease='in')
k(chhoti, 54, 'cheer', .1, .62, face=Lf, ease='out')
k(chhoti, 60, 'stand', .1, face=Lf, ease='in')
sc.sfx(33, 'whoosh', dur=.3, f0=200, f1=900, gain=.4)
sc.sfx(36, 'thud', f0=90, gain=.3)
sc.sfx(41, 'thud', f0=80, gain=.2)
k(tilli, 62, 'lie', -1.0, face=R)
k(tilli, 72, 'sit', -1.05, face=R)
walk(chhoti, 64, 76, .1, -.9, Lf, step=4)
k(chhoti, 80, 'stand', -.95, face=Lf)
sc.cut(64, -1.0, 1.0, 420, -3)
sc.camkey(90, -1.1, 1.0, 460, -4, 'io')
# the Mask arrives
for ch, x in ((mask, 3.2), (g1, 2.4), (g2, 4.0), (g3, -7.0)):
    k(ch, 0, 'stand', x, face=Lf, sw=-80)
k(mask, 0, 'stand', 3.2, face=Lf, sword=False)
sc.cut(96, 3.0, 1.8, 330, 6)
sc.camkey(118, 3.0, 1.9, 380, 8, 'io')
sc.sfx(96, 'boom', f0=60, gain=.6, verb=.5)
k(mask, 104, 'stand', 3.2, face=Lf, sword=False, head=6)
k(mask, 112, 'point', 3.2, face=Lf, ease='snap')
sc.add_fx(Bubble(101, 18, mask, 'GET HIS SISTER!', size=92, up=280))
sc.slowmo(99, 119, .45)
sc.sfx(101, 'whoosh', dur=.15, f0=900, f1=2500, gain=.3)
# extras stay hidden until their entrance so no stray blades poke into frame
for ch, f_in in ((mask, 96), (g1, 96), (g2, 96), (g3, 150), (giant, 186)):
    ch.visible = (f_in, 10 ** 9)
k(tilli, 98, 'sit', -1.05, face=R)
k(tilli, 106, 'guard', -1.3, face=R, ease='snap')
k(chhoti, 106, 'stand', -2.0, face=R, ease='out')
sc.cut(119, .4, 1.3, 240, 0)
# grunts attack; Tilli is good
walk(g1, 120, 132, 2.4, .2, Lf, step=4, run=True)
fe = 134
k(g1, fe, 'windup_h', .1, face=Lf, ease='snap')
k(g1, fe + 4, 'slash_h', -.2, face=Lf, ease='snap')
k(tilli, fe + 3, 'parry_low', -1.3, face=R, ease='snap')
g1.trails.append((fe, fe + 4))
sc.sfx(fe, 'whoosh', dur=.2, f0=500, f1=2800, gain=.6)
c1 = clash_pt = None
spark_hit(fe + 4, (-.75, .95), 520)
k(tilli, fe + 8, 'windup_h', -1.25, face=R, ease='snap')
k(tilli, fe + 12, 'slash_h', -.75, face=R, ease='snap')
tilli.trails.append((fe + 8, fe + 12))
sc.sfx(fe + 8, 'whoosh', dur=.2, f0=500, f1=3000, gain=.8)
CG1 = (-.05, 1.05)
sc.slice_char(g1, fe + 13, CG1, 25,
              top_keys=[(0, 0, 0, 0, CG1), (8, -.3, -.2, 25, CG1, 'in'), (16, -.6, -.95, 80, CG1, 'in'), (20, -.62, -.96, 84, CG1, 'out')],
              bot_keys=[(0, 0, 0, 0, (-.1, .02)), (10, 0, 0, 0, (-.1, .02)), (22, .1, 0, -84, (-.1, .02), 'in')], freeze_t=fe + 12)
sc.add_fx(Ink(fe + 13, CG1, dur=40, n=20, vel=(.8, 1.4), spread=1.2, emit=6, seed=fe))
sc.add_fx(Flash(fe + 13, 1, 'invert'))
sc.sfx(fe + 13, 'splat', gain=.7)
sc.sfx(fe + 35, 'thud', f0=110, gain=.5)
sc.cut(fe, -.6, 1.2, 420, -5)
sc.cut(fe + 8, -.4, 1.2, 380, 4)
# g2 charges, gets kicked
walk(g2, 140, 156, 4.0, .4, Lf, step=4, run=True)
k(g2, 158, 'windup_h', .2, face=Lf, ease='snap')
k(g2, 162, 'slash_h', -.1, face=Lf, ease='snap')
k(tilli, 152, 'guard', -.9, face=R)
k(tilli, 161, 'parry_low', -1.0, face=R, ease='snap')
spark_hit(162, (-.5, .95), 600)
k(tilli, 165, 'chamber', -1.0, face=R, ease='snap')
k(tilli, 168, 'kick', -.85, face=R, ease='snap')
k(g2, 168, 'guard', -.05, face=Lf)
k(g2, 171, 'hit_fly', .9, 1.2, face=Lf, ease='snap')
k(g2, 178, 'lie', 1.9, face=Lf, ease='in')
k(g2, 186, 'lie', 2.4, face=Lf, ease='out')
sc.add_fx(Ring(168, (-.05, .86), dur=7, r1=.8, flat=1))
sc.shake(168, 10, 34)
sc.sfx(168, 'thud', f0=180, gain=.9)
sc.cut(158, -.3, 1.2, 400, 6)
sc.cut(169, .5, 1.2, 280, -2)
# meanwhile g3 snatches Chhoti from behind
walk(g3, 150, 170, -7.0, -2.6, R, step=4, run=True)
k(chhoti, 168, 'stand', -2.0, face=R)
k(chhoti, 172, 'stagger', -2.0, face=Lf, ease='snap')
k(g3, 174, 'grab', -2.45, face=R, ease='snap')
k(g3, 182, 'lift', -2.5, face=R, ease='io')
sc.sfx(172, 'whoosh', dur=.2, f0=400, f1=1500, gain=.5)
# Chhoti hangs from g3's hand while he carries her off
def hang(child, carrier, f0, f1, step=2, pose='kick_dangle'):
    for f in range(int(f0), int(f1) + 1, step):
        hx, hy = carrier.joints(f)['L']
        k(child, f, pose, hx, hy - .72 * child.scale, face=carrier.state(f)[2] * -1, ease='lin')
k(g3, 190, 'lift', -2.5, face=R)
walk(g3, 192, 260, -2.5, 6.0, R, step=6, L=(.30, .55), eL='down')
sc.cut(173, -2.3, 1.2, 360, -6)
# Tilli turns to save her: the Mask whistles, PAHAAD lands
k(tilli, 178, 'kick', -.85, face=R)
k(tilli, 182, 'guard', -.9, face=Lf, ease='snap')
walk(tilli, 184, 196, -.9, -1.9, Lf, step=3, run=True)
k(giant, 0, 'stand', 12.0, face=Lf, sword=True, sw=-70)
k(giant, 186, 'tuck', 1.0, 6.0, face=Lf, ease='step')
k(giant, 194, 'land', -2.8, face=Lf, ease='in')
k(giant, 200, 'stand', -2.8, face=Lf, ease='io', sw=-70)
sc.add_fx(Smoke(194, (-2.8, 0), size=1.2, dur=26, seed=194))
sc.add_fx(Debris(194, (-2.8, .05), n=20, seed=195, spread=1.2))
sc.add_fx(Flash(194, 2, 'invert'))
sc.shake(194, 18, 70)
sc.sfx(186, 'whoosh', dur=.4, f0=1500, f1=200, gain=.8)
sc.sfx(194, 'boom', gain=1.0, verb=.5)
sc.sfx(194, 'crunch', gain=.7)
k(tilli, 196, 'guard', -1.9, face=Lf, ease='out')
k(tilli, 198, 'stagger', -1.75, face=Lf, ease='snap')
# backhand: hero beaten #1
k(giant, 202, 'bh_wind', -2.8, face=Lf, ease='io')
k(giant, 207, 'bh_hit', -2.75, face=Lf, ease='snap')
k(giant, 214, 'bh_hit', -2.75, face=Lf)
k(giant, 222, 'stand', -2.8, face=Lf, sw=-70)
k(tilli, 206, 'stagger', -1.75, face=Lf)
k(tilli, 209, 'hit_fly', -.7, 1.6, face=Lf, ease='snap')
k(tilli, 216, 'hit_fly', 1.2, 1.1, face=Lf, ease='lin')
k(tilli, 220, 'lie_front', 1.8, face=R, ease='in')
k(tilli, 230, 'lie_front', 2.5, face=R, ease='out')
hit_hero(207, (-1.75, 1.3), big=True, dirx=1)
sc.add_fx(Dust(220, (1.8, 0), vx=2.2, n=9, dur=22, seed=220))
sc.add_fx(SpeedLines(208, 10, angle=-6, n=26, alpha=.35))
sc.sfx(220, 'thud', f0=110, gain=.8)
sc.sfx(221, 'skid', dur=.5, gain=.6)
sc.slowmo(207, 212, .22)
sc.cut(186, -1.9, 1.9, 270, -4)
sc.camkey(200, -2.0, 1.9, 290, -6, 'io')
sc.cut(207, -1.6, 1.6, 330, 8)
sc.cut(215, .4, 1.3, 260, 0)
# the Mask leaves with Chhoti; Tilli reaches out (dazed)
k(tilli, 236, 'reach', 2.5, face=Lf, ease='io')
k(tilli, 270, 'reach', 2.5, face=Lf)
walk(mask, 226, 266, 3.2, 8.5, R, step=6)
k(giant, 230, 'stand', -2.8, face=R, ease='step', sw=-70)
walk(giant, 236, 266, -2.8, 6.0, R, step=8)
sc.cut(232, 3.6, .9, 300, -4)
sc.camkey(268, 4.2, 1.0, 330, -2, 'io')
sc.add_fx(Grade(232, 38, 'blur', amount=.55, fade=8))
sc.sfx(234, 'heartbeat', gain=.6)
sc.sfx(252, 'heartbeat', gain=.6)
sc.add_fx(Wedges(264, 6, close=True, angle=-10))

# carry Chhoti (g3 walk is keyed; hang her from his hand)
hang(chhoti, g3, 174, 262, step=2)

# =============================================================== B. THE TOWER (S270-360)
T = 30.0
sc.theme(270, 'dark')
sc.add_fx(Wedges(270, 6, close=False, angle=-10))
sc.add_fx(Tower(270, 30, T + 2.0, w=4.0, h=16, lit=0))
DOOR = sc.add_fx(Door(300, 1000, T + 3.0, numeral='I', w=2.8, h=4.6, open_at=318, open_dur=26, glow=RED, glow_until=331, pairs=((0, .72),)))
k(tilli, 270, 'stagger', T - 2.5, face=R, ease='step')
walk(tilli, 272, 300, T - 2.5, T - .2, R, step=7)
k(tilli, 306, 'stand', T - .1, face=R, sw=-75)
k(tilli, 316, 'guard', T, face=R, ease='snap')
sc.sfx(316, 'shing', dur=.7, gain=.5, verb=.4)
sc.cut(270, T, 3.5, 150, 0)
sc.camkey(298, T + .6, 2.6, 190, 0, 'io')
sc.cut(300, T + 1.5, 1.8, 230, 0)
sc.sfx(318, 'scrape', dur=1.0, gain=.45)
sc.sfx(320, 'boom', f0=50, gain=.6, verb=.6)
# PAHAAD steps out of Door I
k(giant, 266, 'stand', 6.0, face=R, sw=-70)
k(giant, 330, 'stand', T + 3.1, face=Lf, ease='step', sw=-70)
walk(giant, 334, 352, T + 3.1, T + 2.2, Lf, step=9)
k(giant, 356, 'roar', T + 2.2, face=Lf, ease='snap')
k(giant, 370, 'roar', T + 2.2, face=Lf)
k(giant, 376, 'stand', T + 2.2, face=Lf, sw=-70)
giant.tremble.append((356, 370, .02))
sc.cut(330, T + 2.4, 2.2, 230, -8)
sc.camkey(352, T + 2.2, 2.4, 260, -10, 'io')
sc.add_fx(Text(340, 34, 'DOOR  I', y=H * .24, size=60, color='#d9a521', fade=5))
sc.add_fx(Text(342, 32, 'PAHAAD', y=H * .24 + 120, size=130, color='#ffffff', fade=5))
sc.sfx(356, 'taiko', gain=1.0, verb=.6)
sc.sfx(356, 'boom', gain=.9, verb=.6)
sc.sfx(357, 'riser', dur=.5, gain=.5)
sc.shake(356, 16, 30)

# =============================================================== C. THE FIGHT (S376-...)
sc.theme(376, 'light')
GX = T + 2.2
# R1: slashes do nothing
walk(tilli, 376, 386, T, T + .55, R, step=3, run=True)
k(tilli, 388, 'windup_h', T + .6, face=R, ease='snap')
k(tilli, 392, 'slash_h', T + .85, face=R, ease='snap')
tilli.trails.append((388, 392))
spark_hit(392, (GX - .55, .95), 330)
k(tilli, 396, 'windup_h', T + .8, face=R, ease='snap')
k(tilli, 400, 'slash_h', T + .9, face=R, ease='snap')
tilli.trails.append((396, 400))
spark_hit(400, (GX - .5, 1.3), 300)
sc.sfx(388, 'whoosh', dur=.2, f0=500, f1=3000, gain=.7)
sc.sfx(396, 'whoosh', dur=.2, f0=500, f1=3000, gain=.7)
k(giant, 396, 'stand', GX, face=Lf, sw=-70, head=30)
k(giant, 404, 'bh_wind', GX, face=Lf, ease='io')
k(giant, 409, 'bh_hit', GX - .1, face=Lf, ease='snap')
k(giant, 418, 'stand', GX, face=Lf, sw=-70)
k(tilli, 406, 'slash_h', T + .9, face=R)
k(tilli, 410, 'hit_fly', T - .3, 1.5, face=R, ease='snap')
k(tilli, 418, 'hit_fly', T - 1.8, 1.0, face=R, ease='lin')
k(tilli, 422, 'lie', T - 2.4, face=R, ease='in')
k(tilli, 430, 'lie', T - 2.9, face=R, ease='out')
hit_hero(409, (T + .9, 1.25), dirx=-1)
sc.add_fx(Dust(422, (T - 2.4, 0), vx=-2, n=8, dur=20, seed=422))
sc.sfx(422, 'thud', f0=110, gain=.8)
sc.cut(376, T + .9, 1.6, 260, 4)
sc.cut(392, GX - .7, 1.2, 520, -8)
sc.cut(397, T + 1.0, 2.2, 230, 0)
sc.cut(410, T - .8, 1.5, 250, -4)
# R2: gets up, dodges the slam, combo, gets kicked
k(tilli, 436, 'kneel_hurt', T - 2.8, face=R, ease='io')
k(tilli, 446, 'stagger', T - 2.7, face=R, ease='io')
k(tilli, 452, 'guard', T - 2.6, face=R, ease='snap')
walk(giant, 426, 450, GX, T + .3, Lf, step=8)
GX2 = T + .3
k(giant, 456, 'giant_raise', GX2, face=Lf, ease='io')
k(giant, 462, 'giant_raise', GX2, face=Lf)
k(giant, 467, 'giant_slam', GX2 - .1, face=Lf, ease='in')
k(giant, 480, 'giant_slam', GX2 - .1, face=Lf)
giant.trails.append((462, 467))
tip = giant.blade(giant.joints(467))[2]
k(tilli, 462, 'guard', T - 2.6, face=R)
k(tilli, 465, 'hop_back', tip[0] - .6, 1.0, face=R, ease='out')
k(tilli, 469, 'guard_low', tip[0] - 1.0, face=R, ease='in')
sc.add_fx(Smoke(467, (tip[0], 0), size=.9, dur=24, seed=467))
sc.add_fx(Debris(467, (tip[0], .05), n=16, seed=468))
sc.add_fx(Ring(467, (tip[0], .02), dur=9, r1=1.6, flat=.15))
sc.add_fx(Flash(467, 2, 'invert'))
sc.shake(467, 16, 60)
sc.sfx(462, 'whoosh', dur=.35, f0=1200, f1=150, gain=.9)
sc.sfx(467, 'boom', gain=1.0, verb=.4)
sc.sfx(467, 'crunch', gain=.7)
sc.cut(452, T - 1.2, 1.9, 230, 6)
sc.cut(466, tip[0] - .4, 1.0, 330, -6)
# combo on the stuck giant
gj = giant.joints(472)
arm = gj['R']
xa = tip[0] - 1.0
k(tilli, 474, 'dash', xa + 1.2, .56, face=R, ease='lin')
k(tilli, 477, 'slash_h', arm[0] - 1.0, face=R, ease='snap')
tilli.trails.append((474, 477))
spark_hit(477, (arm[0] - .1, arm[1]), 360)
k(tilli, 481, 'rise_slash_w', arm[0] - 1.0, face=R, ease='snap')
k(tilli, 485, 'rise_slash', arm[0] - .9, face=R, ease='snap')
tilli.trails.append((481, 485))
sc.add_fx(Ink(485, (arm[0] + .1, arm[1] + .3), dur=40, n=10, vel=(1, 1.5), spread=.8, emit=3, seed=485))
sc.sfx(485, 'splat', gain=.5)
sc.sfx(481, 'whoosh', dur=.2, f0=500, f1=3000, gain=.7)
k(giant, 486, 'giant_slam', GX2 - .1, face=Lf)
k(giant, 490, 'stand', GX2, face=Lf, ease='snap', sw=-60)
k(giant, 494, 'chamber', GX2 + .1, face=Lf, ease='snap')
k(giant, 498, 'kick', GX2 - .1, face=Lf, ease='snap')
k(giant, 508, 'stand', GX2, face=Lf, ease='io', sw=-70)
k(tilli, 490, 'guard', arm[0] - .9, face=R)
k(tilli, 499, 'hit_fly', arm[0] - 1.9, 1.2, face=R, ease='snap')
k(tilli, 506, 'hit_fly', arm[0] - 3.3, .8, face=R, ease='lin')
k(tilli, 509, 'lie', arm[0] - 3.8, face=R, ease='in')
k(tilli, 516, 'lie', arm[0] - 4.2, face=R, ease='out')
hit_hero(498, (arm[0] - .9, 1.0), dirx=-1)
sc.slowmo(498, 503, .22)
sc.cut(474, arm[0] - .6, 1.3, 380, 5)
sc.cut(486, arm[0] - .6, 1.6, 300, -4)
sc.cut(499, arm[0] - 2.2, 1.4, 280, 6)
TX = arm[0] - 4.2
# R3: grab, lift, slam
k(tilli, 522, 'kneel_hurt', TX, face=R, ease='io')
k(tilli, 536, 'stagger', TX + .1, face=R, ease='io')
walk(giant, 512, 536, GX2, TX + 1.7, Lf, step=8)
k(giant, 541, 'grab', TX + 1.6, face=Lf, ease='snap')
gl = giant.joints(541)['L']
k(tilli, 540, 'stagger', TX + .1, face=R)
k(giant, 552, 'lift', TX + 1.6, face=Lf, ease='io')
k(giant, 560, 'lift', TX + 1.6, face=Lf)
k(giant, 566, 'slam_down', TX + 1.5, face=Lf, ease='in')
k(giant, 580, 'slam_down', TX + 1.5, face=Lf)
for f in range(541, 566, 2):
    hx, hy = giant.joints(f)['L']
    k(tilli, f, 'dangle' if f < 548 else 'kick_dangle', hx, hy - .72, face=R, ease='lin')
sj = giant.joints(566)['L']
k(tilli, 567, 'lie', sj[0], face=R, ease='snap')
k(tilli, 600, 'lie', sj[0], face=R)
tilli.tremble.append((548, 562, .02))
hit_hero(566, (sj[0], .2), big=True, dirx=1)
sc.add_fx(Smoke(566, (sj[0], 0), size=.7, dur=22, seed=566))
sc.add_fx(Debris(566, (sj[0], .05), n=14, seed=567))
sc.sfx(541, 'thud', f0=140, gain=.6)
sc.sfx(548, 'heartbeat', gain=.5)
sc.sfx(560, 'whoosh', dur=.5, f0=900, f1=120, gain=.9)
sc.slowmo(561, 567, .18)
sc.cut(536, TX + .9, 1.6, 300, -5)
sc.cut(548, TX + 1.2, 2.4, 300, 8)
sc.camkey(560, TX + 1.2, 2.5, 330, 10, 'io')
sc.cut(567, sj[0] + .2, .7, 460, -9)
# dazed + flashback (flashback lives at S2000, spliced in by the edit)
sc.add_fx(Grade(568, 30, 'blur', amount=.8, fade=6))
sc.sfx(570, 'heartbeat', gain=.7)
sc.sfx(584, 'heartbeat', gain=.7)
FB = 2000
k(tilli, FB - 1, 'lie', sj[0], face=R)
k(tilli, FB, 'lie', 60.0, face=R, ease='step')
k(tilli, FB + 45, 'lie', 60.0, face=R)
tilli.tremble.append((FB, FB + 45, .006))
k(chhoti, FB - 1, 'stand', 6.0, face=R)
k(chhoti, FB, 'cheer', 61.6, .62, face=Lf, ease='step')
k(chhoti, FB + 6, 'stand', 61.6, face=Lf, ease='in')
k(chhoti, FB + 12, 'cheer', 61.6, .62, face=Lf, ease='out')
k(chhoti, FB + 18, 'stand', 61.6, face=Lf, ease='in')
k(chhoti, FB + 24, 'point', 61.6, face=Lf, ease='snap', sword=False)
k(chhoti, FB + 32, 'point', 61.6, face=Lf, sword=False)
k(chhoti, FB + 36, 'cheer', 61.6, .62, face=Lf, ease='out')
k(chhoti, FB + 42, 'stand', 61.6, face=Lf, ease='in')
sc.cut(FB, 60.8, 1.0, 420, 0)
sc.camkey(FB + 45, 61.2, .9, 540, 0, 'io')
sc.add_fx(Grade(FB, 45, 'memory', amount=1.0, fade=3))
# into the memory: daze -> white bloom -> sepia; out: white bloom -> back to the fight
sc.add_fx(Flash(588, 10, 'white_in'))
sc.add_fx(Flash(FB, 10, 'white'))
sc.add_fx(Flash(FB + 37, 8, 'white_in'))
sc.add_fx(Flash(598, 8, 'white'))
sc.sfx(586, 'riser', dur=.4, gain=.4)
sc.sfx(FB, 'ring', f=1400, dur=1.6, gain=.18, verb=.6)
sc.sfx(FB + 37, 'riser', dur=.3, gain=.35)
sc.sfx(598, 'heartbeat', gain=.9)
# R4: rise, roll under the final blow, climb, stab, Tilli Strike
k(tilli, 604, 'lie', sj[0], face=R)
tilli.tremble.append((598, 606, .015))
sc.cut(598, sj[0] + .3, .4, 620, 6)
k(tilli, 610, 'kneel_hurt', sj[0] + .1, face=R, ease='io')
k(tilli, 618, 'guard_low', sj[0] + .2, face=R, ease='io')
sc.sfx(612, 'shing', dur=.8, gain=.55, verb=.5)
GX3 = TX + 1.5
k(giant, 600, 'stand', GX3, face=Lf, sw=-70)
k(giant, 612, 'giant_raise', GX3, face=Lf, ease='io')
k(giant, 620, 'giant_raise', GX3, face=Lf)
k(giant, 625, 'giant_slam', GX3 - .05, face=Lf, ease='in')
k(giant, 660, 'giant_slam', GX3 - .05, face=Lf)
giant.trails.append((620, 625))
giant.tremble.append((632, 660, .015))
tip2 = giant.blade(giant.joints(625))[2]
# roll forward past the blade, toward the giant
k(tilli, 620, 'guard_low', sj[0] + .2, face=R)
k(tilli, 622, 'tuck', sj[0] + .6, .55, face=R, ease='lin', rot=-120)
k(tilli, 625, 'tuck', sj[0] + 1.1, .5, face=R, ease='lin', rot=-300)
k(tilli, 627, 'land', sj[0] + 1.3, face=R, ease='out')
sc.add_fx(Smoke(625, (tip2[0], 0), size=1.0, dur=26, seed=625))
sc.add_fx(Debris(625, (tip2[0], .05), n=18, seed=626))
sc.add_fx(Flash(625, 2, 'invert'))
sc.shake(625, 16, 60)
sc.sfx(620, 'whoosh', dur=.5, f0=1100, f1=120, gain=.9)
sc.sfx(625, 'boom', gain=1.0, verb=.4)
sc.sfx(625, 'crunch', gain=.7)
sc.slowmo(619, 627, .2)
sc.cut(612, sj[0] + .6, 1.6, 300, -7)
# climb the arm
gj = giant.joints(632)
hand, sh, neck, head = gj['R'], gj['sh'], gj['neck'], gj['head']
k(tilli, 632, 'run_a', hand[0] + .1, hand[1] + .75, face=R, ease='io')
k(tilli, 636, 'run_b', lerp(hand[0], sh[0], .5), lerp(hand[1], sh[1], .5) + .75, face=R, ease='lin')
k(tilli, 640, 'run_a', sh[0], sh[1] + .75, face=R, ease='lin')
k(tilli, 644, 'leap', neck[0] + .3, head[1] + 1.3, face=R, ease='out')
k(tilli, 652, 'stab_down', neck[0] + .2, head[1] + 1.1, face=R, ease='lin')
k(tilli, 655, 'stab_down', neck[0] + .1, neck[1] + .95, face=R, ease='snap')
k(tilli, 668, 'stab_down', neck[0] + .1, neck[1] + .95, face=R)
for f in (632, 636, 640):
    sc.sfx(f, 'step', gain=.5)
sc.sfx(644, 'whoosh', dur=1.2, f0=100, f1=600, gain=.9, verb=.5)
sc.slowmo(645, 654, .18)
sc.add_fx(Ink(655, (neck[0], neck[1] + .1), dur=60, n=30, vel=(.2, 2.4), spread=.8, emit=12, seed=655))
sc.add_fx(Flash(655, 2, 'invert'))
sc.add_fx(Flash(657, 10, 'radial', center=(neck[0], neck[1] + .3), strength=.9))
sc.shake(655, 14, 50)
sc.sfx(655, 'splat', gain=1.0, verb=.4)
sc.sfx(655, 'boom', gain=.9, verb=.5)
sc.sfx(656, 'taiko', gain=.9, verb=.5)
sc.cut(630, hand[0] + 1.0, 2.0, 260, 4)
sc.cut(644, neck[0], head[1] + .8, 320, -8)
sc.camkey(654, neck[0] + .2, head[1] + .4, 400, -10, 'io')
# giant thrashes, throws him off; turns and charges; Tilli Strike through the legs
k(giant, 662, 'roar', GX3, face=Lf, ease='snap')
k(giant, 676, 'roar', GX3, face=Lf)
giant.tremble.append((662, 676, .03))
k(tilli, 672, 'stab_down', neck[0] + .1, neck[1] + 1.0, face=R)
k(tilli, 677, 'hit_fly', GX3 + 1.4, 2.6, face=R, ease='snap')
k(tilli, 684, 'tuck', GX3 + 2.6, 1.6, face=R, ease='lin', rot=-200)
k(tilli, 688, 'land', GX3 + 3.0, face=Lf, ease='out')
k(tilli, 698, 'low_stance', GX3 + 3.0, face=Lf, ease='io')
sc.add_fx(Dust(688, (GX3 + 3.0, 0), vx=2, n=6, dur=16, seed=688))
sc.sfx(662, 'boom', f0=55, gain=.8, verb=.6)
sc.sfx(677, 'whoosh', dur=.4, f0=300, f1=1200, gain=.7)
sc.sfx(688, 'thud', f0=100, gain=.6)
k(giant, 684, 'stand', GX3, face=Lf, sw=-70)
k(giant, 686, 'stand', GX3, face=R, ease='step', sw=-70)
walk(giant, 694, 712, GX3, GX3 + 1.4, R, step=6, run=True)
k(giant, 714, 'giant_raise', GX3 + 1.55, face=R, ease='snap')
k(giant, 717, 'giant_raise', GX3 + 1.6, face=R)
sc.cut(662, GX3 + .6, 2.6, 230, 6)
sc.cut(688, GX3 + 2.2, 1.4, 300, -5)
sc.cut(700, GX3 + 3.0, .9, 600, -8)
sc.camkey(712, GX3 + 2.9, .9, 680, -10, 'io')
sc.sfx(700, 'heartbeat', gain=.8)
sc.sfx(700, 'riser', dur=.5, gain=.6)
# TILLI STRIKE
SX = GX3 + 3.0
k(tilli, 714, 'low_stance', SX, face=Lf)
k(tilli, 716, 'dash', SX - 1.6, .5, face=Lf, ease='lin')
k(tilli, 718, 'dash', SX - 3.4, .5, face=Lf, ease='lin')
k(tilli, 722, 'follow', SX - 4.4, face=Lf, ease='out')
tilli.ghosts.append((714, 724))
sc.add_fx(SpeedLines(713, 9, angle=0, n=48, alpha=.7))
sc.add_fx(Flash(716, 2, 'invert'))
sc.add_fx(Flash(718, 10, 'radial', center=(GX3 + 1.6, 1.0), strength=1.0))
sc.add_fx(SlashLine(716, 26, (SX + .2, .6), (SX - 4.6, .5), width=.06))
sever(sc, giant, 718, 'F', vel=(-.8, 1.6), spin=300)
sc.add_fx(Dust(722, (SX - 4.4, 0), vx=-2.5, n=9, dur=20, seed=722))
sc.shake(716, 12, 44)
sc.sfx(714, 'whoosh', dur=.18, f0=800, f1=5000, gain=1.0)
sc.sfx(716, 'shing', gain=.8, verb=.3)
sc.sfx(716, 'boom', dur=.5, gain=.9, verb=.1)
sc.sfx(722, 'ring', dur=2.2, gain=.3)
sc.cut(713, GX3 + 1.6, 1.4, 230, 0)
# freeze... then the mountain falls
k(giant, 740, 'giant_raise', GX3 + 1.6, face=R)
k(giant, 748, 'kneel_giant', GX3 + 1.7, face=R, ease='in')
k(giant, 770, 'kneel_giant', GX3 + 1.7, face=R)
k(giant, 784, 'lie_front', GX3 + 2.6, face=R, ease='in')
giant.tremble.append((740, 748, .02))
sc.add_fx(Ink(742, (GX3 + 1.75, .9), dur=60, n=30, vel=(.3, 1.6), spread=.6, emit=20, seed=742))
sc.add_fx(Ink(742, (GX3 + 1.45, .9), dur=60, n=24, vel=(-.3, 1.6), spread=.6, emit=20, seed=743))
sc.add_fx(Smoke(748, (GX3 + 1.7, 0), size=.8, dur=20, seed=748))
sc.add_fx(Smoke(784, (GX3 + 3.0, 0), size=1.5, dur=34, seed=784))
sc.add_fx(Debris(784, (GX3 + 3.0, .05), n=22, seed=785, spread=1.6))
sc.shake(748, 10, 30)
sc.shake(784, 20, 70)
sc.sfx(742, 'splat', gain=.8, verb=.4)
sc.sfx(748, 'boom', f0=60, gain=.9, verb=.5)
sc.sfx(784, 'boom', gain=1.0, verb=.7)
sc.sfx(784, 'crunch', gain=.8)
sc.slowmo(776, 790, .4)
sc.cut(724, GX3 - .2, 1.4, 210, 3)
sc.camkey(760, GX3 - .1, 1.5, 230, 2, 'io')
sc.cut(776, GX3 + 1.6, 1.6, 250, -5)
# =============================================================== D. CLIFFHANGER
k(tilli, 760, 'follow', SX - 4.4, face=Lf)
k(tilli, 790, 'stagger', SX - 4.4, face=R, ease='io')
k(tilli, 806, 'kneel_hurt', SX - 4.3, face=R, ease='io')
k(tilli, 830, 'kneel_hurt', SX - 4.3, face=R)
tilli.tremble.append((800, 830, .006))
sc.cut(796, SX - 3.6, 1.2, 380, 4)
# door II
D2 = 48.0
sc.add_fx(Door(820, 200, D2, numeral='II', w=2.4, h=4.2, open_at=826, open_dur=40, glow=RED, pairs=((-.45, .42), (.5, .47))))
sc.cut(820, D2, 2.2, 300, 0)
sc.camkey(860, D2, 2.2, 360, 0, 'io')
sc.sfx(826, 'scrape', dur=1.2, gain=.4)
sc.sfx(840, 'drone', dur=1.5, gain=.5, verb=.4)
# the Mask watches from a balcony
k(mask, 266, 'stand', 8.5, face=R, sword=False)
k(mask, 866, 'stand', 70.0, 6.0 + HIP['stand'] * 1.08, face=Lf, ease='step', sword=False)
k(mask, 880, 'stand', 70.0, 6.0 + HIP['stand'] * 1.08, face=Lf, sword=False, head=10)
mask.tremble.append((872, 900, .01))   # laughing


class Ledge(FX):
    layer = 0

    def draw(self, c, f, s):
        c.drawRect(skia.Rect(68.8, 5.6, 71.4, 6.0), fill_paint(col('#2c2c2c')))
        c.drawRect(skia.Rect(68.8, 0, 69.1, 5.6), fill_paint(col('#3a3a3a')))


sc.add_fx(Ledge(866, 60))
sc.cut(866, 70.0, 6.6, 360, -6)
# end on the four eyes, fade to the 'Part 2' card
CARD = 856
END = CARD + 84
sc.add_fx(EndCard(CARD, END - CARD + 10, [
    ('PART 2', 150, '#ffffff', .42, 0),
    ('TOMORROW  ·  7:30 PM', 84, '#ffffff', .42 + .07, 6),
    ('Follow to not miss it', 56, '#d9a521', .60, 18),
    ('@tillimaan', 48, '#9a9a9a', .65, 24),
]))
sc.sfx(CARD + 12, 'taiko', gain=1.0, verb=.6)

# =============================================================== EDIT + MUSIC
import s1lib
ep = s1lib.Ep(1, 'PAHAAD', sc=sc, tilli=tilli)
ep.fight_round(152, tilli, g2, seconds=7, hero_hits=0, seed=11)
ep.fight_round(452, tilli, giant, seconds=10, hero_hits=1, seed=12)
sc.edit(s1lib.build_clips([(0, 598), (FB, FB + 45), (598, END)], ep.inserts, []))
sc._build_map()
sc.frames = int(sc.length)
# cold open punch: flash card
sc.sfx(0, 'wind', dur=80, gain=.12, verb=0)


def om(s):
    """Output seconds of story frame s in the main run (last occurrence)."""
    return max(sc.outs_of(s)) / FPS


SECTIONS = [
    (om(0), om(96), 'calm'),
    (om(96), om(120), 'tension'),
    (om(120), om(186), 'fight'),
    (om(186), om(232), 'boss'),
    (om(232), om(270), 'sad'),
    (om(270), om(330), 'tension'),
    (om(330), om(567), 'boss'),
    (om(567), om(604), 'sad'),
    (om(604), om(700), 'heroic'),
    (om(700), om(722), 'tension'),
    (om(722), om(776), 'silence'),
    (om(776), om(820), 'heroic'),
    (om(820), om(CARD + 10), 'tension'),
    (om(CARD + 10), sc.frames / FPS, 'sting'),
]
for _at, _s0, _s1, _m in ep.inserts:
    _o = sc.outs_of(_s0)[0] / FPS
    SECTIONS = s1lib.overlay(SECTIONS, _o, _o + (_s1 - _s0) / FPS, _m)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'sheet'
    print('output frames', sc.frames, 'seconds', round(sc.frames / FPS, 1))
    if mode == 'sheet':
        frames = [int(a) for a in sys.argv[2:]] or list(range(0, sc.frames, 30))
        sc.contact_sheet(frames, 'out/ep01_sheet.png', cols=8, scale=.18)
    else:
        score = music.build(SECTIONS, sc.frames / FPS + 1)
        sfx.mix(sc.audio_out(), sc.frames, FPS, 'out/ep01.wav', music=score)
        if mode == 'video':
            render_parallel('ep01', sc, 'out/final/S1E01_PAHAAD.mp4', 'out/ep01.wav', workers=7)
            print('done')
