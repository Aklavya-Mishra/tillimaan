"""TILLIMAAN S1E9 - SENAPATI (The General).
Door IX: the Mask's right hand, a red-sashed duelist. A fast duel in the rain, two passing strikes.
The first pass drops Tilli. The second takes the general apart. Cliff: Door X - Chhoti beside the Mask.
"""
from s1lib import *

ep = Ep(9, 'SENAPATI')
sc = ep.sc
k, T = ep.k, ep.tilli
T.dual = True
S = ep.char('senapati', CHAR, eyes=RED)
S.ribbon = col('#c0281e')
mask = ep.char('mask', CHAR, sword=False, mask=True, scale=1.08, hidden_until=10 ** 6)
chh = ep.char('chhoti', LILAC, sword=False, scale=.62, hidden_until=10 ** 6)

sc.theme(0, 'dark')
sc.add_fx(Rain(0, 2000, n=120, slant=.18, alpha=.3))
sc.sfx(0, 'wind', dur=30, gain=.2)


def lightning(f, s=1.0):
    sc.add_fx(Flash(f, 4, 'white', strength=.6 * s))
    sc.sfx(f, 'boom', f0=45, dur=1.6, gain=.8 * s, verb=.8)


# ------------------------------------------------------------------ 1. the general waits
ep.title_card(dark=True)
SX = 5.0
k(S, 0, 'stand', SX, face=Lf, sw=-80)
ep.walk(T, 0, 40, -1.2, 1.2, R, step=7)
k(T, 46, 'stand', 1.3, face=R, ease='io', sw=-80)
sc.add_fx(Bubble(44, 30, S, 'NO ONE PASSES ME.', size=74, up=230))
sc.cut(0, 1.8, 1.6, 200, 0)
sc.camkey(40, 3.0, 1.6, 210, 0, 'io')
sc.cut(42, SX - .3, 1.6, 330, 0)
lightning(76)
ep.boss_card(76, 'IX', 'SENAPATI')
k(T, 80, 'low_stance', 1.3, face=R, ease='snap')
k(S, 80, 'low_stance', SX, face=Lf, ease='snap')
sc.cut(76, 3.1, 1.3, 190, 0)
sc.sfx(80, 'shing', dur=.8, gain=.6, verb=.5)

# ------------------------------------------------------------------ 2. charge, clash, a storm of steel
ep.walk(T, 92, 102, 1.3, 2.6, R, step=2, run=True)
ep.walk(S, 92, 102, SX, 3.7, Lf, step=2, run=True)
k(T, 106, 'slash_h', 2.75, face=R, ease='snap')
k(S, 106, 'slash_h', 3.55, face=Lf, ease='snap')
T.trails.append((102, 106)); S.trails.append((102, 106))
ep.clash(106, T, S, big=True, freq=440)
sc.add_fx(Ring(106, (3.15, 1.1), dur=12, r1=2.6, flat=1.0))
lightning(106, .6)
sc.slowmo(103, 112, .2)
sc.cut(92, 3.15, 1.4, 230, 0)
sc.cut(104, 3.15, 1.2, 380, 6)
fe, xt, xs = ep.exchange(116, T, S, 2.75, 3.55, 8, gap=6, start=0, freqs=(520, 610, 480, 660, 560))
for i, f in enumerate(range(116, fe, 12)):
    sc.cut(f, 3.15 + (.2 if i % 2 else -.2), 1.2, 300 + 40 * (i % 2), 6 if i % 2 else -6)
# the general breaks through: cut + kick (beaten #1)
FC = fe + 2
k(S, FC, 'windup_h', xs, face=Lf, ease='snap')
k(T, FC + 2, 'parry_high', xt, face=R, ease='snap')
k(S, FC + 4, 'rise_slash_w', xs - .1, face=Lf, ease='snap')
k(S, FC + 7, 'rise_slash', xs - .2, face=Lf, ease='snap')
S.trails.append((FC + 4, FC + 7))
ep.hurt(FC + 7, (xt + .1, 1.0), cut=True, dirx=-1)
k(S, FC + 10, 'chamber', xs - .2, face=Lf, ease='snap')
k(S, FC + 13, 'kick', xs - .3, face=Lf, ease='snap')
k(T, FC + 9, 'stagger', xt, face=R, ease='snap')
X1 = ep.knock(T, FC + 13, xt, R, dist=2.0)
k(S, FC + 26, 'guard', xs - .2, face=Lf, ease='io')
sc.slowmo(FC + 6, FC + 9, .3)
sc.cut(FC - 2, (xt + xs) / 2, 1.3, 300, 0)
sc.cut(FC + 14, X1 + 1.0, 1.2, 230, -5)
sc.add_fx(Bubble(FC + 30, 20, S, 'WEAK.', size=84, up=230))
g = ep.getup(T, FC + 34, X1, R)

# ------------------------------------------------------------------ 3. first pass: Tilli falls (beaten #2)
P1 = g + 16
A, B = X1 + .3, X1 + 4.6
k(T, P1 - 10, 'low_stance', A, face=R, ease='io')
ep.walk(S, FC + 30, P1 - 12, xs - .2, B, R, step=6)
k(S, P1 - 10, 'low_stance', B, face=Lf, ease='io')
sc.cut(P1 - 12, (A + B) / 2, 1.2, 190, 0)
lightning(P1 - 6, .7)
sc.sfx(P1 - 6, 'heartbeat', gain=.8)
ep.bijli(T, P1, A, B + .4)
ep.bijli(S, P1, B, A - .4)
sc.add_fx(Sparks(P1 + 2, ((A + B) / 2, .9), n=24, dur=9, seed=P1))
sc.sfx(P1 + 2, 'swordhit', f=500, gain=1.0)
sc.slowmo(P1, P1 + 6, .2)
sc.cut(P1 + 9, (A + B) / 2, 1.2, 190, 0)
# freeze... the rain... then Tilli drops
k(T, P1 + 30, 'follow', B + .7, face=R)
ep.hurt(P1 + 30, (B + .7, 1.1), cut=True, dirx=1)
k(T, P1 + 36, 'kneel_hurt', B + .7, face=R, ease='in')
k(S, P1 + 30, 'follow', A - .7, face=Lf)
k(S, P1 + 46, 'stand', A - .7, face=R, ease='io', sw=-80)
sc.add_fx(Bubble(P1 + 48, 22, S, 'AGAIN, BOY?', size=78, up=230))
sc.cut(P1 + 30, B + .7, 1.0, 330, 6)
sc.cut(P1 + 46, A - .2, 1.3, 260, 0)

# ------------------------------------------------------------------ 4. second pass: the general comes apart
P2 = P1 + 96
k(T, P1 + 74, 'kneel_hurt', B + .7, face=Lf, ease='step')
k(T, P1 + 82, 'low_stance', B + .7, face=Lf, ease='io')
k(S, P2 - 12, 'low_stance', A - .7, face=R, ease='io')
sc.cut(P1 + 72, B + .7, 1.0, 420, 0)
sc.sfx(P1 + 82, 'shing', dur=1.0, gain=.7, verb=.6)
sc.add_fx(Text(P1 + 84, 14, 'BIJLI', y=H * .25, size=150, color='#d9a521', fade=2))
lightning(P2 - 4, 1.0)
ep.bijli(T, P2, B + .7, A - 1.4)
ep.bijli(S, P2, A - .7, B + 1.4)
sc.add_fx(Sparks(P2 + 2, ((A + B) / 2, .9), n=24, dur=9, seed=P2))
sc.sfx(P2 + 2, 'swordhit', f=460, gain=1.0)
sc.slowmo(P2, P2 + 6, .2)
sc.cut(P2 - 8, (A + B) / 2, 1.2, 190, 0)
SE = B + 1.4 + .3
k(S, P2 + 30, 'follow', SE, face=R)
sc.cut(P2 + 14, SE, 1.2, 300, 0)
sc.sfx(P2 + 14, 'drone', dur=1.0, gain=.3)
sever(sc, S, P2 + 32, 'R', vel=(.6, 2.0), spin=-400)
sever(sc, S, P2 + 38, 'L', vel=(-.4, 1.8), spin=400)
sc.sfx(P2 + 32, 'splat', gain=.8)
sc.sfx(P2 + 38, 'splat', gain=.8)
bisect(sc, S, P2 + 46, frac=.5, d=R)
sc.sfx(P2 + 46, 'splat', gain=1.0, verb=.4)
sc.sfx(P2 + 70, 'thud', f0=90, gain=.6)
sc.add_fx(Flash(P2 + 46, 2, 'invert'))
k(T, P2 + 30, 'follow', A - 1.7, face=Lf)
k(T, P2 + 70, 'stand', A - 1.7, face=Lf, ease='io', sw=-80)
sc.cut(P2 + 56, (A + B) / 2, 1.0, 118, 0)

# ------------------------------------------------------------------ 5. Door X
FD = P2 + 88
DX = 200.0
sc.add_fx(Door(FD, 200, DX, numeral='X', w=3.4, h=5.0, open_at=FD + 4, open_dur=30))
sc.add_fx(Block(FD + 20, 200, [(DX - 1.6, 0, DX + 1.6, 4.9, '#c9a35a')]))
mask.visible = chh.visible = (FD + 20, FD + 300)
k(mask, FD, 'stand', DX + .5, face=Lf, ease='step', sword=False)
k(chh, FD, 'stand', DX - .2, face=Lf, ease='step', sword=False)
k(mask, FD + 60, 'stand', DX + .5, face=Lf, sword=False, L=(-.45, -.1))
sc.cut(FD, DX, 2.4, 230, 0)
sc.camkey(FD + 60, DX, 1.6, 330, 0, 'io')
sc.sfx(FD + 4, 'scrape', dur=1.2, gain=.4)
sc.add_fx(Bubble(FD + 36, 24, chh, 'BHAIYA!', size=96, up=190))
sc.add_fx(Bubble(FD + 62, 22, mask, 'FINALLY.', size=84, up=230))
END = ep.end_card(FD + 86, 10)

# ------------------------------------------------------------------ extra fight rounds
ep.skips.append((30, 44))
ep.fight_round(fe, T, S, seconds=10, theme='dark', rain=True, hero_hits=1, seed=91)
ep.fight_round(g, T, S, seconds=8, theme='dark', rain=True, hero_hits=1, seed=92)

ep.finish([(0, 'tension'), (76, 'boss'), (92, 'fight'), (P1 - 12, 'tension'), (P1 + 30, 'sad'),
           (P1 + 82, 'heroic'), (P2 + 14, 'silence'), (FD, 'tension'), (FD + 86, 'sting')], end=END)
