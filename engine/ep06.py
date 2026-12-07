"""TILLIMAAN S1E6 - GURU (The Master).
At the bottom of the shaft: an old swordsman chained to the wall. He beats Tilli, again and again,
then teaches him BIJLI, the lightning strike. Tilli climbs back up and cuts Darkness in half in one flash.
Cliff: the Guru breaks his own chain and follows.
"""
from s1lib import *
from engine import _draw_face

ep = Ep(6, 'GURU')
sc = ep.sc
k, T = ep.k, ep.tilli
G = ep.char('guru', GREY)
D = ep.char('andhera', col('#0c0c0c'), eyes=RED, scale=1.2, hidden_until=10 ** 6)
WALL = 4.6

# chain from the Guru's left wrist to the wall (until he breaks it)
BREAK = [10 ** 6]
sc.add_fx(Chain(0, 10 ** 6, lambda f: (G.joints(f)['L'], (WALL, .3)) if f < BREAK[0] else None))
sc.add_fx(Block(0, 10 ** 6, [(WALL, 0, WALL + 3, 12, '#2a2725'), (WALL - .06, .2, WALL + .02, .4, '#5a5a5a')]))

# ------------------------------------------------------------------ 1. the bottom of the shaft
sc.theme(0, 'dark')
ep.title_card(dark=True)
k(T, 0, 'lie_front', 0.0, face=R)
k(T, 70, 'lie_front', 0.0, face=R)
k(G, 0, 'sit', 3.6, face=Lf, sword=False)
k(G, 24, 'stand', 3.6, face=Lf, ease='io', sword=False)
ep.walk(G, 30, 60, 3.6, 1.3, Lf, step=8, sword=False)
k(G, 66, 'stand', 1.2, face=Lf, ease='io', sword=False)
sc.add_fx(Bubble(66, 26, G, 'GET UP.', size=84, up=230))
k(T, 84, 'kneel_hurt', .1, face=R, ease='io')
k(T, 96, 'kneel_hurt', .1, face=R)
sc.cut(0, .6, 1.2, 230, 0)
sc.camkey(60, .8, 1.3, 260, 0, 'io')
sc.cut(62, 1.0, 1.7, 330, 0)
for f in range(30, 60, 8):
    sc.sfx(f, 'scrape', dur=.25, gain=.25)


def day(f, label):
    sc.add_fx(Flash(f, 4, 'white'))
    sc.add_fx(Text(f + 2, 26, label, y=H * .22, size=110, color='#1c1c1c', fade=4))
    sc.sfx(f, 'taiko', gain=.8, verb=.4)


# ------------------------------------------------------------------ 2. DAY 1: tripped like a child
sc.theme(100, 'light')
day(100, 'DAY 1')
k(T, 100, 'guard', .2, face=R, ease='step')
k(G, 100, 'stand', 2.4, face=Lf, ease='step', sword=True, sw=-80)
ep.walk(T, 106, 116, .2, 1.4, R, step=3, run=True)
k(T, 119, 'windup_h', 1.5, face=R, ease='snap')
k(T, 122, 'slash_h', 1.75, face=R, ease='snap')
T.trails.append((119, 122))
ep.swing(119)
k(G, 120, 'hop_back', 2.7, .9, face=Lf, ease='out')
k(G, 124, 'low_stance', 2.8, face=Lf, ease='in')
k(G, 128, 'kick', 2.7, face=Lf, ease='snap')
sc.sfx(128, 'thud', f0=200, gain=.7)
k(T, 129, 'hit_fly', 1.6, 1.3, face=R, ease='snap', rot=-60)
k(T, 135, 'lie', 1.4, face=R, ease='in')
sc.sfx(135, 'thud', f0=100, gain=.7)
sc.add_fx(Dust(135, (1.4, 0), vx=0, n=6, dur=16, seed=135))
k(G, 140, 'stand', 2.7, face=Lf, ease='io', sw=-80)
sc.add_fx(Bubble(140, 22, G, 'AGAIN.', size=84, up=230))
sc.cut(100, 1.6, 1.4, 250, 0)
sc.cut(128, 2.0, 1.2, 300, 5)

# ------------------------------------------------------------------ 3. DAY 7: better... still down
day(166, 'DAY 7')
k(T, 166, 'guard', .8, face=R, ease='step')
k(G, 166, 'guard', 2.2, face=Lf, ease='step')
fe, xt, xg = ep.exchange(170, T, G, .8, 2.2, 5, gap=7, start=0)
k(G, fe + 2, 'chamber', xg, face=Lf, ease='snap')
k(G, fe + 5, 'kick', xg - .1, face=Lf, ease='snap')
X7 = ep.knock(T, fe + 5, xt, R, dist=1.5)
k(G, fe + 16, 'guard', xg, face=Lf, ease='io')
sc.cut(166, 1.5, 1.4, 260, 0)
sc.cut(fe, 1.0, 1.3, 260, -5)

# ------------------------------------------------------------------ 4. DAY 30: BIJLI
F30 = fe + 30
day(F30, 'DAY 30')
PX = 3.0
post_top = sc.add_fx(Block(F30, 400, [(PX, 1.0, PX + .2, 2.3, '#6b4a2b')], layer=1))
sc.add_fx(Block(F30, 400, [(PX, 0, PX + .2, 1.0, '#6b4a2b')], layer=1))
k(G, F30, 'stand', .2, face=R, ease='step', sw=-80)
k(T, F30, 'stand', -.8, face=R, ease='step', sw=-80)
k(G, F30 + 14, 'low_stance', .2, face=R, ease='io')
sc.cut(F30, 1.2, 1.4, 230, 0)
FB = F30 + 26
ep.bijli(G, FB, .2, PX + 1.2)
post_top.fall = (FB + 3, (PX + .2, 1.0), -70, 16)
sc.add_fx(Sparks(FB + 3, (PX + .1, 1.0), n=12, dur=7, seed=FB))
sc.sfx(FB + 18, 'thud', f0=120, gain=.6)
sc.add_fx(Text(FB + 10, 36, 'BIJLI', y=H * .24, size=150, color='#d9a521', fade=4))
sc.add_fx(Text(FB + 12, 34, 'THE LIGHTNING STRIKE', y=H * .24 + 80, size=50, color='#1c1c1c', fade=4))
sc.cut(FB + 4, PX + .8, 1.3, 230, 4)
k(T, FB + 20, 'stand', -.8, face=R, sw=-80, head=-10)
# Tilli tries: stumbles. Tries again: clean.
FT = FB + 46
post2 = sc.add_fx(Block(FT, 400, [(PX + 2, 1.0, PX + 2.2, 2.3, '#6b4a2b')], layer=1))
sc.add_fx(Block(FT, 400, [(PX + 2, 0, PX + 2.2, 1.0, '#6b4a2b')], layer=1))
k(T, FT, 'low_stance', 1.0, face=R, ease='step')
k(G, FT, 'stand', -.3, face=R, ease='step', sw=-80)
k(T, FT + 4, 'dash', 2.0, .6, face=R, ease='lin')
k(T, FT + 9, 'lie_front', 2.6, face=R, ease='in')
sc.sfx(FT + 9, 'thud', f0=100, gain=.6)
sc.add_fx(Dust(FT + 9, (2.6, 0), vx=1.5, n=6, dur=16, seed=FT))
sc.cut(FT, 2.0, 1.2, 250, 0)
FT2 = FT + 30
k(T, FT2 - 1, 'low_stance', 1.0, face=R, ease='step')
sc.cut(FT2 - 1, 2.4, 1.2, 250, 0)
sc.add_fx(Text(FT2 - 1, 16, '...', y=H * .7, size=90, color='#1c1c1c', fade=2))
ep.bijli(T, FT2 + 12, 1.0, PX + 3.4)
post2.fall = (FT2 + 15, (PX + 2.2, 1.0), -70, 16)
sc.add_fx(Sparks(FT2 + 15, (PX + 2.1, 1.0), n=12, dur=7, seed=FT2))
sc.sfx(FT2 + 30, 'thud', f0=120, gain=.6)
k(G, FT2 + 30, 'stand', -.3, face=R, head=-14, sw=-80)
sc.add_fx(Bubble(FT2 + 32, 24, G, 'GO.', size=90, up=230))
sc.cut(FT2 + 16, PX + 2.4, 1.3, 220, -4)
sc.cut(FT2 + 30, -.1, 1.6, 330, 0)

# ------------------------------------------------------------------ 5. the climb
FC = FT2 + 58
sc.theme(FC, 'dark')
LEDGES = [(1.6, 2.2), (-.4, 4.4), (1.8, 6.6)]
sc.add_fx(Block(FC, 120, [(x - .6, y - .2, x + .6, y, '#4a4540') for x, y in LEDGES]))
x0, y0 = .0, 0.0
k(T, FC, 'crouch', x0, face=R, ease='step')
f = FC + 4
for x, y in LEDGES:
    face = R if x > x0 else Lf
    k(T, f, 'leap', lerp(x0, x, .5), max(y0, y) + 1.4, face=face, ease='out', gy=0)
    k(T, f + 7, 'land', x, face=face, ease='in', gy=y)
    k(T, f + 10, 'crouch', x, face=face, ease='io', gy=y)
    sc.sfx(f, 'whoosh', dur=.3, f0=300, f1=1400, gain=.6)
    sc.sfx(f + 7, 'thud', f0=140, gain=.4)
    x0, y0 = x, y
    f += 12
sc.cut(FC, .6, 2.0, 200, 0)
sc.camkey(f, 1.2, 6.4, 200, 0, 'io')

# ------------------------------------------------------------------ 6. rematch in the dark: LISTEN
FR = f + 6
RX = 100.0
LIGHT_F = []


def d_alpha(ff):
    return 1.0 if any(l <= ff < l + 10 for l in LIGHT_F) else .06


D.alpha_fn = d_alpha
D.visible = (FR, FR + 200)


class Eyes(FX):
    layer = 1

    def draw(self, c, ff, s):
        if d_alpha(ff) > .5 or not (D.visible[0] <= ff < D.visible[1]) or D.split:
            return
        _draw_face(c, s.char_joints(D, ff), LEN['head'] * D.scale ** .7, 1.0)


class Dark(FX):
    space = 'post'

    def draw(self, c, ff, s):
        g = skia.GradientShader.MakeRadial(skia.Point(W / 2, H * .55), H * .5,
                                           [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 230)], [.25, 1])
        p = skia.Paint(); p.setShader(g)
        c.drawRect(skia.Rect(0, 0, W, H), p)


sc.add_fx(Eyes(FR, 200))
sc.add_fx(Dark(FR, 100))
k(T, FR, 'stand', RX, face=R, ease='step', sw=-80)
k(T, FR + 20, 'stand', RX, face=R, head=24, sw=-80)
k(D, FR, 'guard', RX + 3.0, face=Lf, ease='step')
k(D, FR + 16, 'guard', RX + 3.0, face=Lf)
k(D, FR + 17, 'guard', RX - 2.2, face=R, ease='step')
k(D, FR + 30, 'low_stance', RX - 2.0, face=R, ease='io')
sc.cut(FR, RX, 1.3, 300, 0)
sc.add_fx(Text(FR + 8, 30, 'LISTEN.', y=H * .25, size=100, color='#d9a521', fade=4))
sc.sfx(FR + 20, 'step', gain=.5)
sc.sfx(FR + 26, 'step', gain=.6)
sc.sfx(FR + 32, 'step', gain=.7)
FS = FR + 38
k(T, FS - 2, 'stand', RX, face=R, head=24, sw=-80)
k(T, FS, 'low_stance', RX, face=Lf, ease='snap')
LIGHT_F.append(FS + 4)
sc.add_fx(Flash(FS + 4, 4, 'white', strength=.8))
sc.sfx(FS + 4, 'boom', f0=45, dur=1.6, gain=.8, verb=.8)
ep.bijli(T, FS + 2, RX, RX - 3.4)
bisect(sc, D, FS + 5, frac=.5, d=Lf)
sc.sfx(FS + 5, 'splat', gain=1.0, verb=.3)
sc.slowmo(FS + 2, FS + 10, .25)
sc.cut(FS, RX - 1.4, 1.3, 230, 0)
sc.cut(FS + 12, RX - 2.4, 1.0, 260, 4)
sc.camkey(FS + 40, RX - 2.6, 1.0, 230, 2, 'io')
LIGHT_F.append(FS + 22)
D_ALWAYS = FS + 5


def d_alpha2(ff, base=d_alpha):
    return 1.0 if ff >= D_ALWAYS else base(ff)


D.alpha_fn = d_alpha2
sc.sfx(FS + 30, 'thud', f0=90, gain=.6)

# ------------------------------------------------------------------ 7. the Guru breaks his chain
FG = FS + 48
sc.theme(FG, 'dark')
k(G, FG - 1, 'stand', 3.8, face=R, ease='step', sw=-80)
k(G, FG + 8, 'windup_h', 3.8, face=R, ease='io')
k(G, FG + 12, 'overhead_down', 4.0, face=R, ease='snap')
G.trails.append((FG + 8, FG + 12))
BREAK[0] = FG + 12
ep.spark(FG + 12, (WALL - .2, .5), 520)
sc.add_fx(Limb(FG + 12, [G.joints(FG + 12)['L'], (WALL - .3, .4)], col('#8a8a8a'), .02, vel=(-.3, .5), spin=200, bleed=False))
k(G, FG + 30, 'stand', 3.8, face=Lf, ease='io', sw=-80)
sc.add_fx(Bubble(FG + 32, 30, G, 'MY TURN.', size=84, up=230))
ep.walk(G, FG + 62, FG + 84, 3.8, 1.0, Lf, step=8)
sc.cut(FG, 3.6, 1.4, 280, 0)
sc.camkey(FG + 84, 2.4, 1.6, 230, 0, 'io')
END = ep.end_card(FG + 86, 7)

# ------------------------------------------------------------------ extra fight rounds
ep.fight_round(fe, T, G, seconds=9, theme='light', hero_hits=1, seed=61)
ep.fight_round(FT2 + 30, T, G, seconds=8, theme='light', hero_hits=0, seed=62)

ep.finish([(0, 'sad'), (100, 'calm'), (F30, 'tension'), (FB, 'heroic'), (FC, 'heroic'), (FR, 'tension'),
           (FS + 12, 'silence'), (FG, 'boss'), (FG + 86, 'sting')], end=END)
