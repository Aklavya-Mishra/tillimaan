"""TILLIMAAN S1E8 - RAAKSHAS (The Demon).
Door VIII bursts open: a 2.4x armoured demon. Swords spark off him. He nearly kills Tilli;
the Guru throws himself under the cleaver. With two swords, Tilli cuts the demon apart at the joints.
Cliff: the Guru is gone; Door IX shows a red-sashed general.
"""
from s1lib import *

ep = Ep(8, 'RAAKSHAS')
sc = ep.sc
k, T = ep.k, ep.tilli
G = ep.char('guru', GREY)
Dm = ep.char('raakshas', col('#3a1414'), eyes=col('#ffb21e'), scale=2.4, weapon='axe', hidden_until=62)
Dm.horns = True
Sn = ep.char('senapati', CHAR, eyes=RED, hidden_until=10 ** 6)
Sn.ribbon = col('#c0281e')
SC = Dm.scale

# ------------------------------------------------------------------ 1. the door explodes
ep.title_card()
DX = 7.5
door = sc.add_fx(Door(0, 62, DX, numeral='VIII', w=4.4, h=7.0))
ep.walk(T, 0, 44, -.5, 2.6, R, step=7)
ep.walk(G, 0, 44, -1.8, 1.4, R, step=7)
k(T, 50, 'guard', 2.7, face=R, ease='snap')
k(G, 50, 'guard', 1.5, face=R, ease='snap')
sc.cut(0, 2.6, 2.8, 170, 0)
sc.camkey(44, 3.6, 3.2, 170, 0, 'io')
for f in (20, 34, 48):
    sc.sfx(f, 'boom', f0=50, dur=.6, gain=.6, verb=.6)
    sc.shake(f, 8, 22)
sc.add_fx(Debris(62, (DX, 2.5), n=40, seed=62, spread=2.6))
sc.add_fx(Smoke(62, (DX, 0), size=2.0, dur=40, seed=62))
sc.add_fx(Flash(62, 3, 'invert'))
sc.shake(62, 22, 80)
sc.sfx(62, 'boom', gain=1.0, verb=.7)
sc.sfx(62, 'crunch', gain=1.0)
k(Dm, 0, 'stand', DX, face=Lf, sw=-70)
ep.walk(Dm, 64, 88, DX, DX - 1.6, Lf, step=12)
DX -= 1.6
k(Dm, 96, 'roar', DX, face=Lf, ease='snap')
k(Dm, 112, 'stand', DX, face=Lf, ease='io', sw=-70)
Dm.tremble.append((96, 110, .025))
sc.cut(60, DX + .6, 3.6, 150, -6)
ep.boss_card(98, 'VIII', 'RAAKSHAS', dark=False)

# ------------------------------------------------------------------ 2. armour: sparks, no blood (beaten #1)
ep.walk(T, 118, 132, 2.7, DX - 1.3, R, step=3, run=True)
k(T, 135, 'windup_h', DX - 1.3, face=R, ease='snap')
k(T, 139, 'slash_h', DX - 1.1, face=R, ease='snap')
T.trails.append((135, 139))
ep.swing(135)
ep.spark(139, (DX - .3, 1.0), 300)
sc.add_fx(Text(141, 14, 'CLANG', y=H * .62, size=90, color='#d9a521', fade=2))
sc.cut(116, DX - .6, 1.6, 230, 0)
k(T, 146, 'hop_back', DX - 2.4, .9, face=R, ease='out')
k(T, 150, 'low_stance', DX - 3.0, face=R, ease='in')
ep.bijli(T, 156, DX - 3.0, DX + 1.2)
ep.spark(158, (DX, .9), 280)
k(Dm, 160, 'stand', DX, face=R, ease='step', sw=-70)
k(Dm, 166, 'bh_wind', DX, face=R, ease='io')
k(Dm, 171, 'bh_hit', DX + .2, face=R, ease='snap')
k(T, 168, 'guard', DX + 1.5, face=Lf, ease='snap')
ep.hurt(171, (DX + 1.4, 1.2), big=True, dirx=1)
X1 = ep.knock(T, 171, DX + 1.5, Lf, dist=2.6, h=1.6)
sc.slowmo(170, 176, .25)
sc.cut(154, DX - .6, 1.6, 200, 0)
sc.cut(171, DX + 2.2, 1.6, 230, 6)

# ------------------------------------------------------------------ 3. the Guru finds the gap
GX = DX - 1.4
ep.walk(G, 160, 176, 1.5, GX, R, step=4, run=True)
k(G, 182, 'rise_slash_w', GX, face=R, ease='snap')
k(G, 186, 'rise_slash', GX + .2, face=R, ease='snap')
G.trails.append((182, 186))
k(Dm, 180, 'stand', DX, face=Lf, ease='snap', sw=-70)
elbow = Dm.joints(186)['eR']
ep.hurt(186, elbow, cut=True, dirx=-1, hero=False)
sc.add_fx(Bubble(190, 24, G, 'THE JOINTS!', size=84, up=230))
k(Dm, 196, 'chamber', DX, face=Lf, ease='snap')
k(Dm, 200, 'kick', DX - .2, face=Lf, ease='snap')
ep.hurt(200, (GX + .2, 1.0), dirx=-1, hero=False)
GXL = ep.knock(G, 200, GX + .2, R, dist=2.2)
sc.cut(180, GX + .8, 1.8, 250, -4)
sc.cut(200, GX - .6, 1.6, 230, 0)
g = ep.getup(T, 188, X1, Lf)

# ------------------------------------------------------------------ 4. grabbed and slammed (beaten #2), the killing blow
k(Dm, 210, 'stand', DX, face=R, ease='step', sw=-70)
ep.walk(T, g + 4, g + 14, X1, DX + 1.4, Lf, step=3, run=True)
FG = g + 18
k(Dm, FG, 'grab', DX + .1, face=R, ease='snap')
for f in range(FG + 1, FG + 22, 2):
    hx, hy = Dm.joints(f)['L']
    k(T, f, 'dangle' if f < FG + 8 else 'kick_dangle', hx, hy - .72, face=Lf, ease='lin')
k(Dm, FG + 12, 'lift', DX + .1, face=R, ease='io')
k(Dm, FG + 22, 'slam_down', DX + .1, face=R, ease='in')
sj = Dm.joints(FG + 22)['L']
TX = sj[0]
k(T, FG + 23, 'lie', TX, face=Lf, ease='snap')
k(T, FG + 120, 'lie', TX, face=Lf)
ep.hurt(FG + 22, (TX, .2), big=True, dirx=1)
sc.add_fx(Crack(FG + 22, 300, TX, size=1.6))
sc.slowmo(FG + 17, FG + 23, .2)
sc.cut(FG, DX + 1.0, 2.6, 230, 6)
sc.cut(FG + 23, TX, 1.0, 330, -8)
# raise the cleaver over him... the Guru jumps in
FR = FG + 36
k(Dm, FR, 'giant_raise', TX - 1.3, face=R, ease='io')
k(Dm, FR + 14, 'giant_raise', TX - 1.3, face=R)
k(Dm, FR + 19, 'giant_slam', TX - 1.25, face=R, ease='in')
k(Dm, FR + 40, 'giant_slam', TX - 1.25, face=R)
Dm.trails.append((FR + 14, FR + 19))
ep.walk(G, FR - 10, FR + 6, GXL, TX - .8, R, step=4, run=True)
k(G, FR + 10, 'leap', TX - .2, 1.8, face=R, ease='out')
k(G, FR + 16, 'parry_high', TX, face=Lf, ease='in')
k(G, FR + 19, 'parry_high', TX, face=Lf)
sc.add_fx(Flash(FR + 19, 2, 'invert'))
ep.hurt(FR + 19, (TX, 1.3), big=True, cut=True, dirx=1, hero=False)
sc.add_fx(Flash(FR + 21, 14, 'red', strength=1.0))
sc.add_fx(Ring(FR + 19, (TX, 1.3), dur=12, r1=2.0, flat=1.0))
k(G, FR + 26, 'kneel_hurt', TX + .1, face=Lf, ease='in', sword=False)
k(G, FR + 44, 'lie', TX + .9, face=Lf, ease='in', sword=False)
sc.slowmo(FR + 12, FR + 24, .2)
sc.cut(FR, TX - .4, 2.6, 210, 0)
sc.cut(FR + 16, TX, 1.6, 300, -8)
sc.cut(FR + 26, TX + .4, .8, 330, 0)
sc.sfx(FR + 44, 'thud', f0=90, gain=.6)
sc.add_fx(Grade(FR + 30, 60, 'blur', amount=.4, fade=10))
FB = FR + 50
sc.add_fx(Bubble(FB, 30, G, 'CLIMB... TILLI.', size=80, up=200))
k(T, FB, 'reach', TX, face=R, ease='io')
k(T, FB + 34, 'reach', TX, face=R)
sc.cut(FB - 2, TX + .5, .5, 520, 0)
sc.sfx(FB + 30, 'heartbeat', gain=.9)
sc.sfx(FB + 48, 'heartbeat', gain=.5)

# ------------------------------------------------------------------ 5. two swords
FS = FB + 52
T.dual = (True, FS + 10)
k(T, FS, 'kneel_hurt', TX + .4, face=R, ease='io')
k(T, FS + 10, 'kneel_hurt', TX + .5, face=R, L=(.4, -.5))
k(T, FS + 22, 'low_stance', TX + .4, face=Lf, ease='io')
sc.cut(FS, TX + .4, 1.0, 380, 0)
sc.camkey(FS + 22, TX + .3, 1.1, 430, 0, 'io')
sc.sfx(FS + 10, 'shing', dur=1.0, gain=.7, verb=.6)
sc.sfx(FS + 20, 'shing', dur=1.0, gain=.7, verb=.6)
sc.add_fx(Flash(FS + 22, 10, 'red', strength=.7))
k(Dm, FS + 18, 'stand', TX - 1.4, face=R, ease='io', sw=-70)
# BIJLI under the arm -> arm off
F1 = FS + 34
k(Dm, F1 - 8, 'giant_raise', TX - 1.4, face=R, ease='io')
ep.bijli(T, F1, TX + .4, TX - 3.4)
sever(sc, Dm, F1 + 3, 'R', vel=(1.4, 3.6), spin=-500)
ep.hurt(F1 + 3, Dm.joints(F1 + 3)['sh'], cut=True, dirx=1, hero=False)
k(Dm, F1 + 8, 'stagger', TX - 1.4, face=R, ease='snap')
Dm.tremble.append((F1 + 8, F1 + 30, .02))
sc.slowmo(F1 + 1, F1 + 7, .25)
sc.cut(F1 - 2, TX - 1.4, 2.4, 230, 0)
# back the other way -> leg
F2 = F1 + 22
k(T, F2 - 4, 'low_stance', TX - 3.0, face=R, ease='io')
ep.bijli(T, F2, TX - 3.0, TX + .4)
sever(sc, Dm, F2 + 3, 'F', vel=(-.6, 1.6), spin=300)
k(Dm, F2 + 10, 'kneel_giant', TX - 1.4, face=R, ease='in')
sc.shake(F2 + 10, 14, 50)
sc.sfx(F2 + 10, 'boom', gain=.9, verb=.5)
sc.cut(F2 - 2, TX - 1.4, 1.6, 230, 0)
# leap, both blades: the head
F3 = F2 + 26
k(T, F3 - 8, 'crouch', TX + .5, face=Lf, ease='io')
k(T, F3 - 4, 'leap', TX - .3, 3.2, face=Lf, ease='out')
k(T, F3, 'overhead_down', TX - .9, 2.8, face=Lf, ease='snap')
k(T, F3 + 10, 'land', TX - 2.2, face=Lf, ease='in')
k(T, F3 + 26, 'follow', TX - 2.3, face=Lf, ease='io')
T.trails.append((F3 - 4, F3))
sever(sc, Dm, F3 + 1, 'head', vel=(-.8, 3.4), spin=600)
sc.add_fx(Flash(F3 + 1, 2, 'invert'))
sc.add_fx(Flash(F3 + 2, 14, 'radial', center=(TX - 1.3, 3.0)))
sc.sfx(F3 + 1, 'splat', gain=1.0, verb=.4)
sc.sfx(F3 + 1, 'shing', dur=.6, gain=.7)
k(Dm, F3 + 20, 'kneel_giant', TX - 1.4, face=R)
k(Dm, F3 + 34, 'lie_front', TX - .4, face=R, ease='in')
sc.shake(F3 + 34, 22, 80)
sc.sfx(F3 + 34, 'boom', gain=1.0, verb=.7)
sc.add_fx(Smoke(F3 + 34, (TX, 0), size=1.6, dur=36, seed=F3))
sc.slowmo(F3 - 2, F3 + 6, .2)
sc.cut(F3 - 8, TX - 1.0, 2.8, 200, -6)
sc.cut(F3 + 12, TX - 1.6, 1.8, 180, 4)

# ------------------------------------------------------------------ 6. the Guru's sword, Door IX
FE = F3 + 56
k(T, FE, 'kneel_hurt', TX + .5, face=R, ease='step')
k(T, FE + 40, 'kneel_hurt', TX + .5, face=R)
sc.cut(FE, TX + .7, .8, 380, 0)
sc.add_fx(Text(FE + 6, 34, 'GURU', y=H * .25, size=110, color='#6e6e6e', fade=6))
sc.sfx(FE, 'ring', f=1500, dur=1.6, gain=.2, verb=.7)
FD = FE + 44
D9 = TX + 9.0
sc.theme(FD, 'dark')
sc.add_fx(Door(FD, 200, D9, numeral='IX', w=2.4, h=4.2, open_at=FD + 4, open_dur=26))
k(Sn, FD - 1, 'stand', D9, face=Lf, ease='step', sw=-80)
Sn.visible = (FD + 10, FD + 200)
k(Sn, FD + 40, 'stand', D9, face=Lf, sw=-80, head=8)
sc.cut(FD, D9, 2.0, 250, 0)
sc.camkey(FD + 40, D9, 1.8, 330, 0, 'io')
sc.sfx(FD + 4, 'scrape', dur=1.0, gain=.4)
sc.sfx(FD + 24, 'shing', dur=1.0, gain=.5, verb=.5)
END = ep.end_card(FD + 44, 9)

# ------------------------------------------------------------------ extra fight rounds
ep.skips.append((30, 44))
ep.fight_round(150, T, Dm, seconds=9, hero_hits=1, seed=81, b_armored=True,
               moves=['combo', 'exchange', 'dodge', 'kick', 'jump', 'combo_b', 'spin'])
ep.fight_round(FS + 22, T, Dm, seconds=9, hero_hits=1, seed=82)
T.dual = (lambda t: (FS + 10 <= t < 20000) or t >= 26000)

ep.finish([(0, 'tension'), (60, 'boss'), (FG + 20, 'tension'), (FR + 24, 'sad'), (FS + 20, 'heroic'),
           (FE, 'sad'), (FD, 'tension'), (FD + 44, 'sting')], end=END)
