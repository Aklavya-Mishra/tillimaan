"""TILLIMAAN S1E10 - MUKHAUTA (The Mask). Season 1 finale.
The Mask fights. He knows every move, even BIJLI. Tilli's last strike breaks the mask: it is his father.
Tilli refuses to become him, frees Chhoti, and the tower falls. Hook: a grey swordsman picks up the broken mask.
"""
from s1lib import *

ep = Ep(10, 'MUKHAUTA')
sc = ep.sc
k, T = ep.k, ep.tilli
T.dual = True
Mk = ep.char('mask', CHAR, mask=True, scale=1.08)
chh = ep.char('chhoti', LILAC, sword=False, scale=.62)
grey = ep.char('grey', col('#9a9a9a'), eyes=col('#e9e5dc'), hidden_until=10 ** 6)
MX = 4.0
WALLX = 6.6

sc.theme(0, 'dark')
sc.add_fx(Block(0, 10 ** 6, [(-8, 0, 12, 9, '#2b2622'), (-1.2, 0, 4.8, 6.4, '#3a3128')]))
CH_CUT = [10 ** 6]
sc.add_fx(Chain(0, 10 ** 6, lambda f: (chh.joints(f)['B'], (WALLX, .15)) if f < CH_CUT[0] else None))

# ------------------------------------------------------------------ 1. the top of the tower
ep.title_card(dark=True)
k(chh, 0, 'sit', WALLX - .8, face=Lf)
k(Mk, 0, 'stand', MX, face=Lf, sw=-80, sword=False)
ep.walk(T, 0, 36, -2.0, .6, R, step=7)
k(T, 42, 'guard', .7, face=R, ease='io')
sc.cut(0, 1.6, 1.8, 170, 0)
sc.camkey(40, 2.4, 1.7, 190, 0, 'io')
sc.add_fx(Bubble(30, 22, chh, 'BHAIYA!', size=90, up=190))
k(Mk, 54, 'pull_sword', MX, face=Lf, ease='io')
k(Mk, 64, 'guard', MX, face=Lf, ease='snap')
sc.sfx(60, 'shing', dur=1.0, gain=.7, verb=.5)
sc.cut(52, MX - .3, 1.6, 330, 0)
sc.add_fx(Bubble(66, 28, Mk, 'SHOW ME WHAT I MADE.', size=70, up=240))
ep.boss_card(96, 'X', 'MUKHAUTA')
sc.cut(94, MX - 1.4, 1.5, 230, 0)

# ------------------------------------------------------------------ 2. he knows everything (beaten #1)
ep.walk(T, 110, 118, .7, MX - 1.4, R, step=2, run=True)
fe, xt, xm = ep.exchange(122, T, Mk, MX - 1.25, MX, 6, gap=7, start=0, freqs=(540, 600, 500, 660))
for i, f in enumerate(range(122, fe, 14)):
    sc.cut(f, (xt + xm) / 2, 1.3, 300 + 30 * (i % 2), 5 if i % 2 else -5)
FD = fe + 2
k(Mk, FD, 'windup_h', xm, face=Lf, ease='snap')
k(Mk, FD + 4, 'slash_h', xm - .2, face=Lf, ease='snap')
Mk.trails.append((FD, FD + 4))
k(T, FD + 3, 'parry_mid', xt, face=R, ease='snap')
ep.clash(FD + 4, Mk, T, big=True, freq=460)
lj = T.joints(FD + 4)
T.dual = (lambda t: t < FD + 4 or t >= 20000)
T.dual_until = FD + 4
sc.add_fx(Limb(FD + 4, [lj['L']], PURPLE, 0, vel=(-1.6, 3.8), spin=800, bleed=False,
               weapon_j=dict(swa=lj['swa'] + 28, s=1.0, weapon='katana', sword=True)))
k(Mk, FD + 9, 'rise_slash', xm - .3, face=Lf, ease='snap')
ep.hurt(FD + 9, (xt + .1, 1.1), cut=True, dirx=-1)
X1 = ep.knock(T, FD + 12, xt, R, dist=2.0)
k(Mk, FD + 22, 'guard', xm - .3, face=Lf, ease='io')
sc.slowmo(FD + 3, FD + 10, .3)
sc.cut(FD, (xt + xm) / 2, 1.3, 330, 0)
sc.cut(FD + 12, X1 + 1.0, 1.3, 240, -5)

# ------------------------------------------------------------------ 3. BIJLI against BIJLI (beaten #2)
g = ep.getup(T, FD + 26, X1, R)
FB = g + 10
ep.bijli(T, FB, X1, xm + .8)
ep.bijli(Mk, FB, xm - .3, X1 - .8)
sc.add_fx(Sparks(FB + 2, ((X1 + xm) / 2, .9), n=26, dur=9, seed=FB))
sc.sfx(FB + 2, 'swordhit', f=440, gain=1.0)
sc.slowmo(FB, FB + 6, .2)
sc.cut(FB - 4, (X1 + xm) / 2, 1.2, 200, 0)
TX = xm + 1.1
k(T, FB + 22, 'follow', TX, face=R)
ep.hurt(FB + 22, (TX, 1.1), big=True, cut=True, dirx=1)
k(T, FB + 28, 'kneel_hurt', TX, face=R, ease='in')
k(T, FB + 40, 'lie_front', TX + .4, face=R, ease='in')
MXX = X1 - 1.1
k(Mk, FB + 26, 'follow', MXX, face=Lf)
k(Mk, FB + 40, 'guard', MXX, face=R, ease='io')
sc.add_fx(Bubble(FB + 42, 30, Mk, 'I TAUGHT YOUR GURU.', size=72, up=240))
sc.cut(FB + 22, TX, 1.1, 300, 6)
sc.cut(FB + 40, MXX + 1.0, 1.4, 230, 0)
sc.add_fx(Grade(FB + 40, 40, 'blur', amount=.5, fade=8))
sc.sfx(FB + 44, 'heartbeat', gain=.9)

# ------------------------------------------------------------------ 4. the ribbon -> the mask breaks
FR = FB + 76
TX += .4
k(T, FR, 'lie_front', TX, face=R)
k(T, FR + 12, 'kneel_hurt', TX, face=Lf, ease='io')
k(T, FR + 22, 'low_stance', TX, face=Lf, ease='io')
hj = T.joints(FR + 16)
sc.cut(FR + 6, hj['R'][0], hj['R'][1] + .1, 900, 0)
sc.add_fx(Bubble(FR + 2, 18, chh, 'BHAIYA, GET UP!', size=70, up=190))
k(chh, FR, 'stand', WALLX - .8, face=Lf, ease='io')
sc.sfx(FR + 14, 'ring', f=1700, dur=1.2, gain=.25, verb=.6)
F4 = FR + 34
k(Mk, F4 - 6, 'low_stance', MXX, face=R, ease='io')
ep.walk(Mk, FR + 4, F4 - 8, MXX, MXX, R, step=8, sound=False)
ep.bijli(T, F4, TX, MXX - 1.2)
hp = Mk.joints(F4 + 3)['head']
Mk.mask = (lambda t: not (F4 + 3 <= t < 20000))
hr = LEN['head'] * (Mk.scale ** .7)
sc.add_fx(Limb(F4 + 3, [(hp[0], hp[1] + .001)], CHAR, 0, vel=(-1.4, 3.0), spin=600, bleed=False,
               head=(hp, hr, dict(face=R, mask=True, eyes=None, s=Mk.scale))))
sc.add_fx(Sparks(F4 + 3, hp, n=18, dur=8, seed=F4))
sc.add_fx(Flash(F4 + 4, 14, 'radial', center=hp))
sc.sfx(F4 + 3, 'crunch', gain=.8)
sc.sfx(F4 + 3, 'swordhit', f=700, gain=.8)
k(Mk, F4 + 6, 'stagger', MXX + .1, face=R, ease='snap')
k(Mk, F4 + 26, 'stand', MXX + .1, face=Lf, ease='io', sw=-80)
sc.slowmo(F4 + 1, F4 + 8, .2)
sc.cut(F4 - 6, MXX + .4, 1.6, 230, 0)
sc.cut(F4 + 10, MXX + .1, 1.7, 480, 0)
sc.camkey(F4 + 40, MXX + .1, 1.7, 560, 0, 'io')
sc.add_fx(Text(F4 + 30, 30, 'FATHER?', y=H * .72, size=120, color='#ffffff', fade=4))
sc.sfx(F4 + 28, 'drone', dur=1.5, gain=.6, verb=.6)
sc.sfx(F4 + 30, 'boom', f0=40, dur=1.6, gain=.7, verb=.8)
FF = F4 + 62
sc.add_fx(Bubble(FF, 22, Mk, 'I BUILT THIS TOWER...', size=72, up=240))
sc.add_fx(Bubble(FF + 22, 22, Mk, '...TO FORGE YOU, MY SON.', size=66, up=240))
sc.add_fx(Bubble(FF + 46, 24, Mk, 'NOW TAKE MY PLACE.', size=72, up=240))
k(Mk, FF + 42, 'stand', MXX + .1, face=R, ease='io', sword=False, R=(.3, .2))
sc.cut(FF, MXX + .6, 1.6, 300, 0)
TE = MXX - 1.4
k(T, F4 + 8, 'follow', TE, face=Lf)
k(T, FF + 30, 'guard', TE, face=R, ease='io')

# ------------------------------------------------------------------ 5. "I AM NOT YOU." free Chhoti, the tower falls
FN = FF + 72
k(T, FN, 'stand', TE, face=R, ease='io', sw=-80)
sc.add_fx(Bubble(FN + 2, 26, T, 'I AM NOT YOU.', size=82, up=220))
sc.cut(FN, TE + .5, 1.4, 330, 0)
ep.walk(T, FN + 30, FN + 50, TE, WALLX - 1.6, R, step=4, run=True)
FC = FN + 54
k(T, FC - 3, 'windup_h', WALLX - 1.5, face=R, ease='snap')
k(T, FC, 'overhead_mid', WALLX - 1.3, face=R, ease='snap')
CH_CUT[0] = FC
ep.spark(FC, (WALLX - .4, .15), 640)
k(chh, FC + 4, 'cheer', WALLX - .8, .62, face=Lf, ease='out')
k(chh, FC + 12, 'stand', WALLX - 1.0, face=Lf, ease='in')
sc.cut(FN + 30, WALLX - 1.6, 1.3, 260, 0)
# the tower shakes apart
FQ = FC + 16
for i in range(6):
    sc.shake(FQ + i * 10, 12, 50)
    sc.add_fx(Debris(FQ + i * 10, (MXX + i * .8 - 1, 6.5), n=14, seed=FQ + i, spread=1.4))
    sc.sfx(FQ + i * 10, 'boom', f0=45, dur=.8, gain=.8, verb=.6)
sc.add_fx(Crack(FQ, 400, MXX, size=2.0))
sc.add_fx(Smoke(FQ + 30, (MXX + .1, 0), size=1.8, dur=60, seed=FQ))
k(Mk, FQ + 6, 'kneel_hurt', MXX + .1, face=R, ease='io', sword=False)
k(Mk, FQ + 60, 'kneel_hurt', MXX + .1, face=R, sword=False)
sc.add_fx(Bubble(FQ + 8, 22, Mk, 'GO.', size=84, up=200))
ep.walk(T, FQ + 14, FQ + 44, WALLX - 1.3, -4.0, Lf, step=4, run=True)
ep.walk(chh, FQ + 14, FQ + 44, WALLX - 1.0, -3.4, Lf, step=4, run=True, sword=False)
sc.cut(FQ, MXX + 1.0, 2.6, 190, 4)
sc.camkey(FQ + 44, MXX - 1.4, 2.4, 170, -4, 'io')
# outside: the tower collapses at dawn
FO = FQ + 50
OX = 100.0
sc.theme(FO, 'light')
tw = sc.add_fx(Tower(FO, 200, OX + 4, w=3.0, h=14, lit=10))
sc.add_fx(Smoke(FO + 10, (OX + 4, 0), size=3.0, dur=80, seed=FO))
sc.add_fx(Debris(FO + 6, (OX + 4, 4), n=40, seed=FO, spread=3))
sc.shake(FO, 40, 60)
sc.sfx(FO, 'boom', gain=1.0, verb=.9)
sc.sfx(FO + 12, 'crunch', gain=1.0)
k(T, FO - 1, 'run_a', OX - 2.5, face=Lf, ease='step')
ep.walk(T, FO, FO + 24, OX - 2.5, OX - 5.5, Lf, step=4, run=True)
k(chh, FO - 1, 'run_a', OX - 2.0, .5, face=Lf, ease='step', sword=False)
ep.walk(chh, FO, FO + 24, OX - 2.0, OX - 5.0, Lf, step=4, run=True, sword=False)
k(T, FO + 34, 'stand', OX - 5.6, face=R, ease='io', sw=-80)
k(chh, FO + 34, 'stand', OX - 5.1, face=R, ease='io', sword=False)
sc.cut(FO, OX + 1, 4.0, 120, 0)
sc.camkey(FO + 40, OX - 2.2, 3.2, 130, 0, 'io')


class Fall(FX):
    """Sinks the tower into the ground (draw a cover over it as it drops)."""
    layer = 0

    def draw(self, c, f, s):
        u = min(1, max(0, (f - FO) / 50)) ** 2
        tw.h = 14 * (1 - u)


sc.add_fx(Fall(FO, 200))
sc.add_fx(Text(FO + 44, 40, 'SEASON 1  ·  THE END', y=H * .22, size=74, color='#1c1c1c', fade=6))

# ------------------------------------------------------------------ 6. hook: the grey swordsman and the broken mask
FH = FO + 90
GX = 300.0
sc.theme(FH, 'dark')
sc.add_fx(Block(FH, 100, [(GX - .2, .005, GX + .05, .09, '#e9e5dc'), (GX + .1, .005, GX + .3, .06, '#e9e5dc')], layer=1))
sc.add_fx(Smoke(FH, (GX, 0), size=1.0, dur=60, seed=FH))
grey.visible = (FH, FH + 200)
ep.walk(grey, FH, FH + 24, GX + 2.4, GX + .4, Lf, step=8)
k(grey, FH + 32, 'kneel_hurt', GX + .3, face=Lf, ease='io')
k(grey, FH + 46, 'kneel_hurt', GX + .3, face=Lf, R=(.3, -.2))
sc.cut(FH, GX + .6, .6, 360, 0)
sc.camkey(FH + 46, GX + .3, .7, 420, 0, 'io')
sc.sfx(FH + 32, 'drone', dur=1.5, gain=.6, verb=.6)
END = ep.end_card(FH + 56, lines=[
    ('SEASON 2?', 150, '#ffffff', .38, 0),
    ('COMMENT  "SEASON 2"', 84, '#ffffff', .45, 6),
    ('if you want it', 60, '#ffffff', .50, 10),
    ('Follow to not miss it', 56, '#d9a521', .58, 18),
    ('@tillimaan', 48, '#9a9a9a', .63, 24),
])

# ------------------------------------------------------------------ extra fight rounds
import os as _os
if not _os.environ.get('SHORT'):   # SHORT=1 renders the trimmed cut without filler rounds
    ep.fight_round(fe, T, Mk, seconds=10, theme='dark', hero_hits=1, seed=101)
    ep.fight_round(g, T, Mk, seconds=8, theme='dark', hero_hits=2, seed=102)

ep.finish([(0, 'tension'), (94, 'boss'), (110, 'fight'), (FB + 30, 'sad'), (FR + 12, 'heroic'),
           (F4 + 10, 'silence'), (FF, 'sad'), (FN + 30, 'heroic'), (FO + 34, 'calm'), (FH, 'tension'),
           (FH + 56, 'sting')], end=END)
