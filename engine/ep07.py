"""TILLIMAAN S1E7 - AAINA (The Mirror).
Door VII is a mirror. Tilli's dark copy steps out and matches every move, then beats him twice.
Tilli wins by doing what a swordsman never does: he throws his sword. Cliff: the copy smiles and dissolves; the Mask laughs.
"""
from s1lib import *

ep = Ep(7, 'AAINA')
sc = ep.sc
k, T = ep.k, ep.tilli
G = ep.char('guru', GREY)
C = ep.char('copy', col('#3a2448'), eyes=RED, hidden_until=58)
C.ribbon = col('#5d4a66')
mask = ep.char('mask', CHAR, sword=False, mask=True, scale=1.08, hidden_until=10 ** 6)
M = 3.0                     # the mirror plane


def mirror(f0, f1):
    """Copy Tilli's keys in [f0, f1] onto the copy, reflected across x = M."""
    for key in [kk for kk in T.keys if f0 <= kk['f'] <= f1]:
        kk = dict(key)
        kk['x'] = 2 * M - key['x']
        kk['face'] = -key['face']
        C.keys.append(kk)
    C.keys.sort(key=lambda kk: kk['f'])
    for a, b in T.trails:
        if f0 <= a <= f1:
            C.trails.append((a, b))
    for a, b in T.ghosts:
        if f0 <= a <= f1:
            C.ghosts.append((a, b))


# ------------------------------------------------------------------ 1. the mirror door
ep.title_card()
MX = M + 2.2
sc.add_fx(Door(0, 90, MX, numeral='VII', w=2.0, h=4.0, open_at=-50, open_dur=5))
sc.add_fx(Block(0, 90, [(MX - 1.0, 0, MX + 1.0, 4.0, '#aeb7be'), (MX - .9, .1, MX - .7, 3.9, '#d6dde2')]))
ep.walk(T, 0, 40, -1.0, 1.4, R, step=7)
ep.walk(G, 0, 40, -2.2, .2, R, step=7)
k(T, 46, 'stand', 1.5, face=R, ease='io', sw=-80)
k(G, 46, 'stand', .2, face=R, ease='io', sw=-80)
k(C, 0, 'stand', MX, face=Lf, sw=-80)
k(C, 58, 'stand', MX, face=Lf, sw=-80)
k(C, 74, 'stand', MX - .9, face=Lf, ease='io', sw=-80)
C.alpha_fn = lambda f: min(1.0, max(0.0, (f - 58) / 16))
sc.sfx(58, 'ring', f=1300, dur=1.4, gain=.25, verb=.6)
sc.cut(0, 1.4, 1.6, 230, 0)
sc.camkey(46, 2.6, 1.7, 230, 0, 'io')
sc.cut(56, MX - .4, 1.5, 330, 0)
ep.boss_card(62, 'VII', 'AAINA', dark=False)
sc.add_fx(Bubble(78, 18, G, 'IT IS YOU.', size=76, up=230))
k(G, 80, 'stand', -2.6, face=R, ease='io', sw=-80)
sc.cut(76, 1.0, 1.6, 230, 0)

# ------------------------------------------------------------------ 2. every move, mirrored
F0 = 88
k(T, F0, 'guard', 1.6, face=R, ease='io')
f = F0 + 8
for i, (w, s_, p) in enumerate(ATTACKS * 1):
    k(T, f - 4, w, M - 1.05, face=R, ease='snap')
    k(T, f, s_, M - .85, face=R, ease='snap')
    k(T, f + 5, 'guard', M - 1.0, face=R, ease='io')
    T.trails.append((f - 4, f))
    ep.swing(f - 4)
    f += 12
CLASHES = [F0 + 8 + 12 * i for i in range(3)]
# both strike with BIJLI and slam into each other
FB = f + 4
k(T, FB - 6, 'low_stance', M - 1.7, face=R, ease='io')
k(T, FB, 'dash', M - .35, .55, face=R, ease='lin')
T.ghosts.append((FB - 4, FB + 2))
sc.add_fx(SpeedLines(FB - 3, 6, angle=0, n=40, alpha=.6))
sc.sfx(FB - 3, 'whoosh', dur=.18, f0=800, f1=5000, gain=1.0)
X1 = ep.knock(T, FB, M - .35, R, dist=1.6)
G1 = ep.getup(T, FB + 22, X1, R)
F1 = G1 + 2
mirror(F0, F1)
for fc in CLASHES:
    ep.clash(fc, T, C, freq=560)
ep.clash(FB, T, C, big=True, freq=420)
sc.add_fx(Ring(FB, (M, .9), dur=12, r1=2.4, flat=1.0))
sc.slowmo(FB - 1, FB + 6, .25)
sc.cut(F0, M, 1.4, 250, 0)
sc.cut(CLASHES[1] - 2, M, 1.3, 330, 8)
sc.cut(CLASHES[2] - 2, M, 1.3, 330, -8)
sc.cut(FB - 6, M, 1.2, 230, 0)
CX = 2 * M - X1

# ------------------------------------------------------------------ 3. the copy breaks the pattern (beaten twice)
ep.walk(C, F1 + 2, F1 + 12, CX, X1 + 1.2, Lf, step=3, run=True)
FF = F1 + 16
k(C, FF, 'windup_h', X1 + 1.1, face=Lf, ease='snap')
k(T, FF + 1, 'parry_high', X1, face=R, ease='snap')
k(C, FF + 4, 'rise_slash_w', X1 + 1.0, face=Lf, ease='snap')
k(C, FF + 7, 'slash_h', X1 + .9, face=Lf, ease='snap')
C.trails.append((FF + 4, FF + 7))
ep.hurt(FF + 7, (X1 + .1, .5), cut=True, dirx=-1)
k(C, FF + 10, 'chamber', X1 + .95, face=Lf, ease='snap')
k(C, FF + 13, 'kick', X1 + .85, face=Lf, ease='snap')
k(T, FF + 9, 'stagger', X1, face=R, ease='snap')
X2 = ep.knock(T, FF + 13, X1, R, dist=1.8)
ep.hurt(FF + 13, (X1 + .1, 1.0), dirx=-1)
k(C, FF + 24, 'guard', X1 + .9, face=Lf, ease='io')
sc.cut(FF - 2, X1 + .6, 1.3, 300, 5)
sc.cut(FF + 14, X2 + .8, 1.2, 260, -4)
G2 = ep.getup(T, FF + 30, X2, R)
CX2 = X1 + .9
FB2 = G2 + 6
ep.bijli(T, FB2, X2, CX2 + 1.4)
k(C, FB2, 'guard', CX2, face=Lf)
k(C, FB2 + 1, 'leap', CX2, 2.2, face=Lf, ease='out')
k(C, FB2 + 5, 'overhead_down', CX2 + .4, 1.4, face=R, ease='snap')
k(C, FB2 + 10, 'land', CX2 + .5, face=R, ease='in')
C.trails.append((FB2 + 2, FB2 + 5))
ep.hurt(FB2 + 5, (CX2 + 1.2, 1.2), big=True, cut=True, dirx=1)
TX = CX2 + 1.7
k(T, FB2 + 12, 'kneel_hurt', TX, face=R, ease='in')
k(T, FB2 + 20, 'lie_front', TX + .4, face=R, ease='in')
sc.slowmo(FB2, FB2 + 8, .25)
sc.cut(FB2 - 2, CX2 + .3, 1.6, 230, 0)
sc.cut(FB2 + 12, TX - .2, 1.1, 300, 6)
k(C, FB2 + 30, 'guard', CX2 + .5, face=R, ease='io')
sc.add_fx(Bubble(FB2 + 26, 26, C, 'I AM YOU.', size=82, up=230))
sc.add_fx(Grade(FB2 + 20, 34, 'blur', amount=.5, fade=6))
sc.sfx(FB2 + 24, 'heartbeat', gain=.8)

# ------------------------------------------------------------------ 4. throw the sword
TX += .4
FU = FB2 + 56
k(T, FU, 'kneel_hurt', TX, face=Lf, ease='io')
k(T, FU + 12, 'guard', TX, face=Lf, ease='io')
k(C, FU + 6, 'guard', CX2 + .5, face=R)
sc.cut(FU, TX - .4, 1.3, 330, 0)
k(T, FU + 10, 'stand', TX, face=Lf, sw=-80)
sc.add_fx(Bubble(FU + 10, 18, G, 'HE KNOWS ALL YOU HAVE DONE...', size=50, up=240))
sc.add_fx(Bubble(FU + 28, 18, G, 'DO SOMETHING NEW.', size=64, up=240))
k(G, FU + 10, 'stand', CX2 - 2.2, face=R, ease='step', sw=-80)
sc.cut(FU + 8, CX2 - 1.4, 1.5, 260, 0)
FT = FU + 52
k(T, FT - 6, 'windup_h', TX + .1, face=Lf, ease='snap')
k(T, FT, 'slash_h', TX - .15, face=Lf, ease='snap', sword=False)
sc.sfx(FT, 'whoosh', dur=.5, f0=600, f1=2400, gain=1.0)
hand0 = T.joints(FT)['R']
CP = (CX2 + .65, 1.35)
APEX = (CX2 + .3, 3.1)
FH = FT + 6
FA = FH + 10
k(C, FH - 2, 'parry_high', CX2 + .5, face=R, ease='snap')


class Thrown(FX):
    layer = 1

    def draw(self, c, f, s):
        if f < FT or f >= FA:
            return
        if f < FH:
            p = lerp2(hand0, CP, (f - FT) / (FH - FT))
        else:
            p = lerp2(CP, APEX, EASE['out']((f - FH) / (FA - FH)))
        draw_weapon(c, dict(R=p, swa=f * 63 % 360, s=1.0, weapon='katana', ribbon=LILAC, sword=True), 1.0)


sc.add_fx(Thrown(FT, FA - FT + 1))
sc.add_fx(Sparks(FH, CP, n=16, dur=8, seed=FH))
sc.add_fx(Flash(FH, 2, 'invert'))
sc.sfx(FH, 'swordhit', f=620, gain=.9)
# Tilli runs under, leaps, catches it at the top and comes down on the copy
k(T, FT + 4, 'run_a', TX - .7, .8, face=Lf, ease='lin', sword=False)
k(T, FH + 2, 'crouch', CX2 + 1.1, face=Lf, ease='lin', sword=False)
k(T, FA, 'overhead_top', APEX[0] + .3, 2.6, face=Lf, ease='out', sword=True)
k(T, FA + 5, 'overhead_down', CX2 + 1.0, 1.4, face=Lf, ease='snap')
k(T, FA + 12, 'land', CX2 + .2, face=Lf, ease='in')
k(T, FA + 26, 'follow', CX2 + .1, face=Lf, ease='io')
T.trails.append((FA, FA + 5))
k(C, FA + 4, 'parry_high', CX2 + .5, face=R)
bisect(sc, C, FA + 6, frac=.5, d=Lf)
sc.add_fx(Flash(FA + 6, 2, 'invert'))
sc.add_fx(Flash(FA + 7, 12, 'radial', center=(CX2 + .5, 1.2)))
sc.sfx(FA + 6, 'splat', gain=.9)
sc.sfx(FA + 6, 'shing', dur=.6, gain=.6)
sc.shake(FA + 6, 12, 44)
sc.slowmo(FT - 1, FA + 8, .4)
sc.cut(FT - 6, CX2 + 1.2, 1.6, 230, 0)
sc.cut(FA - 2, CX2 + .7, 2.2, 260, -6)
sc.cut(FA + 12, CX2 + .5, 1.2, 300, 4)
# the copy smiles... and dissolves
DIS = FA + 30
C.alpha_fn = (lambda f, a0=C.alpha_fn: a0(f) if f < DIS else max(0.0, 1 - (f - DIS) / 20))
sc.add_fx(Bubble(FA + 14, 16, C, 'HEH.', size=80, up=200))
sc.add_fx(Smoke(DIS, (CX2 + .5, .3), size=.8, dur=30, seed=DIS))
sc.sfx(DIS, 'riser', dur=.6, gain=.3)
FM = DIS + 26
ep.mask_shot(mask, FM, 40, bubble='HA HA HA!')
END = ep.end_card(FM + 40, 8)

# ------------------------------------------------------------------ extra fight rounds
ep.skips.append((30, 44))
ep.fight_round(F1, T, C, seconds=10, hero_hits=1, seed=71)
ep.fight_round(G2, T, C, seconds=8, hero_hits=1, seed=72)

ep.finish([(0, 'calm'), (56, 'tension'), (F0, 'fight'), (FB2 + 20, 'sad'), (FT - 6, 'heroic'),
           (DIS, 'tension'), (FM + 40, 'sting')], end=END)
