"""TILLIMAAN S1E5 - ANDHERA (Darkness).
Door V: a fighter you only see when lightning strikes. Tilli is cut from every side and LOSES.
Midpoint: the Mask holds Chhoti at a window. Tilli is kicked down the shaft. Cliff: his hand twitches.
"""
from s1lib import *
from engine import _draw_face

ep = Ep(5, 'ANDHERA')
sc = ep.sc
k, T = ep.k, ep.tilli
D = ep.char('andhera', col('#0c0c0c'), eyes=RED, scale=1.2, hidden_until=60)
mask = ep.char('mask', CHAR, sword=False, mask=True, scale=1.08, hidden_until=10 ** 6)
chh = ep.char('chhoti', LILAC, sword=False, scale=.62, hidden_until=10 ** 6)

LIGHTNING = []


def lightning(f, strong=1.0):
    LIGHTNING.append(f)
    sc.add_fx(Flash(f, 4, 'white', strength=.75 * strong))
    sc.add_fx(Flash(f + 5, 3, 'white', strength=.35 * strong))
    sc.sfx(f, 'boom', f0=45, dur=1.6, gain=.9, verb=.8)
    sc.sfx(f, 'crunch', gain=.3)


def d_alpha(f):
    for l in LIGHTNING:
        if l <= f < l + 9:
            return 1.0
    return .07


D.alpha_fn = d_alpha


class Eyes(FX):
    """Red eyes stay visible in the dark."""
    layer = 1

    def draw(self, c, f, s):
        if not (D.visible[0] <= f) or d_alpha(f) > .5:
            return
        j = s.char_joints(D, f)
        hr = LEN['head'] * (D.scale ** .7)
        _draw_face(c, j, hr, 1.0)


class Dark(FX):
    """Crushing vignette: only the middle of the frame is lit."""
    space = 'post'

    def draw(self, c, f, s):
        if d_alpha(f) > .5:
            return
        g = skia.GradientShader.MakeRadial(skia.Point(W / 2, H * .55), H * .5,
                                           [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 235)], [.25, 1])
        p = skia.Paint(); p.setShader(g)
        c.drawRect(skia.Rect(0, 0, W, H), p)


sc.theme(0, 'dark')
sc.add_fx(Eyes(60, 340))
sc.add_fx(Dark(40, 310))


def strike(f, x_from, face, pose_w='windup_h', pose_s='slash_h', y=None, big=False):
    """Darkness blinks in at x_from, cuts Tilli, blinks out."""
    k(D, f - 7, 'guard', 40.0, face=face, ease='step')
    k(D, f - 6, pose_w, x_from, y, face=face, ease='step')
    k(D, f, pose_s, x_from + face * .3, y, face=face, ease='snap')
    k(D, f + 5, pose_s, x_from + face * .35, y, face=face)
    k(D, f + 6, 'guard', 40.0, face=face, ease='step')
    D.trails.append((f - 6, f))
    ep.swing(f - 5, .9)
    tx = T.state(f)[0]
    ep.hurt(f, (tx, 1.1), big=big, cut=True, dirx=face)


k(D, 0, 'guard', 40.0, face=Lf)

# ------------------------------------------------------------------ 1. pull the arrow, Door V
ep.title_card(dark=True)
TX = 0.0
k(T, 0, 'kneel_hurt', TX, face=R)
k(T, 30, 'kneel_hurt', TX, face=R, L=(.05, .1))
k(T, 38, 'kneel_hurt', TX, face=R, L=(-.4, -.2), ease='snap')
k(T, 56, 'stand', TX, face=R, ease='io', sw=-80)
k(T, 66, 'guard', TX, face=R, ease='snap')
sc.add_fx(Projectile(0, 38, (TX + .05, 1.3), (TX + .05, 1.3), fly=0, stick_fn=lambda f: T.joints(f)['sh']))
ep.hurt(38, (TX, 1.35), cut=True, dirx=-1)
sc.add_fx(Bubble(38, 14, T, 'AAH!', size=80, up=220))
sc.cut(0, TX, 1.4, 330, 0)
sc.camkey(60, TX, 1.4, 300, 0, 'io')
sc.add_fx(Door(0, 120, TX + 4.0, numeral='V', w=2.4, h=4.2, open_at=64, open_dur=20))
sc.sfx(64, 'scrape', dur=1.0, gain=.4)
k(D, 76, 'guard', TX + 4.0, face=Lf, ease='step')
k(D, 94, 'guard', TX + 4.0, face=Lf)
k(D, 95, 'guard', 40.0, face=Lf, ease='step')
sc.cut(70, TX + 2.8, 1.6, 230, 0)
ep.boss_card(78, 'V', 'ANDHERA')
sc.sfx(70, 'drone', dur=2.0, gain=.6, verb=.5)

# ------------------------------------------------------------------ 2. cut from nowhere
sc.cut(100, TX, 1.3, 300, 0)
strike(110, TX - 1.0, R)
k(T, 113, 'stagger', TX + .1, face=R, ease='snap')
k(T, 118, 'windup_h', TX, face=Lf, ease='snap')
k(T, 122, 'slash_h', TX - .2, face=Lf, ease='snap')
T.trails.append((118, 122))
ep.swing(118)
sc.add_fx(Bubble(126, 14, T, 'WHERE?!', size=76, up=220))
lightning(138)
k(D, 137, 'guard', 40.0, face=Lf, ease='step')
k(D, 138, 'low_stance', TX + 2.4, face=Lf, ease='step')
k(D, 146, 'low_stance', TX + 2.4, face=Lf)
k(D, 147, 'guard', 40.0, face=Lf, ease='step')
k(T, 140, 'guard', TX - .2, face=R, ease='snap')
sc.cut(136, TX + 1.2, 1.4, 240, 0)
ep.walk(T, 146, 158, TX - .2, TX + 1.6, R, step=3, run=True)
k(T, 160, 'windup_h', TX + 1.8, face=R, ease='snap')
k(T, 163, 'slash_h', TX + 2.1, face=R, ease='snap')
T.trails.append((160, 163))
ep.swing(160)
TX += 2.1
strike(172, TX + .9, Lf, 'overhead_top', 'overhead_down', y=1.9, big=True)
X1 = ep.knock(T, 172, TX, R, dist=1.6)
sc.cut(166, TX, 1.4, 280, 6)
sc.slowmo(171, 176, .3)

# ------------------------------------------------------------------ 3. up again, cut again and again (beaten #2)
g = ep.getup(T, 196, X1, R)
strike(g + 10, X1 + .9, Lf)
k(T, g + 13, 'stagger', X1 - .1, face=R, ease='snap')
strike(g + 22, X1 - 1.0, R)
k(T, g + 25, 'stagger', X1 + .1, face=Lf, ease='snap')
strike(g + 32, X1 + .9, Lf, big=True)
k(T, g + 35, 'kneel_hurt', X1, face=R, ease='in')
k(T, g + 60, 'kneel_hurt', X1, face=R)
T.tremble.append((g + 35, g + 60, .012))
sc.cut(g, X1, 1.3, 300, 0)
sc.cut(g + 22, X1, 1.0, 380, -6)
sc.cut(g + 32, X1, 1.2, 330, 6)
sc.add_fx(Grade(g + 36, 24, 'blur', amount=.6, fade=6))
sc.sfx(g + 40, 'heartbeat', gain=.9)

# ------------------------------------------------------------------ 4. the window: Chhoti
FW = g + 62
WX = 300.0
mask.visible = chh.visible = (FW, FW + 50)
sc.add_fx(Block(FW, 50, [(WX - 3, 0, WX + 3, 6, '#1d1d1d'), (WX - 1.3, .3, WX + 1.6, 3.6, '#c9a35a'),
                         (WX - 1.3, .3, WX + 1.6, .45, '#3a3633')]))
k(mask, FW - 1, 'lift', WX + .5, face=Lf, ease='step', sword=False)
k(mask, FW + 50, 'lift', WX + .5, face=Lf, sword=False)
for f in range(FW - 1, FW + 51, 2):
    hx, hy = mask.joints(f)['L']
    k(chh, f, 'kick_dangle', hx, hy - .72 * chh.scale, face=R, ease='lin', sword=False)
chh.tremble.append((FW, FW + 50, .02))
sc.cut(FW, WX + .2, 1.6, 280, 0)
sc.camkey(FW + 48, WX + .2, 1.6, 330, 0, 'io')
sc.add_fx(Bubble(FW + 6, 40, chh, 'BHAIYA!', size=96, up=200))
sc.sfx(FW, 'ring', f=1700, dur=1.2, gain=.2, verb=.6)

# ------------------------------------------------------------------ 5. rage, revealed, kicked into the shaft
FR = FW + 50
k(T, FR, 'kneel_hurt', X1, face=R)
k(T, FR + 8, 'low_stance', X1, face=R, ease='snap')
T.ghosts.append((FR + 10, FR + 22))
sc.cut(FR, X1, 1.1, 420, 4)
sc.sfx(FR + 8, 'shing', dur=.8, gain=.6, verb=.5)
lightning(FR + 16, 1.2)
DXR = X1 + 2.4
k(D, FR + 15, 'guard', 40.0, face=Lf, ease='step')
k(D, FR + 16, 'guard', DXR, face=Lf, ease='step')
ep.walk(T, FR + 12, FR + 20, X1, DXR - 1.0, R, step=2, run=True)
k(T, FR + 22, 'windup_h', DXR - 1.0, face=R, ease='snap')
k(T, FR + 25, 'overhead_mid', DXR - .85, face=R, ease='snap')
T.trails.append((FR + 22, FR + 25))
k(D, FR + 24, 'parry_high', DXR, face=Lf, ease='snap')
lightning(FR + 25, .8)
ep.clash(FR + 25, T, D, big=True, freq=480)
k(D, FR + 28, 'chamber', DXR, face=Lf, ease='snap')
k(D, FR + 31, 'kick', DXR - .1, face=Lf, ease='snap')
k(D, FR + 40, 'guard', DXR, face=Lf, ease='io')
ep.hurt(FR + 31, (DXR - .8, 1.0), big=True, dirx=-1)
k(T, FR + 32, 'hit_fly', DXR - 1.8, 1.6, face=R, ease='snap')
k(T, FR + 40, 'hit_fly', DXR - 4.5, 1.2, face=R, ease='lin')
sc.slowmo(FR + 24, FR + 33, .25)
sc.cut(FR + 20, DXR - .6, 1.5, 250, -4)
sc.camkey(FR + 40, DXR - 2.6, 1.3, 230, -6, 'lin')
# the fall
FF = FR + 42
GY = 40.0
k(T, FF, 'hit_fly', 200.0, GY + 6, face=R, ease='step', rot=40)
k(T, FF + 26, 'hit_fly', 200.2, GY - 6, face=R, ease='in', rot=220)
sc.cut(FF, 200.0, GY + 4, 240, 8)
sc.camkey(FF + 26, 200.1, GY - 4, 300, 14, 'in')
sc.add_fx(SpeedLines(FF, 26, angle=90, n=44, alpha=.55))
sc.add_fx(Bubble(FF + 2, 20, T, 'CHHOTI!', size=84, up=220))
sc.sfx(FF, 'whoosh', dur=1.0, f0=1600, f1=90, gain=1.0, verb=.6)
sc.slowmo(FF, FF + 12, .5)
# the crash
FC = FF + 27
k(T, FC, 'lie_front', 0.0, face=R, ease='step')
k(T, FC + 120, 'lie_front', 0.0, face=R)
sc.add_fx(Smoke(FC, (0, 0), size=1.3, dur=40, seed=FC))
sc.add_fx(Debris(FC, (0, .05), n=26, seed=FC, spread=1.5))
sc.add_fx(Debris(FC + 3, (.3, 2.5), n=14, seed=FC + 1, spread=1.0))
sc.add_fx(Flash(FC, 3, 'white'))
sc.shake(FC, 22, 80)
sc.sfx(FC, 'boom', gain=1.0, verb=.7)
sc.sfx(FC, 'crunch', gain=1.0)
sc.cut(FC, 0, 1.0, 230, 0)
sc.camkey(FC + 40, 0, .8, 260, 0, 'io')
# silence... then the hand twitches
FH = FC + 56
hp = T.joints(FH)['R']
sc.cut(FH, hp[0], hp[1] + .1, 900, 0)
T.tremble.append((FH + 14, FH + 22, .03))
T.tremble.append((FH + 30, FH + 34, .03))
sc.sfx(FH + 14, 'heartbeat', gain=1.0)
sc.sfx(FH + 30, 'heartbeat', gain=1.0)
END = ep.end_card(FH + 46, 6)

# ------------------------------------------------------------------ extra fight rounds
D.alpha_fn = (lambda f, a0=D.alpha_fn: 1.0 if f >= 20000 else a0(f))
s0, s1 = ep.fight_round(g, T, D, seconds=9, theme='dark', hero_hits=2, seed=51)
for ff in range(s0 + 20, s1, 70):
    sc.add_fx(Flash(ff, 4, 'white', strength=.55))
    sc.sfx(ff, 'boom', f0=45, dur=1.4, gain=.7, verb=.8)
s0, s1 = ep.fight_round(FR + 10, T, D, seconds=8, theme='dark', hero_hits=1, seed=52)
for ff in range(s0 + 10, s1, 60):
    sc.add_fx(Flash(ff, 4, 'white', strength=.55))
    sc.sfx(ff, 'boom', f0=45, dur=1.4, gain=.7, verb=.8)

ep.finish([(0, 'tension'), (70, 'boss'), (100, 'fight'), (g + 36, 'tension'), (FW, 'sad'), (FR + 8, 'fight'),
           (FF, 'sad'), (FC, 'silence'), (FH + 46, 'sting')], end=END)
