"""Shared toolkit for TilliMaan Season 1 episodes (Das Darwaze).
Each episode script: ep = Ep(n, 'NAME'); sc = ep.sc; ... author ...; ep.finish(sections)
"""
import math
import os
import sys

from engine import *
from engine import _matte_stroke  # noqa
from poses import P, HIP
import sfx
import music

STYLE['figure'] = 'matte'
PURPLE = col('#7b4c90')
LILAC = col('#b394c4')
CHAR = col('#222224')
RED = col('#ff3b2f')
GREY = col('#6e6e6e')
R, Lf = 1, -1
ATTACKS = [('windup_h', 'slash_h', 'parry_low'), ('rise_slash_w', 'rise_slash', 'parry_mid'),
           ('windup_h', 'overhead_mid', 'parry_high')]
NEXT_TIME = 'TOMORROW  ·  7:30 PM'


def seg_hit(a0, a1, b0, b1):
    d1 = (a1[0] - a0[0], a1[1] - a0[1]); d2 = (b1[0] - b0[0], b1[1] - b0[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) > 1e-9:
        t = ((b0[0] - a0[0]) * d2[1] - (b0[1] - a0[1]) * d2[0]) / den
        s = ((b0[0] - a0[0]) * d1[1] - (b0[1] - a0[1]) * d1[0]) / den
        if 0 <= t <= 1 and 0 <= s <= 1:
            return (a0[0] + d1[0] * t, a0[1] + d1[1] * t)
    best = None
    for i in range(11):
        p = lerp2(a0, a1, i / 10)
        for j in range(11):
            q = lerp2(b0, b1, j / 10)
            d = math.hypot(p[0] - q[0], p[1] - q[1])
            if best is None or d < best[0]:
                best = (d, lerp2(p, q, .5))
    return best[1]


class Ledge(FX):
    layer = 0

    def __init__(self, f0, dur, x, y):
        super().__init__(f0, dur)
        self.x, self.y = x, y

    def draw(self, c, f, s):
        c.drawRect(skia.Rect(self.x - 1.2, self.y - .4, self.x + 1.4, self.y), fill_paint(col('#5a5450')))
        c.drawRect(skia.Rect(self.x - 1.2, 0, self.x - .9, self.y - .4), fill_paint(col('#4a4540')))
        c.drawRect(skia.Rect(self.x - .8, self.y + 1.9, self.x + .8, self.y + 2.1), fill_paint(col('#d9a521'), .5))


class Ep:
    def __init__(self, n, name, title=None, sc=None, tilli=None):
        self.n, self.name = n, name
        self.title = title or name
        self.sc = sc or Scene(0)
        self.inserts, self.skips = [], []
        self.tilli = tilli or self.char('tilli', PURPLE)
        if n >= 3:
            self.tilli.ribbon = LILAC
        self.mod = os.path.splitext(os.path.basename(sys.argv[0]))[0] if sys.argv and sys.argv[0] else f'ep{n:02d}'

    # ------------------------------------------------------------ cast
    def char(self, name, color, hidden_until=None, **kw):
        ch = self.sc.add(Character(name, color, P, **kw))
        ch.trails, ch.ghosts, ch.tremble = [], [], []
        if hidden_until is not None:
            ch.visible = (hidden_until, 10 ** 9)
        return ch

    # ------------------------------------------------------------ keys
    def k(self, ch, f, pose, x, y=None, face=1, ease='io', gy=0.0, **o):
        if y is None:
            y = HIP.get(pose, .8) * ch.scale + gy
        ch.key(f, pose, x, y, face, ease, gy=gy, **o)

    def walk(self, ch, f0, f1, x0, x1, face, step=6, run=False, gy=0.0, sound=True, **o):
        fs = list(range(int(f0), int(f1) + 1, step))
        for i, f in enumerate(fs):
            u = (f - f0) / max(1, f1 - f0)
            x = lerp(x0, x1, u)
            if run:
                self.k(ch, f, 'run_a' if i % 2 == 0 else 'run_b', x, .8 * ch.scale + gy, face, 'lin', gy=gy, **o)
            else:
                self.k(ch, f, 'walk_a' if i % 2 == 0 else 'walk_b', x, face=face, ease='lin', gy=gy, **o)
            if sound and i % 2 == 0:
                if ch.scale < 1.5:
                    self.sc.sfx(f, 'step', gain=.3)
                else:
                    self.sc.sfx(f, 'thud', f0=70, gain=.5)
                    self.sc.shake(f, 5, 10 * ch.scale)

    def x_of(self, ch, f):
        return ch.state(f)[0]

    # ------------------------------------------------------------ hits
    def swing(self, f, gain=.7):
        self.sc.sfx(f, 'whoosh', dur=.2, f0=500, f1=3000, gain=gain)

    def clash(self, f, a, b, big=False, freq=540):
        sc = self.sc
        _, a0, a1 = a.blade(a.joints(f))
        _, b0, b1 = b.blade(b.joints(f))
        p = seg_hit(a0, a1, b0, b1)
        sc.add_fx(Sparks(f, p, n=26 if big else 16, dur=10 if big else 7, seed=int(f * 7), scale=1.3 if big else 1.0))
        sc.add_fx(Flash(f, 2 if big else 1, 'invert'))
        if big:
            sc.add_fx(Flash(f + 2, 10, 'radial', center=p, strength=.9))
            sc.add_fx(Ring(f, p, dur=9, r1=1.5, flat=1.0))
        sc.shake(f, 10 if big else 7, 40 if big else 24)
        sc.sfx(f, 'swordhit', f=freq, gain=1.0 if big else .85, verb=.18)
        if big:
            sc.sfx(f, 'boom', gain=.7, verb=.35)
        return p

    def spark(self, f, pos, freq=380):
        self.sc.add_fx(Sparks(f, pos, n=14, dur=7, seed=int(f * 3)))
        self.sc.add_fx(Flash(f, 1, 'invert'))
        self.sc.shake(f, 6, 22)
        self.sc.sfx(f, 'swordhit', f=freq, gain=.8, verb=.2)

    def hurt(self, f, pos, big=False, dirx=-1, cut=False, hero=True):
        """A blow lands on someone: red blood, shake, thud; red screen edge if it is the hero."""
        sc = self.sc
        sc.add_fx(Flash(f, 2, 'invert'))
        if hero:
            sc.add_fx(Flash(f + 2, 10, 'red', strength=.9 if big else .6))
        sc.add_fx(Ring(f, pos, dur=8, r1=1.2 if big else .8, flat=1.0))
        sc.add_fx(Ink(f, pos, dur=60, n=22 if (big or cut) else 10, vel=(dirx * 1.6, 1.2), spread=1.0, emit=4, seed=int(f)))
        sc.shake(f, 14, 55 if big else 38)
        if cut:
            sc.add_fx(SlashLine(f, 10, (pos[0] - .4, pos[1] + .3), (pos[0] + .4, pos[1] - .3), width=.03))
            sc.sfx(f, 'splat', gain=.7)
            sc.sfx(f, 'shing', dur=.4, gain=.4)
        else:
            sc.sfx(f, 'thud', f0=170, gain=1.0)
        sc.sfx(f, 'boom', gain=.9 if big else .55, verb=.3)
        if big:
            sc.sfx(f, 'crunch', gain=.6)

    def knock(self, ch, f, x, face, dist=2.0, h=1.2, land='lie'):
        """Knocked backwards (away from where `ch` faces). Lands on the ground. Returns landing x."""
        d = -face
        self.k(ch, f + 1, 'hit_fly', x + d * dist * .3, h * ch.scale, face, 'snap')
        self.k(ch, f + 6, 'hit_fly', x + d * dist * .75, .75 * ch.scale, face, 'lin')
        xl = x + d * dist
        self.k(ch, f + 9, land, xl, face=face, ease='in')
        self.k(ch, f + 16, land, xl + d * .35, face=face, ease='out')
        self.sc.add_fx(Dust(f + 9, (xl, 0), vx=d * 2, n=8, dur=20, seed=f))
        self.sc.sfx(f + 9, 'thud', f0=110, gain=.8)
        self.sc.sfx(f + 10, 'skid', dur=.4, gain=.5)
        return xl + d * .35

    def getup(self, ch, f, x, face, slow=1.0):
        self.k(ch, f + int(8 * slow), 'kneel_hurt', x, face=face, ease='io')
        self.k(ch, f + int(18 * slow), 'stagger', x, face=face, ease='io')
        self.k(ch, f + int(24 * slow), 'guard', x, face=face, ease='snap')
        return f + int(24 * slow)

    def exchange(self, f0, a, b, xa, xb, beats, gap=8, start=0, freqs=(520, 600, 470, 640)):
        f = f0
        for i in range(beats):
            att, dfn = (a, b) if i % 2 == 0 else (b, a)
            xatt, xdef = (xa, xb) if att is a else (xb, xa)
            fa = 1 if xatt < xdef else -1
            wind, strike, parry = ATTACKS[(i + start) % len(ATTACKS)]
            step = .18 * fa
            self.k(att, f + 2, wind, xatt, face=fa, ease='snap')
            self.k(att, f + 5, strike, xatt + step, face=fa, ease='snap')
            self.k(dfn, f + 4, parry, xdef, face=-fa, ease='snap')
            self.k(dfn, f + 7, parry, xdef + step * .6, face=-fa, ease='out')
            att.trails.append((f + 2, f + 5))
            self.swing(f + 2)
            self.clash(f + 5, att, dfn, freq=freqs[i % len(freqs)])
            if att is a:
                xa += step; xb += step * .6
            else:
                xb += step; xa += step * .6
            f += gap
        return f, xa, xb

    def kill(self, att, vic, f, how='half', reach=1.0, slow=False, wind='windup_h', strike='slash_h', gy=0.0):
        """`att` slashes `vic` at frame f. how: half | arm | head | leg | arm_l.
        Places att `reach` in front of vic. Victim reacts and ends on the ground (except 'arm': stays alive)."""
        sc = self.sc
        xv = self.x_of(vic, f)
        fa = 1 if self.x_of(att, f - 5) < xv else -1
        xa = xv - fa * reach * max(1, vic.scale * .8)
        self.k(att, f - 4, wind, xa - fa * .15, face=fa, ease='snap', gy=gy)
        self.k(att, f, strike, xa + fa * .15, face=fa, ease='snap', gy=gy)
        self.k(att, f + 10, strike, xa + fa * .2, face=fa, ease='out', gy=gy)
        att.trails.append((f - 4, f))
        self.swing(f - 4, .9)
        sc.add_fx(Flash(f, 2, 'invert'))
        sc.shake(f, 10, 40)
        sc.sfx(f, 'splat', gain=.9, verb=.25)
        sc.sfx(f, 'shing', dur=.5, gain=.45)
        fv = -fa
        if how == 'half':
            bisect(sc, vic, f + 1, d=fa)
            sc.sfx(f + 22, 'thud', f0=100, gain=.6)
            sc.sfx(f + 26, 'thud', f0=80, gain=.5)
        elif how in ('arm', 'arm_l'):
            sever(sc, vic, f + 1, 'R' if how == 'arm' else 'L', vel=(fa * 1.4, 2.6), spin=-fa * 700)
            self.k(vic, f + 4, 'stagger', xv + fa * .2, face=fv, ease='snap', gy=gy)
            self.k(vic, f + 14, 'kneel_hurt', xv + fa * .3, face=fv, ease='io', gy=gy)
            vic.tremble.append((f + 4, f + 40, .015))
            sc.sfx(f + 6, 'thud', f0=140, gain=.4)
        elif how == 'head':
            sever(sc, vic, f + 1, 'head', vel=(fa * 1.0, 3.0), spin=fa * -520)
            self.k(vic, f + 8, 'kneel_hurt', xv, face=fv, ease='in', gy=gy)
            self.k(vic, f + 22, 'kneel_hurt', xv, face=fv, gy=gy)
            self.k(vic, f + 32, 'lie_front', xv - fv * .3 * vic.scale, face=fv, ease='in', gy=gy)
            sc.sfx(f + 30, 'thud', f0=90, gain=.6)
        elif how == 'leg':
            sever(sc, vic, f + 1, 'F', vel=(fa * .8, 1.4), spin=-fa * 400)
            self.k(vic, f + 6, 'kneel_hurt', xv + fa * .1, face=fv, ease='in', gy=gy)
            sc.sfx(f + 6, 'thud', f0=90, gain=.7)
        if slow:
            sc.slowmo(f - 1, f + 6, .25)
        return xa

    def bijli(self, ch, f, x0, x1, gy=0.0, color=None):
        """The lightning strike: a blur-fast dash from x0 to x1 with afterimages. Returns the end frame."""
        sc = self.sc
        face = 1 if x1 > x0 else -1
        self.k(ch, f, 'low_stance', x0, face=face, gy=gy)
        self.k(ch, f + 2, 'dash', lerp(x0, x1, .5), .5 * ch.scale + gy, face, 'lin', gy=gy)
        self.k(ch, f + 4, 'dash', x1, .5 * ch.scale + gy, face, 'lin', gy=gy)
        self.k(ch, f + 8, 'follow', x1 + face * .3, face=face, ease='out', gy=gy)
        ch.ghosts.append((f, f + 10))
        sc.add_fx(SpeedLines(f - 1, 9, angle=0, n=48, alpha=.7))
        sc.add_fx(Flash(f + 2, 2, 'invert'))
        sc.add_fx(SlashLine(f + 2, 24, (x0, .6 + gy), (x1 + face * .3, .5 + gy), width=.06))
        sc.add_fx(Dust(f + 8, (x1 + face * .3, gy), vx=face * 2.5, n=9, dur=20, seed=f))
        sc.shake(f + 2, 12, 44)
        sc.sfx(f, 'whoosh', dur=.18, f0=800, f1=5000, gain=1.0)
        sc.sfx(f + 2, 'shing', gain=.8, verb=.3)
        sc.sfx(f + 2, 'boom', dur=.5, gain=.9, verb=.1)
        sc.sfx(f + 8, 'ring', dur=2.0, gain=.25)
        return f + 8

    # ------------------------------------------------------------ set pieces
    def title_card(self, f=2, dark=False):
        self.sc.add_fx(Flash(0, 3, 'white'))
        self.sc.add_fx(Text(f, 50, 'TILLIMAAN', y=H * .30, size=140, color='#f2f2f2' if dark else '#2a2a2a', fade=8))
        self.sc.add_fx(Text(f + 4, 46, f'EPISODE {self.n}  ·  {self.title}', y=H * .30 + 70, size=46, color='#8a1c1c', fade=8))
        self.sc.sfx(f, 'taiko', gain=.8, verb=.5)

    def boss_card(self, f, numeral, name, dark=True):
        self.sc.add_fx(Text(f, 36, f'DOOR  {numeral}', y=H * .24, size=60, color='#d9a521', fade=5))
        self.sc.add_fx(Text(f + 2, 34, name, y=H * .24 + 120, size=130, color='#ffffff' if dark else '#1c1c1c', fade=5))
        self.sc.sfx(f, 'taiko', gain=1.0, verb=.6)
        self.sc.sfx(f, 'boom', gain=.9, verb=.6)

    def mask_shot(self, mask, f, dur, x=300.0, y=6.0, bubble=None, laugh=True):
        """Cut to the Mask watching from a ledge. Caller cuts back after `dur`."""
        sc = self.sc
        yy = y + HIP['stand'] * mask.scale
        mask.visible = (f, f + dur + 16)
        self.k(mask, f - 1, 'stand', x, yy, face=Lf, ease='step', sword=False, gy=y)
        self.k(mask, f + dur, 'stand', x, yy, face=Lf, sword=False, head=10, gy=y)
        sc.add_fx(Ledge(f, dur, x, y))
        sc.cut(f, x, y + 1.0, 360, -6)
        sc.camkey(f + dur, x + .1, y + 1.0, 400, -6, 'io')
        if laugh:
            mask.tremble.append((f + 4, f + dur, .01))
        if bubble:
            sc.add_fx(Bubble(f + 3, dur - 3, mask, bubble, size=80, up=260))
        sc.sfx(f, 'drone', dur=dur / FPS, gain=.4, verb=.4)

    def end_card(self, f, nxt=None, lines=None):
        nxt = self.n + 1 if nxt is None else nxt
        lines = lines or [
            (f'PART {nxt}', 150, '#ffffff', .40, 0),
            (NEXT_TIME, 84, '#ffffff', .47, 6),
            ('Follow to not miss it', 56, '#d9a521', .58, 18),
            ('@tillimaan', 48, '#9a9a9a', .63, 24),
        ]
        end = f + 90
        self.sc.add_fx(EndCard(f, end - f + 10, lines))
        self.sc.sfx(f + 12, 'taiko', gain=1.0, verb=.6)
        self.card_f = f
        return end

    # ------------------------------------------------------------ output
    def finish(self, sections, clips=None, end=None):
        """sections: [(story_frame, mood)], first should be 0. Renders on CLI: sheet | audio | video."""
        sc = self.sc
        self.end = end
        sc.edit(build_clips(clips or [(0, end)], self.inserts, self.skips))
        sc._build_map()
        sc.frames = int(sc.length)
        total = sc.frames / FPS

        def om(s):
            o = sc.outs_of(s)
            return (max(o) if o else sc.out_of(s)) / FPS
        secs = []
        for i, (s0, mood) in enumerate(sections):
            a = om(s0) if s0 > 0 else 0
            b = om(sections[i + 1][0]) if i + 1 < len(sections) else total
            if b > a:
                secs.append((a, b, mood))
        for at, s0, s1, mood in self.inserts:
            o = sc.outs_of(s0)
            if o:
                secs = overlay(secs, o[0] / FPS, (o[0] + (s1 - s0)) / FPS, mood)
        self.sections = secs
        main = sys.modules.get('__main__')
        if main is not None and main.__name__ == '__main__' and                 os.path.basename(getattr(main, '__file__', '') or '').startswith(self.mod):
            self._cli(secs, total)

    def _cli(self, secs, total):
        sc = self.sc
        mode = sys.argv[1] if len(sys.argv) > 1 else 'sheet'
        tag = f'ep{self.n:02d}'
        print(tag, 'output frames', sc.frames, 'seconds', round(total, 1))
        if mode == 'sheet':
            frames = [int(a) for a in sys.argv[2:]] or list(range(0, sc.frames, 30))
            sc.contact_sheet(frames, f'out/{tag}_sheet.png', cols=8, scale=.18)
        else:
            score = music.build(secs, total + 1)
            sfx.mix(sc.audio_out(), sc.frames, FPS, f'out/{tag}.wav', music=score)
            if mode == 'video':
                os.makedirs('seasons/Season 1', exist_ok=True)
                os.makedirs('out/final', exist_ok=True)
                out = f'out/final/S1E{self.n:02d}_{self.name}.mp4'
                render_parallel(self.mod, sc, out, f'out/{tag}.wav', workers=7, tmpdir=f'out/chunks_{tag}')
                print('done', out)


def build_clips(base, inserts, skips):
    """base: [(a, b)] story ranges in play order. Cut out skips, then splice each insert (at, s0, s1, mood)
    in right after story frame `at` of the base clip that contains it."""
    clips = []
    for a, b in base:
        segs = [(a, b)]
        for sa, sb in skips:
            nxt = []
            for x, y in segs:
                if sb <= x or sa >= y:
                    nxt.append((x, y))
                else:
                    if x < sa:
                        nxt.append((x, sa))
                    if sb < y:
                        nxt.append((sb, y))
            segs = nxt
        clips += segs
    for at, s0, s1, mood in sorted(inserts):
        for i, (a, b) in enumerate(clips):
            if a <= at < b:
                clips[i:i + 1] = [(a, at), (s0, s1), (at, b)]
                break
    return [(a, b) for a, b in clips if b > a]


def overlay(secs, a, b, mood):
    out = []
    for x, y, m in secs:
        if y <= a or x >= b:
            out.append((x, y, m))
        else:
            if x < a:
                out.append((x, a, m))
            if y > b:
                out.append((b, y, m))
    out.append((a, b, mood))
    return sorted(out)


# ================================================================== fight rounds
import random as _random


def _round(self, at, a, b, seconds=10.0, theme='light', rain=False, hero_hits=1, seed=None, mood='fight',
           moves=None, b_armored=False):
    """Author a self-contained fight round between hero `a` and enemy `b` far away in story time and space,
    and splice it into the episode right after story frame `at`. Returns (s0, s1)."""
    sc = self.sc
    i = len(self.inserts)
    s0 = 20000 + 3000 * (i + 1)
    X0 = 1000.0 * (i + 1)
    rnd = _random.Random(seed if seed is not None else self.n * 100 + i)
    big = max(a.scale, b.scale)
    gap = 1.15 + .62 * (big - 1)
    xa, xb = X0 - gap / 2, X0 + gap / 2
    sc.theme(s0, theme)
    if rain:
        sc.add_fx(Rain(s0, int(seconds * 30) + 60, n=110, slant=.2, alpha=.3, seed=s0))
    self.k(a, s0 - 1, 'guard', xa, face=R, ease='step')
    self.k(b, s0 - 1, 'guard', xb, face=Lf, ease='step')
    self.k(a, s0, 'guard', xa, face=R, ease='step')
    self.k(b, s0, 'guard', xb, face=Lf, ease='step')
    st = dict(f=s0 + 2, xa=xa, xb=xb, hurt=0, last=None)
    end = s0 + int(seconds * 30)
    pool = moves or ['combo', 'exchange', 'lock', 'dodge', 'jump', 'kick', 'spin', 'combo_b', 'exchange']

    def cam(f, mid, z=None, rot=None):
        zz = (z or rnd.choice([230, 270, 320, 360])) / (big ** .75)
        sc.cut(f, mid, .95 * big + .25, zz, rot if rot is not None else rnd.choice([-7, -4, 0, 4, 7]))

    def armor(f, p):
        if b_armored:
            self.spark(f, p, 300)
            return True
        return False

    n = 0
    while st['f'] < end - 12:
        mv = rnd.choice(pool)
        if mv == st['last']:
            continue
        if n == 3 and st['hurt'] < hero_hits:
            mv = 'hurt'
        if n > 5 and st['hurt'] < hero_hits and rnd.random() < .4:
            mv = 'hurt'
        st['last'] = mv
        n += 1
        f, xa, xb = st['f'], st['xa'], st['xb']
        mid = (xa + xb) / 2
        if mv in ('combo', 'combo_b'):
            att, dfn = (a, b) if mv == 'combo' else (b, a)
            xt, xd = (xa, xb) if att is a else (xb, xa)
            fa = 1 if xt < xd else -1
            cam(f, mid)
            for j, (w, s_, p) in enumerate(ATTACKS):
                ff = f + j * 6
                self.k(att, ff, w, xt, face=fa, ease='snap')
                self.k(att, ff + 3, s_, xt + fa * .12, face=fa, ease='snap')
                self.k(dfn, ff + 2, p, xd, face=-fa, ease='snap')
                att.trails.append((ff, ff + 3))
                self.swing(ff)
                self.clash(ff + 3, att, dfn, freq=480 + 60 * j)
                xt += fa * .12
            xd += fa * .55
            self.k(dfn, f + 22, 'guard', xd, face=-fa, ease='out')
            self.k(att, f + 22, 'guard', xt, face=fa, ease='io')
            sc.add_fx(Dust(f + 19, (xd, 0), vx=fa * 2, n=6, dur=14, seed=f))
            sc.sfx(f + 19, 'skid', dur=.35, gain=.45)
            if att is a:
                xa, xb = xt, xd
            else:
                xa, xb = xd, xt
            f += 26
        elif mv == 'exchange':
            cam(f, mid, 300)
            f, xa, xb = self.exchange(f, a, b, xa, xb, 3, gap=7, start=rnd.randint(0, 2))
            f += 4
        elif mv == 'lock':
            xa, xb = mid - .42 * big ** .5, mid + .42 * big ** .5
            self.k(a, f + 3, 'lock', xa, face=R, ease='snap')
            self.k(b, f + 3, 'lock', xb, face=Lf, ease='snap')
            self.k(a, f + 21, 'lock', xa - .05, face=R)
            self.k(b, f + 21, 'lock', xb + .05, face=Lf)
            a.tremble.append((f + 4, f + 21, .012)); b.tremble.append((f + 4, f + 21, .012))
            p = (mid, 1.15 * big ** .4)
            for ff in range(f + 4, f + 21, 4):
                sc.add_fx(Sparks(ff, p, n=8, dur=5, seed=ff))
            self.clash(f + 3, a, b, big=True, freq=420)
            sc.sfx(f + 5, 'scrape', dur=.6, gain=.5)
            cam(f + 3, mid, 420, rnd.choice([-9, 9]))
            sc.camkey(f + 21, mid, .95 * big + .25, 500 / big ** .75, 0, 'io')
            xa -= .6; xb += .6
            self.k(a, f + 25, 'hop_back', xa, .9 * a.scale, face=R, ease='out')
            self.k(b, f + 25, 'hop_back', xb, .9 * b.scale, face=Lf, ease='out')
            self.k(a, f + 30, 'guard', xa, face=R, ease='in')
            self.k(b, f + 30, 'guard', xb, face=Lf, ease='in')
            sc.sfx(f + 22, 'whoosh', dur=.25, f0=300, f1=1200, gain=.5)
            f += 32
        elif mv == 'dodge':
            att, dfn = (b, a) if rnd.random() < .5 else (a, b)
            xt, xd = (xa, xb) if att is a else (xb, xa)
            fa = 1 if xt < xd else -1
            cam(f, mid)
            self.k(att, f + 2, 'windup_h', xt, face=fa, ease='snap')
            self.k(att, f + 6, 'slash_h', xt + fa * .25, face=fa, ease='snap')
            att.trails.append((f + 2, f + 6))
            self.swing(f + 2)
            self.k(dfn, f + 5, 'hop_back', xd + fa * .55, .95 * dfn.scale, face=-fa, ease='out')
            self.k(dfn, f + 9, 'low_stance', xd + fa * .6, face=-fa, ease='in')
            xd += fa * .6
            xt += fa * .25
            # counter dash
            self.k(dfn, f + 13, 'dash', xt + fa * .75, .55 * dfn.scale, -fa, 'lin')
            self.k(dfn, f + 16, 'slash_h', xt + fa * .7, face=-fa, ease='snap')
            dfn.trails.append((f + 13, f + 16))
            self.k(att, f + 15, 'parry_mid', xt, face=fa, ease='snap')
            self.swing(f + 13)
            self.clash(f + 16, dfn, att, big=True, freq=460)
            sc.slowmo(f + 17, f + 21, .35)
            cam(f + 13, (xt + xd) / 2, 360)
            xd = xt + fa * .7 + fa * .1
            self.k(dfn, f + 22, 'guard', xd + fa * .2, face=-fa, ease='out')
            self.k(att, f + 22, 'guard', xt - fa * .1, face=fa, ease='out')
            xd += fa * .2; xt -= fa * .1
            if att is a:
                xa, xb = xt, xd
            else:
                xa, xb = xd, xt
            f += 26
        elif mv == 'jump':
            att, dfn = (a, b) if (rnd.random() < .65 or b.scale > 1.6) else (b, a)
            xt, xd = (xa, xb) if att is a else (xb, xa)
            fa = 1 if xt < xd else -1
            top = 2.0 + .9 * (dfn.scale - 1) + .3
            self.k(att, f + 2, 'crouch', xt, face=fa, ease='snap')
            self.k(att, f + 6, 'leap', lerp(xt, xd, .45), top, face=fa, ease='out')
            self.k(att, f + 10, 'overhead_top', lerp(xt, xd, .6), top + .2, face=fa, ease='lin')
            self.k(att, f + 13, 'overhead_down', xd - fa * .75 * dfn.scale ** .6, top - .6, face=fa, ease='snap')
            self.k(dfn, f + 11, 'parry_high', xd, face=-fa, ease='snap')
            att.trails.append((f + 10, f + 13))
            sc.sfx(f + 5, 'whoosh', dur=.4, f0=300, f1=1400, gain=.6)
            self.clash(f + 13, att, dfn, big=True, freq=400)
            sc.add_fx(Ring(f + 13, (xd, 0.05), dur=10, r1=1.4, flat=.15))
            sc.slowmo(f + 14, f + 18, .3)
            xt = xd - fa * .95 * dfn.scale ** .6
            self.k(att, f + 18, 'land', xt, face=fa, ease='in')
            self.k(att, f + 24, 'guard', xt, face=fa, ease='io')
            self.k(dfn, f + 20, 'guard', xd + fa * .15, face=-fa, ease='out')
            xd += fa * .15
            cam(f, lerp(xt, xd, .5), 230)
            cam(f + 11, xd - fa * .3, 330)
            if att is a:
                xa, xb = xt, xd
            else:
                xa, xb = xd, xt
            f += 28
        elif mv == 'kick':
            fa = 1 if xa < xb else -1
            cam(f, mid, 300)
            self.k(a, f + 2, 'chamber', xa, face=fa, ease='snap')
            self.k(a, f + 5, 'kick', xa + fa * .1, face=fa, ease='snap')
            p = (xb - fa * .3 * b.scale, .95 * b.scale)
            if not armor(f + 5, p):
                self.hurt(f + 5, p, dirx=fa, hero=False)
            self.k(b, f + 7, 'stagger', xb + fa * .45, face=-fa, ease='snap')
            self.k(b, f + 16, 'guard', xb + fa * .55, face=-fa, ease='io')
            self.k(a, f + 12, 'guard', xa + fa * .2, face=fa, ease='io')
            xb += fa * .55; xa += fa * .2
            # follow-up slash that draws blood (or sparks off armour)
            self.k(a, f + 14, 'windup_h', xa, face=fa, ease='snap')
            self.k(a, f + 18, 'slash_h', xa + fa * .3, face=fa, ease='snap')
            a.trails.append((f + 14, f + 18))
            self.swing(f + 14)
            q = (xb - fa * .35 * b.scale, 1.0 * b.scale)
            if not armor(f + 18, q):
                self.hurt(f + 18, q, cut=True, dirx=fa, hero=False)
            self.k(b, f + 20, 'stagger', xb + fa * .2, face=-fa, ease='snap')
            self.k(b, f + 28, 'guard', xb + fa * .25, face=-fa, ease='io')
            xb += fa * .25; xa += fa * .3
            self.k(a, f + 26, 'guard', xa, face=fa, ease='io')
            cam(f + 14, (xa + xb) / 2, 380)
            f += 30
        elif mv == 'hurt':
            st['hurt'] += 1
            fa = 1 if xb < xa else -1
            cam(f, mid, 320)
            self.k(b, f + 2, 'windup_h', xb, face=fa, ease='snap')
            self.k(a, f + 3, 'parry_high', xa, face=-fa, ease='snap')
            self.k(b, f + 5, 'rise_slash_w', xb + fa * .05, face=fa, ease='snap')
            self.k(b, f + 8, 'rise_slash', xb + fa * .15, face=fa, ease='snap')
            b.trails.append((f + 5, f + 8))
            self.swing(f + 5)
            self.hurt(f + 8, (xa, 1.0), cut=True, dirx=fa, big=st['hurt'] > 1)
            self.k(a, f + 10, 'stagger', xa + fa * .35, face=-fa, ease='snap')
            self.k(a, f + 22, 'guard', xa + fa * .45, face=-fa, ease='io')
            a.tremble.append((f + 10, f + 20, .015))
            self.k(b, f + 18, 'guard', xb + fa * .15, face=fa, ease='io')
            sc.slowmo(f + 9, f + 13, .3)
            cam(f + 9, xa, 420, rnd.choice([-8, 8]))
            xa += fa * .45; xb += fa * .15
            f += 26
        elif mv == 'spin':
            fa = 1 if xa < xb else -1
            cam(f, mid, 260)
            for j, pz in enumerate(['spin0', 'spin1', 'spin2', 'spin3', 'spin4']):
                self.k(a, f + 2 + j * 2, pz, xa + fa * .08 * j, face=fa, ease='lin')
            a.trails.append((f + 2, f + 11))
            self.k(b, f + 6, 'parry_mid', xb, face=-fa, ease='snap')
            self.k(b, f + 10, 'parry_low', xb + fa * .1, face=-fa, ease='snap')
            sc.sfx(f + 2, 'whoosh', dur=.3, f0=300, f1=2000, gain=.8)
            self.clash(f + 7, a, b, freq=560)
            self.clash(f + 11, a, b, big=True, freq=470)
            xa += fa * .32
            self.k(a, f + 18, 'guard', xa, face=fa, ease='io')
            self.k(b, f + 18, 'guard', xb + fa * .2, face=-fa, ease='io')
            xb += fa * .2
            f += 22
        # keep the pair at the right spacing so the next move reads
        d = abs(xb - xa)
        if d < gap * .8 or d > gap * 1.5:
            c = (xa + xb) / 2
            sgn = 1 if xb > xa else -1
            xa, xb = c - sgn * gap / 2, c + sgn * gap / 2
            self.k(a, f, 'guard', xa, face=sgn, ease='io')
            self.k(b, f, 'guard', xb, face=-sgn, ease='io')
            f += 4
        st.update(f=f, xa=xa, xb=xb)
    s1 = st['f'] + 4
    self.inserts.append((at, s0, s1, mood))
    return s0, s1


Ep.fight_round = _round
