"""TILLIMAAN S1E4 - AANDHI (The Storm).
Tilli crashes onto a rain-soaked rooftop. Door IV: a 2.1x spearman with impossible reach.
He is swatted out of the air and skewered; the storm wind carries him over the spear. Cliff: an arrow from the dark.
"""
from s1lib import *

ep = Ep(4, 'AANDHI')
sc = ep.sc
k, T = ep.k, ep.tilli
S = ep.char('aandhi', CHAR, eyes=RED, scale=2.1, weapon='spear', hidden_until=56)
SC = S.scale

sc.theme(0, 'dark')
sc.add_fx(Rain(0, 2000, n=110, slant=.22, alpha=.32))
sc.sfx(0, 'wind', dur=40, gain=.25)

# ------------------------------------------------------------------ 1. crash landing, door IV
ep.title_card(dark=True)
k(T, 0, 'hit_fly', .2, 7.0, face=R, rot=160)
k(T, 16, 'hit_fly', .5, 1.4, face=R, ease='in', rot=300)
k(T, 19, 'land', .6, face=R, ease='in')
k(T, 28, 'kneel_hurt', .6, face=R, ease='io')
k(T, 46, 'kneel_hurt', .6, face=R)
k(T, 58, 'guard', .7, face=R, ease='io')
T.tremble.append((28, 58, .008))
sc.add_fx(Smoke(19, (.6, 0), size=.9, dur=24, seed=19))
sc.add_fx(Crack(19, 300, .6, size=1.3))
sc.add_fx(Flash(19, 2, 'invert'))
sc.shake(19, 16, 60)
sc.sfx(4, 'whoosh', dur=.5, f0=1500, f1=200, gain=.8)
sc.sfx(19, 'boom', gain=1.0, verb=.5)
sc.sfx(19, 'crunch', gain=.7)
sc.cut(0, .6, 3.0, 160, 0)
sc.camkey(19, .7, 1.6, 230, 0, 'in')
BX = 6.4
sc.add_fx(Door(0, 400, BX + 1.2, numeral='IV', w=3.4, h=6.0, open_at=50, open_dur=24, glow=RED, glow_until=57,
               pairs=((0, .78),)))
k(S, 0, 'stand', BX + 1.2, face=Lf, sword=True)
ep.walk(S, 58, 80, BX + 1.2, BX, Lf, step=11)
k(S, 88, 'roar', BX, face=Lf, ease='snap')
k(S, 102, 'guard', BX, face=Lf, ease='io')
S.tremble.append((88, 100, .02))
sc.cut(48, BX, 3.2, 170, 0)
sc.camkey(80, BX - .2, 3.4, 190, -6, 'io')
ep.boss_card(86, 'IV', 'AANDHI')
sc.shake(88, 16, 30)

# ------------------------------------------------------------------ 2. reach: parried and shoved, then swatted from the air
TX = 1.4
k(T, 100, 'guard', TX, face=R, ease='io')
k(S, 108, 'windup_h', BX + .2, face=Lf, ease='io')
k(S, 113, 'slash_h', BX - .1, face=Lf, ease='snap')
S.trails.append((108, 113))
k(T, 111, 'parry_mid', TX, face=R, ease='snap')
k(T, 116, 'parry_mid', TX - .8, face=R, ease='out')
ep.swing(108, 1.0)
ep.clash(113, S, T, big=True, freq=420)
sc.add_fx(Dust(114, (TX - .4, 0), vx=-2, n=8, dur=18, seed=114))
sc.sfx(114, 'skid', dur=.5, gain=.6)
sc.cut(106, 3.6, 1.8, 180, 0)
TX -= .8
# sweep low: Tilli jumps, the butt of the spear catches him in the air
k(S, 128, 'bh_wind', BX, face=Lf, ease='io')
k(S, 133, 'bh_hit', BX - .2, face=Lf, ease='snap')
k(T, 128, 'crouch', TX, face=R, ease='snap')
k(T, 131, 'leap', TX + .4, 1.9, face=R, ease='out')
k(S, 140, 'giant_raise', BX - .2, face=Lf, ease='snap')
ep.swing(128)
pos = S.joints(140)['R']
ep.hurt(140, (TX + .7, 2.0), big=True, dirx=-1)
k(T, 141, 'hit_fly', TX - .3, 2.6, face=R, ease='snap')
k(T, 148, 'hit_fly', TX - 2.0, 1.4, face=R, ease='lin')
k(T, 152, 'lie', TX - 2.6, face=R, ease='in')
k(T, 160, 'lie', TX - 3.0, face=R, ease='out')
sc.sfx(152, 'thud', f0=100, gain=.8)
sc.sfx(153, 'skid', dur=.5, gain=.5)
sc.slowmo(131, 142, .3)
sc.cut(126, TX + 1.2, 1.8, 220, 5)
sc.cut(141, TX - 1.2, 1.6, 230, -5)
TX -= 3.0
k(S, 150, 'guard', BX, face=Lf, ease='io')

# ------------------------------------------------------------------ 3. skewered (beaten #2)
g = ep.getup(T, 168, TX, R)
ep.walk(S, 170, 196, BX, TX + 3.6, Lf, step=12)
SX = TX + 3.6
k(S, 202, 'windup_h', SX + .2, face=Lf, ease='io')
k(S, 207, 'slash_h', SX - .2, face=Lf, ease='snap')
S.trails.append((202, 207))
k(T, 204, 'guard', TX, face=R)
ep.hurt(207, (TX + .1, 1.25), big=True, cut=True, dirx=-1)
k(T, 209, 'stagger', TX - .1, face=R, ease='snap')
k(T, 226, 'stagger', TX - .1, face=R)
T.tremble.append((209, 226, .02))
k(S, 226, 'slash_h', SX - .2, face=Lf)
k(S, 231, 'hop_back', SX + .3, 1.0 * SC, face=Lf, ease='snap')
k(S, 240, 'guard', SX + .2, face=Lf, ease='io')
sc.add_fx(Ink(231, (TX + .1, 1.25), dur=60, n=24, vel=(1.2, 1.0), spread=.6, emit=8, seed=231))
sc.sfx(231, 'splat', gain=.8)
k(T, 233, 'kneel_hurt', TX - .1, face=R, ease='in')
k(T, 246, 'lie_front', TX + .5, face=R, ease='in')
sc.sfx(246, 'thud', f0=100, gain=.7)
sc.slowmo(206, 212, .25)
sc.cut(198, TX + 1.6, 1.7, 220, 4)
sc.cut(207, TX + .3, 1.3, 380, -8)
sc.cut(231, TX + 1.0, 1.2, 260, 0)
sc.add_fx(Grade(240, 40, 'blur', amount=.6, fade=8))
sc.sfx(244, 'heartbeat', gain=.8)
sc.sfx(262, 'heartbeat', gain=.8)

# ------------------------------------------------------------------ 4. the wind
FW = 282
sc.add_fx(SpeedLines(FW, 50, angle=0, n=30, alpha=.25))
sc.sfx(FW, 'wind', dur=2.0, gain=.7, verb=.3)
sc.add_fx(Rain(FW, 60, n=80, slant=-.9, alpha=.3, seed=7))
k(T, FW, 'lie_front', TX + .5, face=R)
k(T, FW + 10, 'kneel_hurt', TX + .4, face=R, ease='io')
k(T, FW + 22, 'low_stance', TX + .4, face=R, ease='io')
sc.cut(FW - 4, TX + .4, 1.0, 420, 6)
sc.camkey(FW + 24, TX + .4, 1.1, 480, 4, 'io')
sc.sfx(FW + 22, 'shing', dur=.8, gain=.5, verb=.5)
# boss thrusts; Tilli rides the gust over the spear
F5 = FW + 34
k(S, F5 - 6, 'windup_h', SX + .2, face=Lf, ease='io')
k(S, F5, 'slash_h', SX - .3, face=Lf, ease='snap')
S.trails.append((F5 - 6, F5))
k(T, F5 - 3, 'crouch', TX + .4, face=R, ease='snap')
k(T, F5 + 2, 'leap', TX + 1.5, 4.2, face=R, ease='out')
k(T, F5 + 9, 'overhead_top', TX + 2.8, 5.0, face=R, ease='lin')
k(T, F5 + 13, 'overhead_down', TX + 3.4, 4.0, face=R, ease='snap')
T.trails.append((F5 + 9, F5 + 13))
T.ghosts.append((F5 + 1, F5 + 9))
sc.sfx(F5 - 3, 'whoosh', dur=.8, f0=100, f1=900, gain=1.0, verb=.4)
sc.slowmo(F5 + 1, F5 + 16, .3)
sc.cut(F5 - 6, TX + 2.0, 2.4, 170, -4)
# spear cut in two
sp = S.blade(S.joints(F5 + 13))
mid = lerp2(sp[1], sp[2], .5)
k(S, F5 + 14, 'slash_h', SX - .3, face=Lf, sword=False)
pole = [lerp2(sp[1], sp[2], .5), sp[2]]
sc.add_fx(Limb(F5 + 13, pole, col('#4a3424'), .063, vel=(-.5, 2.0), spin=500, bleed=False))
ep.spark(F5 + 13, mid, 640)
sc.add_fx(Flash(F5 + 14, 12, 'radial', center=mid))
sc.add_fx(Ring(F5 + 13, mid, dur=10, r1=1.5, flat=1.0))
# lands behind his front leg: leg, then head
LX = SX - 1.0
k(T, F5 + 18, 'land', LX, face=R, ease='in')
k(T, F5 + 22, 'guard', LX, face=R, ease='io')
sc.add_fx(Dust(F5 + 18, (LX, 0), vx=1, n=6, dur=16, seed=F5))
sc.cut(F5 + 15, LX + .8, 1.6, 230, 5)
FK = F5 + 30
k(S, FK - 8, 'stand', SX - .3, face=Lf, ease='io', sword=False)
ep.kill(T, S, FK, 'leg', reach=1.0 * 1.0)
sc.cut(FK - 4, SX - .6, 1.4, 260, -5)
k(S, FK + 16, 'kneel_giant', SX - .2, face=Lf, ease='in', sword=False)
FH = FK + 30
k(T, FH - 10, 'crouch', SX - 1.4, face=R, ease='io')
k(T, FH - 6, 'leap', SX - 1.2, 2.6, face=R, ease='out')
ep.kill(T, S, FH, 'head', reach=.9, slow=True, wind='overhead_top', strike='overhead_down', gy=0)
k(T, FH, 'overhead_down', SX - .9, 2.6, face=R, ease='snap')
k(T, FH + 10, 'land', SX - 1.2, face=R, ease='in')
k(T, FH + 20, 'follow', SX - 1.2, face=R, ease='io')
sc.cut(FH - 10, SX - .5, 2.6, 210, 6)
sc.camkey(FH + 40, SX - .5, 2.0, 190, 2, 'io')
sc.shake(FH + 33, 18, 60)
sc.sfx(FH + 33, 'boom', gain=1.0, verb=.6)

# ------------------------------------------------------------------ 5. an arrow out of the dark
FA = FH + 64
k(T, FA - 10, 'stand', SX - 1.3, face=R, ease='io', sw=-80)
k(T, FA, 'stand', SX - 1.3, face=R)
sc.cut(FA - 12, SX - 1.3, 1.4, 330, 0)
sh = T.joints(FA + 6)['sh']
sc.add_fx(Projectile(FA, 200, (sh[0] + 7, sh[1] + 1.2), (sh[0] + .05, sh[1] - .02), fly=6,
                     stick_fn=lambda f: T.joints(f)['sh']))
sc.sfx(FA - 2, 'whoosh', dur=.25, f0=2400, f1=600, gain=.9)
ep.hurt(FA + 6, sh, cut=True, dirx=-1)
k(T, FA + 9, 'stagger', SX - 1.5, face=R, ease='snap')
k(T, FA + 22, 'kneel_hurt', SX - 1.5, face=R, ease='in')
sc.slowmo(FA + 4, FA + 10, .25)
sc.cut(FA + 14, SX + 2, 1.4, 260, 0)
sc.add_fx(Text(FA + 16, 30, '?', y=H * .55, size=180, color='#ff3b2f', fade=4))
sc.sfx(FA + 18, 'drone', dur=1.2, gain=.5, verb=.4)
END = ep.end_card(FA + 44, 5)

# ------------------------------------------------------------------ extra fight rounds
ep.fight_round(118, T, S, seconds=9, theme='dark', rain=True, hero_hits=1, seed=41)
ep.fight_round(g, T, S, seconds=9, theme='dark', rain=True, hero_hits=1, seed=42)

ep.finish([(0, 'tension'), (48, 'boss'), (126, 'fight'), (240, 'sad'), (FW + 20, 'heroic'),
           (FH + 40, 'calm'), (FA, 'tension'), (FA + 44, 'sting')], end=END)
