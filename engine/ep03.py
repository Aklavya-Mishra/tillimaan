"""TILLIMAAN S1E3 - ZANJEER (The Chain).
Door III: a chain-sickle fighter with huge reach. He rips Tilli's sword away; Tilli fights barehanded,
gets thrown right next to his sword, cuts the chain and finishes him. Cliff: the Mask cuts the rope bridge.
"""
from s1lib import *
from engine import _draw_sickle

ep = Ep(3, 'ZANJEER')
sc = ep.sc
k, T = ep.k, ep.tilli
Z = ep.char('zanjeer', CHAR, sword=True, eyes=RED, scale=1.35, weapon='sickle', hidden_until=0)
mask = ep.char('mask', CHAR, sword=True, mask=True, scale=1.08, hidden_until=10 ** 6)

ZX = 6.2
THROWS = []          # (f0, f_hit, f_back, target)


def hand(f):
    return Z.joints(f)['R']


def sickle_at(f):
    """Position of the sickle head and whether it is on the chain (flying) at frame f."""
    for f0, fh, fb, tgt in THROWS:
        if f0 <= f < fh:
            u = EASE['out']((f - f0) / (fh - f0))
            return lerp2(hand(f), tgt, u), True
        if fh <= f < fb:
            u = EASE['in']((f - fh) / (fb - fh))
            return lerp2(tgt, hand(f), u), True
    h = hand(f)
    if ORBIT[0] <= f < ORBIT[1]:
        a = f * .55
        return (h[0] + .6 * math.cos(a), h[1] + .6 * math.sin(a) + .1), True
    return (h[0] + .05, h[1] - .25), False


ORBIT = (20, 74)
CUT_F = [10 ** 6]


class Sickle(FX):
    layer = 1

    def draw(self, c, f, s):
        if f >= 20000:
            return
        if f >= CUT_F[0]:
            h = hand(f)
            c.drawLine(*h, h[0] + .08, h[1] - .7, stroke_paint(col('#8a8a8a'), .025))
            return
        p, on_chain = sickle_at(f)
        if on_chain:
            ch = stroke_paint(col('#8a8a8a'), .025)
            ch.setPathEffect(skia.DashPathEffect.Make([.05, .025], f * .01))
            c.drawLine(*hand(f), *p, ch)
        _draw_sickle(c, dict(swa=(f * 47) % 360 if on_chain else -100, R=p, s=1.35), 1.0)


sc.add_fx(Sickle(0, 10 ** 6))


def throw(f0, tgt, fly=6, back=8):
    THROWS.append((f0, f0 + fly, f0 + fly + back, tgt))
    k(Z, f0 - 4, 'windup_h', ZX, face=Lf, ease='snap', sword=False)
    k(Z, f0, 'slash_h', ZX - .1, face=Lf, ease='snap', sword=False)
    k(Z, f0 + fly + back, 'guard', ZX, face=Lf, ease='io', sword=False)
    sc.sfx(f0, 'whoosh', dur=.3, f0=300, f1=2400, gain=.8)
    sc.sfx(f0 + 1, 'scrape', dur=.3, gain=.3)
    return f0 + fly


# ------------------------------------------------------------------ 1. enter, the chain spins
ep.title_card()
sc.add_fx(Door(0, 90, -1.2, numeral='III', w=2.4, h=4.2, open_at=-60, open_dur=10))
ep.walk(T, 0, 44, -1.0, 2.4, R, step=7)
k(T, 50, 'guard', 2.5, face=R, ease='snap')
k(Z, 0, 'stand', ZX, face=Lf, sword=False)
k(Z, 20, 'giant_raise', ZX, face=Lf, ease='io', sword=False, L=(-.3, -.5))
k(Z, 70, 'giant_raise', ZX, face=Lf, sword=False, L=(-.3, -.5))
for f in range(22, 74, 10):
    sc.sfx(f, 'whoosh', dur=.25, f0=200, f1=700, gain=.35)
sc.cut(0, 1.2, 1.6, 240, 0)
sc.camkey(44, 2.0, 1.6, 260, 0, 'io')
sc.cut(56, ZX, 2.6, 250, -6)
sc.camkey(74, ZX - .3, 2.4, 280, -8, 'io')
ep.boss_card(58, 'III', 'ZANJEER', dark=False)

# ------------------------------------------------------------------ 2. throws: parried, then the sword is ripped away
k(Z, 74, 'guard', ZX, face=Lf, sword=False)
fh = throw(80, (3.05, 1.35))
k(T, 83, 'parry_mid', 2.5, face=R, ease='snap')
ep.spark(fh, (3.05, 1.35), 560)
sc.cut(78, 4.3, 1.6, 200, 0)
fh = throw(104, (2.9, 1.0), fly=6, back=10)
k(T, 106, 'parry_low', 2.5, face=R, ease='snap')
ep.spark(fh, (2.9, 1.0), 480)
sc.sfx(fh, 'scrape', dur=.5, gain=.6)
YANK = fh + 4
k(Z, YANK, 'hop_back', ZX + .2, 1.0 * 1.35, face=Lf, ease='snap', sword=False)
k(T, YANK - 1, 'parry_low', 2.5, face=R)
k(T, YANK + 2, 'stagger', 2.75, face=R, ease='snap', sword=False)
k(T, YANK + 14, 'guard', 2.6, face=R, ease='io', sword=False)
tj = T.joints(YANK)
SWORD = sc.add_fx(Limb(YANK, [T.blade(tj)[2], tj['R']], PURPLE, 0, vel=(-2.4, 4.6), spin=900, dur=400,
               weapon_j=dict(swa=tj['swa'], s=1.0, weapon='katana', ribbon=LILAC, sword=True), bleed=False))
sc.sfx(YANK, 'shing', dur=.6, gain=.6)
sc.sfx(YANK + 30, 'swordhit', f=900, gain=.3)
sc.add_fx(Flash(YANK, 2, 'invert'))
sc.cut(102, 3.6, 1.4, 260, 4)
sc.cut(YANK + 2, 1.0, 2.0, 230, -4)
sc.slowmo(YANK, YANK + 8, .3)
k(T, YANK + 26, 'stand', 2.6, face=R, ease='io', sword=False, R=(.35, -.1))
sc.add_fx(Bubble(YANK + 22, 22, T, '!!', size=80, up=220))

# ------------------------------------------------------------------ 3. barehanded: cut down (beaten #1)
fh = throw(156, (2.7, 1.15), fly=5)
k(T, 158, 'guard', 2.6, face=R, sword=False)
ep.hurt(fh, (2.7, 1.15), cut=True, dirx=-1)
X1 = ep.knock(T, fh, 2.6, R, dist=1.8)
sc.slowmo(fh - 1, fh + 4, .3)
sc.cut(150, 4.0, 1.4, 230, 0)
sc.cut(fh + 1, 1.4, 1.1, 300, 6)
g = ep.getup(T, fh + 22, X1, R)
k(T, g, 'guard', X1, face=R, sword=False)
# low sweep -> leap over, run in, punch + kick
F4 = g + 10
fh = throw(F4, (X1 + .3, .25), fly=6, back=8)
k(T, F4 + 2, 'crouch', X1, face=R, ease='snap', sword=False)
k(T, F4 + 5, 'leap', X1 + .5, 1.9, face=R, ease='out', sword=False)
k(T, F4 + 11, 'land', X1 + 1.3, face=R, ease='in', sword=False)
sc.sfx(F4 + 5, 'whoosh', dur=.3, f0=300, f1=1200, gain=.6)
sc.slowmo(F4 + 3, F4 + 9, .3)
sc.cut(F4, X1 + 1.5, 1.4, 260, -5)
ep.walk(T, F4 + 13, F4 + 25, X1 + 1.3, ZX - 1.15, R, step=4, run=True, sword=False)
FP = F4 + 28
k(T, FP, 'slash_h', ZX - 1.0, face=R, ease='snap', sword=False)
ep.hurt(FP, (ZX - .3, 1.6), dirx=1, hero=False)
k(Z, FP + 2, 'stagger', ZX + .1, face=Lf, ease='snap', sword=False)
k(T, FP + 5, 'chamber', ZX - 1.0, face=R, ease='snap', sword=False)
k(T, FP + 8, 'kick', ZX - .9, face=R, ease='snap', sword=False)
ep.hurt(FP + 8, (ZX - .3, 1.1), dirx=1, hero=False)
k(Z, FP + 10, 'stagger', ZX + .3, face=Lf, ease='snap', sword=False)
sc.cut(FP - 4, ZX - .5, 1.6, 300, 6)
# grabbed and thrown (beaten #2) - lands next to his sword
FG = FP + 18
k(Z, FG, 'grab', ZX + .1, face=Lf, ease='snap', sword=False)
k(T, FG, 'guard', ZX - .9, face=R, sword=False)
for f in range(FG + 1, FG + 14, 2):
    hx, hy = Z.joints(f)['L']
    k(T, f, 'dangle' if f < FG + 6 else 'kick_dangle', hx, hy - .72, face=R, ease='lin', sword=False)
k(Z, FG + 10, 'lift', ZX + .1, face=Lf, ease='io', sword=False)
k(Z, FG + 16, 'bh_hit', ZX, face=Lf, ease='snap', sword=False)
k(Z, FG + 30, 'guard', ZX, face=Lf, ease='io', sword=False)
k(T, FG + 16, 'hit_fly', ZX - 2.4, 2.4, face=R, ease='snap', sword=False)
k(T, FG + 24, 'hit_fly', 1.4, 1.4, face=R, ease='lin', sword=False)
k(T, FG + 29, 'lie', .4, face=R, ease='in', sword=False)
k(T, FG + 38, 'lie', .1, face=R, ease='out', sword=False)
ep.hurt(FG + 29, (.4, .3), big=True, dirx=-1)
sc.sfx(FG + 16, 'whoosh', dur=.5, f0=900, f1=200, gain=.9)
sc.cut(FG, ZX - .4, 2.0, 250, -4)
sc.cut(FG + 20, 1.2, 1.4, 230, 0)
sc.add_fx(Grade(FG + 30, 30, 'blur', amount=.6, fade=6))
sc.sfx(FG + 34, 'heartbeat', gain=.8)
# the sword is right there
FR = FG + 46
PICK = FR + 18
SWORD.dur = PICK - YANK
hx = SWORD.point(PICK, 1)[0]          # hilt position on the ground
k(T, FR, 'reach', hx + .75, face=Lf, ease='io', sword=False)
k(T, FR + 12, 'reach', hx + .7, face=Lf, sword=False)
sc.cut(FR - 4, hx + .2, .5, 520, 0)
k(T, PICK, 'kneel_hurt', hx, face=R, ease='step')
k(T, PICK + 6, 'kneel_hurt', hx, face=R)
k(T, PICK + 14, 'guard', hx + .1, face=R, ease='snap')
sc.add_fx(Flash(PICK + 1, 6, 'white', strength=.5))
sc.sfx(PICK + 1, 'shing', dur=1.0, gain=.7, verb=.5)
sc.cut(PICK - 2, hx + .2, 1.1, 360, 5)
k(Z, PICK + 6, 'guard', ZX, face=Lf, sword=False)
TX = hx + .1

# ------------------------------------------------------------------ 4. cut the chain, finish him
F5 = PICK + 22
CP = (TX + .85, 1.25)
fh = throw(F5, CP, fly=7, back=10)
k(T, fh - 3, 'windup_h', TX, face=R, ease='snap')
k(T, fh, 'slash_h', TX + .3, face=R, ease='snap')
T.trails.append((fh - 3, fh))
CUT_F[0] = fh
ep.spark(fh, CP, 700)
sc.add_fx(Limb(fh, [CP], CHAR, 0, vel=(-.6, 3.5), spin=1100, dur=400,
               weapon_j=dict(swa=0, s=1.35, weapon='sickle', sword=True), bleed=False))
sc.add_fx(Flash(fh + 1, 10, 'radial', center=CP))
sc.slowmo(fh - 2, fh + 6, .25)
THROWS[-1] = (F5, fh, fh, CP)
k(Z, fh + 4, 'stagger', ZX + .1, face=Lf, ease='snap', sword=False)
sc.cut(F5 - 2, TX + 1.8, 1.4, 250, 0)
ep.walk(T, fh + 8, fh + 22, TX + .3, ZX - 1.5, R, step=3, run=True)
FK = fh + 26
ep.kill(T, Z, FK, 'arm', reach=1.1)
ep.kill(T, Z, FK + 22, 'half', reach=1.0, slow=True)
sc.cut(fh + 8, 2.8, 1.5, 230, 4)
sc.cut(FK - 3, ZX - .5, 1.6, 300, -5)
sc.cut(FK + 18, ZX - .4, 1.5, 270, 6)
sc.camkey(FK + 60, ZX - .6, 1.4, 240, 2, 'io')

# ------------------------------------------------------------------ 5. the rope bridge
FB = FK + 70
GY = 30.0
BX0, BX1 = 100.0, 112.0
sc.theme(FB, 'dark')
sc.add_fx(Block(FB, 400, [(BX0, GY - .06, BX1, GY, '#5a3d24')] + [(x, GY - .1, x + .12, GY + .02, '#3c2816') for x in
                                                                    [BX0 + i * .5 for i in range(24)]],
                fall=(FB + 52, (BX1, GY), 80, 18)))
sc.add_fx(Block(FB, 400, [(BX1, 0, BX1 + 6, GY, '#3a3633'), (BX0 - 6, 0, BX0, GY, '#3a3633')]))
ep.walk(T, FB, FB + 40, BX0 + 5, BX0 + 9.4, R, step=8, gy=GY)
k(T, FB + 46, 'guard', BX0 + 9.5, face=R, ease='snap', gy=GY)
MX = BX1 + 1.2
k(mask, FB - 1, 'stand', MX, face=Lf, ease='step', sword=True, gy=GY)
mask.visible = (FB, FB + 200)
k(mask, FB + 44, 'windup_h', MX, face=Lf, ease='io', gy=GY)
k(mask, FB + 50, 'overhead_down', MX - .3, face=Lf, ease='snap', gy=GY)
mask.trails.append((FB + 44, FB + 50))
sc.add_fx(Bubble(FB + 26, 18, mask, 'GOODBYE, BOY.', size=80, up=250))
sc.sfx(FB + 50, 'shing', dur=.5, gain=.7)
sc.sfx(FB + 52, 'crunch', gain=.6)
sc.cut(FB, BX0 + 7.5, GY + 1.3, 190, 0)
sc.camkey(FB + 40, BX0 + 11.0, GY + 1.3, 200, 0, 'io')
# fall
k(T, FB + 54, 'stagger', BX0 + 9.5, face=R, ease='snap', gy=GY)
k(T, FB + 60, 'hit_fly', BX0 + 9.3, GY - .5, face=R, ease='in', rot=40)
k(T, FB + 80, 'hit_fly', BX0 + 8.9, GY - 9, face=R, ease='in', rot=200)
sc.camkey(FB + 56, BX0 + 9.6, GY, 230, 0, 'io')
sc.camkey(FB + 80, BX0 + 9.0, GY - 7, 300, 10, 'in')
sc.add_fx(SpeedLines(FB + 62, 18, angle=90, n=40, alpha=.5))
sc.sfx(FB + 58, 'whoosh', dur=1.0, f0=1500, f1=100, gain=1.0, verb=.6)
sc.slowmo(FB + 54, FB + 60, .3)
END = ep.end_card(FB + 80, 4)

# ------------------------------------------------------------------ extra fight rounds
ep.skips.append((30, 44))
ep.fight_round(97, T, Z, seconds=9, hero_hits=1, seed=31)
ep.fight_round(PICK + 15, T, Z, seconds=10, hero_hits=1, seed=32)

ep.finish([(0, 'tension'), (56, 'boss'), (YANK + 10, 'tension'), (156, 'fight'), (FG + 30, 'sad'),
           (PICK - 2, 'heroic'), (FB, 'tension'), (FB + 54, 'silence'), (FB + 80, 'sting')], end=END)
