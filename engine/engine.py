"""TilliMaan stick-fight engine: 2D vector renderer (skia) for 9:16 reels.

World units: metres-ish, y up, ground at y=0. A character is ~1.75 tall.
Characters are posed with IK targets (hands relative to neck, feet relative
to hip) and keyed on a timeline. Poses are sampled "on twos" for a hand-drawn
feel, with a small per-drawing line boil.
"""
import math
import random
import subprocess

import numpy as np
import skia

W, H, FPS = 1080, 1920, 30

# --------------------------------------------------------------------------- utils

def lerp(a, b, u):
    return a + (b - a) * u


def lerp2(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


EASE = {
    'lin': lambda u: u,
    'in': lambda u: u * u * u,
    'out': lambda u: 1 - (1 - u) ** 3,
    'io': lambda u: 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2,
    'snap': lambda u: 1 - (1 - u) ** 5,
    'step': lambda u: 0.0 if u < 1 else 1.0,
}


def col(hexstr, a=255):
    h = hexstr.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a))


def stroke_paint(color, width, alpha=None):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=width,
                   StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    p.setColor(color)
    if alpha is not None:
        p.setAlphaf(alpha)
    return p


def fill_paint(color, alpha=None):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kFill_Style)
    p.setColor(color)
    if alpha is not None:
        p.setAlphaf(alpha)
    return p


# --------------------------------------------------------------------------- rig

LEN = dict(thigh=.46, shin=.46, torso=.55, neck=.17, uarm=.31, farm=.31,
           head=.13, blade=1.0, hilt=.16, width=.082)


def ik(base, target, a, b, hint):
    bx, by = base
    dx, dy = target[0] - bx, target[1] - by
    d = math.hypot(dx, dy)
    if d < 1e-6:
        dx, dy, d = 0.0, -1e-3, 1e-3
    ang = math.atan2(dy, dx)
    if d >= a + b - 1e-4:
        j = (bx + a * math.cos(ang), by + a * math.sin(ang))
        e = (bx + (a + b) * math.cos(ang), by + (a + b) * math.sin(ang))
        return j, e
    d = max(d, abs(a - b) + 1e-3)
    ca = (a * a + d * d - b * b) / (2 * a * d)
    al = math.acos(max(-1, min(1, ca)))
    j1 = (bx + a * math.cos(ang + al), by + a * math.sin(ang + al))
    j2 = (bx + a * math.cos(ang - al), by + a * math.sin(ang - al))
    if hint == 'fwd':
        j = j1 if j1[0] > j2[0] else j2
    elif hint == 'back':
        j = j1 if j1[0] < j2[0] else j2
    elif hint == 'up':
        j = j1 if j1[1] > j2[1] else j2
    else:  # down
        j = j1 if j1[1] < j2[1] else j2
    return j, (bx + d * math.cos(ang), by + d * math.sin(ang))


NUM_FIELDS = ('tor', 'head', 'sw', 'rot')
VEC_FIELDS = ('R', 'L', 'F', 'B')
DEFAULT_POSE = dict(tor=5, head=0, sw=-70, R=(.12, -.55), L=(-.05, -.57),
                    F=(.15, 0, 'g'), B=(-.15, 0, 'g'),
                    eR='down', eL='down', kF='fwd', kB='fwd', sword=True, rot=0)


class Character:
    def __init__(self, name, color, poses, sword=True, scale=1.0, eyes=None, mask=False, weapon='katana'):
        self.name = name
        self.color = color
        self.scale = scale
        self.eyes = eyes          # skia color of glowing eye slits, or None
        self.mask = mask          # white mask head
        self.weapon = weapon      # 'katana' | 'cleaver'
        self.poses = poses
        self.keys = []          # resolved keys sorted by frame
        self.trails = []        # (f0, f1)
        self.ghosts = []        # (f0, f1)
        self.split = None       # dict, see Scene.slice_char
        self.has_sword = sword
        self.visible = (-10 ** 9, 10 ** 9)
        self.tremble = []       # (f0, f1, amp)
        self.lost = {}          # limb -> frame it was cut off ('R','L','F','B','head')
        self.seed = hash(name) & 0xffff

    # key(frame, pose, x, y, face, ease, **overrides)
    def key(self, f, pose, x, y, face=1, ease='io', **over):
        p = dict(DEFAULT_POSE)
        if isinstance(pose, str):
            p.update(self.poses[pose])
        else:
            p.update(pose)
        gy = over.pop('gy', 0.0)
        p.update(over)
        # resolve feet: 'g' = absolute y (ground = 0), 'r' = relative to hip
        for k in ('F', 'B'):
            v = p[k]
            if len(v) == 3 and v[2] == 'g':
                p[k] = (v[0], (v[1] + gy - y) / self.scale)
            else:
                p[k] = (v[0], v[1])
        k = dict(f=f, x=x, y=y, face=face, ease=ease, p=p)
        self.keys.append(k)
        self.keys.sort(key=lambda k: k['f'])
        return self

    def hold(self, f, ease='lin'):
        """Repeat the last key at frame f (hold pose)."""
        last = [k for k in self.keys if k['f'] <= f][-1]
        k = dict(last)
        k['f'] = f
        k['ease'] = ease
        self.keys.append(k)
        self.keys.sort(key=lambda k: k['f'])
        return self

    def state(self, t):
        ks = self.keys
        if t <= ks[0]['f']:
            k = ks[0]
            return k['x'], k['y'], k['face'], k['p']
        if t >= ks[-1]['f']:
            k = ks[-1]
            return k['x'], k['y'], k['face'], k['p']
        for i in range(len(ks) - 1):
            k0, k1 = ks[i], ks[i + 1]
            if k0['f'] <= t < k1['f']:
                break
        span = max(1e-6, k1['f'] - k0['f'])
        u = EASE[k1['ease']]((t - k0['f']) / span)
        p0, p1 = k0['p'], k1['p']
        p = {}
        for n in NUM_FIELDS:
            p[n] = lerp(p0[n], p1[n], u)
        for n in VEC_FIELDS:
            p[n] = lerp2(p0[n], p1[n], u)
        for n in ('eR', 'eL', 'kF', 'kB', 'sword'):
            p[n] = p1[n] if u > .5 else p0[n]
        face = k0['face'] if u < 1 else k1['face']
        return lerp(k0['x'], k1['x'], u), lerp(k0['y'], k1['y'], u), face, p

    def joints(self, t, boil_seed=None, tremble=0.0):
        x, y, face, p = self.state(t)
        rnd = random.Random(boil_seed) if boil_seed is not None else None

        def jit(pt, amt=.008):
            if rnd is None:
                return pt
            a = amt + tremble
            return (pt[0] + rnd.uniform(-a, a), pt[1] + rnd.uniform(-a, a))

        tr = math.radians(p['tor'])
        neck = (LEN['torso'] * math.sin(tr), LEN['torso'] * math.cos(tr))
        hr = math.radians(p['tor'] + p['head'])
        head = (neck[0] + LEN['neck'] * math.sin(hr), neck[1] + LEN['neck'] * math.cos(hr))
        sh = (neck[0] - .03 * math.sin(tr), neck[1] - .03 * math.cos(tr))
        hip = (0.0, 0.0)
        R = (sh[0] + p['R'][0], sh[1] + p['R'][1])
        L = (sh[0] + p['L'][0], sh[1] + p['L'][1])
        eR, R = ik(sh, R, LEN['uarm'], LEN['farm'], p['eR'])
        eL, L = ik(sh, L, LEN['uarm'], LEN['farm'], p['eL'])
        kF, F = ik(hip, p['F'], LEN['thigh'], LEN['shin'], p['kF'])
        kB, B = ik(hip, p['B'], LEN['thigh'], LEN['shin'], p['kB'])
        loc = dict(hip=hip, neck=jit(neck, .004), head=jit(head, .006), sh=sh,
                   eR=jit(eR), R=jit(R), eL=jit(eL), L=jit(L),
                   kF=jit(kF), F=jit(F, .004), kB=jit(kB), B=jit(B, .004))
        if p['rot']:
            # whole-body rotation about the hip (flips, spins); + = backward lean
            ra = math.radians(p['rot'])
            cr, sr = math.cos(ra), math.sin(ra)
            ctr = (0.0, p.get('pivy', 0.0))
            loc = {n: (ctr[0] + (v[0] - ctr[0]) * cr - (v[1] - ctr[1]) * sr,
                       ctr[1] + (v[0] - ctr[0]) * sr + (v[1] - ctr[1]) * cr) for n, v in loc.items()}
        s = self.scale
        wj = {n: (x + face * v[0] * s, y + v[1] * s) for n, v in loc.items()}
        wj['s'] = s
        wj['eyes'] = self.eyes
        mk = self.mask
        wj['mask'] = mk(t) if callable(mk) else ((t < mk[1]) if isinstance(mk, tuple) else mk)
        wj['weapon'] = self.weapon
        wj['horns'] = getattr(self, 'horns', False)
        swa = (p['sw'] + p['rot']) if face > 0 else 180 - (p['sw'] + p['rot'])
        if rnd is not None:
            swa += rnd.uniform(-1.2, 1.2) + tremble * 60 * rnd.uniform(-1, 1)
        wj['swa'] = swa
        wj['face'] = face
        rb = getattr(self, 'ribbon', None)
        if callable(rb):
            rb = rb(t)
        elif isinstance(rb, tuple):
            rb = rb[0] if t >= rb[1] else None
        wj['ribbon'] = rb
        du = getattr(self, 'dual', False)
        wj['dual'] = du(t) if callable(du) else ((t >= du[1]) if isinstance(du, tuple) else du)
        wj['sword'] = p['sword'] and self.has_sword
        return wj

    def blade(self, j):
        a = math.radians(j['swa'])
        d = (math.cos(a), math.sin(a))
        h = j['R']
        s = j.get('s', 1.0)
        hilt0 = (h[0] - .07 * s * d[0], h[1] - .07 * s * d[1])
        hilt1 = (h[0] + .10 * s * d[0], h[1] + .10 * s * d[1])
        bl = {'dagger': .42, 'cleaver': .95, 'spear': 1.5, 'sickle': .4, 'axe': 1.1}.get(self.weapon, LEN['blade'])
        tip = (h[0] + (.10 + bl) * s * d[0], h[1] + (.10 + bl) * s * d[1])
        return hilt0, hilt1, tip


LIGHT = (-.55, .835)   # direction toward the key light (up-left), world space
STYLE = {'figure': 'shiny'}


def shade(color, k):
    """k > 0 mixes toward white, k < 0 toward black."""
    r, g, b = skia.ColorGetR(color), skia.ColorGetG(color), skia.ColorGetB(color)
    if k >= 0:
        r, g, b = r + (255 - r) * k, g + (255 - g) * k, b + (255 - b) * k
    else:
        r, g, b = r * (1 + k), g * (1 + k), b * (1 + k)
    return skia.Color(int(r), int(g), int(b))


def _glossy_stroke(canvas, path, color, w, alpha):
    """Tube-like glossy limb: base, inner shadow, highlight band, specular line."""
    lp = skia.Paint(); lp.setAlphaf(alpha)
    canvas.saveLayer(None, lp)
    canvas.drawPath(path, stroke_paint(color, w))
    for off, width, c2, a in ((-.30, .60, shade(color, -.55), .55),
                              (.26, .34, shade(color, .38), .75),
                              (.30, .10, skia.ColorWHITE, .5)):
        p = stroke_paint(c2, w * width, a)
        p.setBlendMode(skia.BlendMode.kSrcATop)
        canvas.save(); canvas.translate(LIGHT[0] * w * off, LIGHT[1] * w * off)
        canvas.drawPath(path, p)
        canvas.restore()
    canvas.restore()


def _glossy_head(canvas, c, r, color, alpha):
    ctr = skia.Point(c[0] + LIGHT[0] * r * .35, c[1] + LIGHT[1] * r * .35)
    sh = skia.GradientShader.MakeRadial(ctr, r * 1.35, [shade(color, .55), color, shade(color, -.5)], [0, .45, 1])
    p = skia.Paint(AntiAlias=True); p.setShader(sh); p.setAlphaf(alpha)
    canvas.drawCircle(c[0], c[1], r, p)
    sx, sy = c[0] + LIGHT[0] * r * .45, c[1] + LIGHT[1] * r * .45
    canvas.drawOval(skia.Rect(sx - r * .24, sy - r * .15, sx + r * .24, sy + r * .15), fill_paint(skia.ColorWHITE, .8 * alpha))


def _matte_stroke(canvas, path, color, w, alpha):
    """Matte limb: flat base with a soft shadow side and a faint lit side, no specular."""
    lp = skia.Paint(); lp.setAlphaf(alpha)
    canvas.saveLayer(None, lp)
    canvas.drawPath(path, stroke_paint(color, w))
    for off, width, c2, a in ((-.32, .55, shade(color, -.35), .5),
                              (.28, .30, shade(color, .14), .45)):
        p = stroke_paint(c2, w * width, a)
        p.setBlendMode(skia.BlendMode.kSrcATop)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.BlurStyle.kNormal_BlurStyle, w * .12))
        canvas.save(); canvas.translate(LIGHT[0] * w * off, LIGHT[1] * w * off)
        canvas.drawPath(path, p)
        canvas.restore()
    canvas.restore()


def _matte_head(canvas, c, r, color, alpha):
    ctr = skia.Point(c[0] + LIGHT[0] * r * .3, c[1] + LIGHT[1] * r * .3)
    sh = skia.GradientShader.MakeRadial(ctr, r * 1.4, [shade(color, .12), color, shade(color, -.32)], [0, .55, 1])
    p = skia.Paint(AntiAlias=True); p.setShader(sh); p.setAlphaf(alpha)
    canvas.drawCircle(c[0], c[1], r, p)


def draw_figure(canvas, j, color, alpha=1.0, sword=True, width_mul=1.0, rough=None):
    width_mul = width_mul * j.get('s', 1.0)
    w = LEN['width'] * width_mul
    style = STYLE['figure'] if rough is None else ('rough' if rough else 'flat')
    lost = j.get('lost') or ()
    back = skia.Path()
    front = skia.Path()
    stumps = []

    def limb(path, a, m, e, name):
        if name in lost:
            cut = lerp2(j[a], j[m], .45)
            path.moveTo(*j[a]); path.lineTo(*cut)
            stumps.append(cut)
        else:
            path.moveTo(*j[a]); path.lineTo(*j[m]); path.lineTo(*j[e])
    limb(back, 'sh', 'eL', 'L', 'L')
    limb(back, 'hip', 'kB', 'B', 'B')
    front.moveTo(*j['hip']); front.lineTo(*j['neck'])
    if 'head' in lost:
        stumps.append(j['neck'])
    else:
        front.lineTo(*lerp2(j['neck'], j['head'], .6))
    limb(front, 'hip', 'kF', 'F', 'F')
    limb(front, 'sh', 'eR', 'R', 'R')
    if 'R' in lost:
        sword = False
    hr = LEN['head'] * width_mul ** .3 * (j.get('s', 1.0) ** .7)
    head_col = col('#e9e5dc') if j.get('mask') else color
    if style == 'shiny':
        _glossy_stroke(canvas, back, shade(color, -.25), w, alpha)
        _glossy_stroke(canvas, front, color, w, alpha)
        _glossy_head(canvas, j['head'], hr, color, alpha)
    elif style == 'matte':
        _matte_stroke(canvas, back, shade(color, -.22), w, alpha)
        _matte_stroke(canvas, front, color, w, alpha)
        if 'head' not in lost:
            _matte_head(canvas, j['head'], hr, head_col, alpha)
    else:
        pt = stroke_paint(color, w, alpha)
        if style == 'rough':
            seed = int(abs(j['head'][0] * 7919 + j['head'][1] * 104729)) % 100000
            pt.setPathEffect(skia.DiscretePathEffect.Make(.045, .006, seed))
        back.addPath(front)
        canvas.drawPath(back, pt)
        canvas.drawCircle(j['head'][0], j['head'][1], hr, fill_paint(head_col, alpha))
    for p in stumps:
        canvas.drawCircle(p[0], p[1], w * .42, fill_paint(col(BLOOD), alpha))
    if j.get('horns') and 'head' not in lost:
        _draw_horns(canvas, j, hr, alpha)
        for sp in (j['sh'],):
            f = j.get('face', 1)
            for dx in (-.10, .06):
                spk = skia.Path()
                b = (sp[0] + dx * f * j['s'], sp[1])
                spk.moveTo(b[0] - .05 * j['s'], b[1]); spk.lineTo(b[0] + .05 * j['s'], b[1])
                spk.lineTo(b[0] + dx * .6 * f * j['s'], b[1] + .2 * j['s']); spk.close()
                canvas.drawPath(spk, fill_paint(col('#5a5a5a'), alpha))
    if 'head' not in lost:
        _draw_face(canvas, j, hr, alpha)
    if sword and j['sword']:
        draw_weapon(canvas, j, alpha)
        if j.get('dual') and 'L' not in lost:
            wj = dict(j); wj['R'] = j['L']; wj['swa'] = j['swa'] + 28; wj['ribbon'] = None
            draw_weapon(canvas, wj, alpha)


BLOOD = '#b3101b'


def _draw_horns(canvas, j, hr, alpha):
    h = j['head']
    f = j.get('face', 1)
    for side in (-1, 1):
        base = (h[0] + side * hr * .55, h[1] + hr * .6)
        p = skia.Path()
        p.moveTo(base[0] - side * hr * .35, base[1] - hr * .15)
        p.quadTo(base[0] + side * hr * 1.6, base[1] + hr * .4, base[0] + side * hr * 1.2 + f * hr * .3, base[1] + hr * 2.0)
        p.quadTo(base[0] + side * hr * .5, base[1] + hr * .5, base[0] + side * hr * .05, base[1] - hr * .05)
        p.close()
        canvas.drawPath(p, fill_paint(col('#e6dccb'), alpha))
        canvas.drawPath(p, stroke_paint(col('#3a2a1a'), hr * .06, alpha))


def _draw_axe(canvas, j, alpha):
    a = math.radians(j['swa'])
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])
    h = j['R']
    s = j.get('s', 1.0)
    b0 = (h[0] - .15 * s * d[0], h[1] - .15 * s * d[1])
    top = (h[0] + 1.05 * s * d[0], h[1] + 1.05 * s * d[1])
    canvas.drawLine(*b0, *top, stroke_paint(col('#3a2a1a'), .05 * s, alpha))
    c = (h[0] + .85 * s * d[0], h[1] + .85 * s * d[1])
    for side in (-1, 1):
        p = skia.Path()
        p.moveTo(c[0] + d[0] * .16 * .7 * s, c[1] + d[1] * .16 * .7 * s)
        p.quadTo(c[0] + side * n[0] * .55 * .6 * s + d[0] * .32 * .7 * s, c[1] + side * n[1] * .55 * .6 * s + d[1] * .32 * .7 * s,
                 c[0] + side * n[0] * .46 * .6 * s + d[0] * .30 * .7 * s, c[1] + side * n[1] * .46 * .6 * s + d[1] * .30 * .7 * s)
        p.quadTo(c[0] + side * n[0] * .62 * .6 * s, c[1] + side * n[1] * .62 * .6 * s,
                 c[0] + side * n[0] * .46 * .6 * s - d[0] * .30 * .7 * s, c[1] + side * n[1] * .46 * .6 * s - d[1] * .30 * .7 * s)
        p.quadTo(c[0] + side * n[0] * .55 * .6 * s - d[0] * .32 * .7 * s, c[1] + side * n[1] * .55 * .6 * s - d[1] * .32 * .7 * s,
                 c[0] - d[0] * .16 * .7 * s, c[1] - d[1] * .16 * .7 * s)
        p.close()
        canvas.drawPath(p, fill_paint(col('#6a6a6a'), alpha))
        canvas.drawPath(p, stroke_paint(col('#c9c9c9'), .015 * s, alpha))
    canvas.drawCircle(top[0], top[1], .05 * s, fill_paint(col('#8a1c1c'), alpha))


def draw_weapon(canvas, j, alpha=1.0):
    if j.get('weapon') == 'cleaver':
        _draw_cleaver(canvas, j, alpha)
    elif j.get('weapon') == 'dagger':
        _draw_blade(canvas, j, alpha, length=.42, width=.022)
    elif j.get('weapon') == 'axe':
        _draw_axe(canvas, j, alpha)
    elif j.get('weapon') == 'spear':
        _draw_spear(canvas, j, alpha)
    elif j.get('weapon') == 'sickle':
        _draw_sickle(canvas, j, alpha)
    else:
        _draw_blade(canvas, j, alpha)


def _draw_spear(canvas, j, alpha):
    a = math.radians(j['swa'])
    d = (math.cos(a), math.sin(a))
    h = j['R']
    s = j.get('s', 1.0)
    b0 = (h[0] - .9 * s * d[0], h[1] - .9 * s * d[1])
    b1 = (h[0] + 1.25 * s * d[0], h[1] + 1.25 * s * d[1])
    canvas.drawLine(*b0, *b1, stroke_paint(col('#4a3424'), .03 * s, alpha))
    n = (-d[1], d[0])
    p = skia.Path()
    p.moveTo(b1[0] + n[0] * .05 * s, b1[1] + n[1] * .05 * s)
    p.lineTo(b1[0] + d[0] * .32 * s, b1[1] + d[1] * .32 * s)
    p.lineTo(b1[0] - n[0] * .05 * s, b1[1] - n[1] * .05 * s)
    p.close()
    canvas.drawPath(p, fill_paint(col('#a0a0a0'), alpha))
    canvas.drawLine(b1[0], b1[1], b1[0] - d[0] * .08 * s + n[0] * .06, b1[1] - d[1] * .08 * s + n[1] * .06,
                    stroke_paint(col('#8a1c1c'), .02 * s, alpha))


def _draw_sickle(canvas, j, alpha):
    a = math.radians(j['swa'])
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])
    h = j['R']
    s = j.get('s', 1.0)
    e = (h[0] + .22 * s * d[0], h[1] + .22 * s * d[1])
    canvas.drawLine(h[0] - .06 * d[0], h[1] - .06 * d[1], *e, stroke_paint(col('#4a3424'), .035 * s, alpha))
    p = skia.Path()
    p.moveTo(*e)
    p.quadTo(e[0] + d[0] * .18 * s + n[0] * .25 * s, e[1] + d[1] * .18 * s + n[1] * .25 * s,
             e[0] - d[0] * .05 * s + n[0] * .34 * s, e[1] - d[1] * .05 * s + n[1] * .34 * s)
    canvas.drawPath(p, stroke_paint(col('#a8a8a8'), .03 * s, alpha))


def _draw_blade(canvas, j, alpha, length=None, width=.018):
    if True:
        a = math.radians(j['swa'])
        d = (math.cos(a), math.sin(a))
        n = (-d[1], d[0])
        h = j['R']
        s = j.get('s', 1.0)
        b0 = (h[0] + .10 * s * d[0], h[1] + .10 * s * d[1])
        L = (length or LEN['blade']) * s
        tip = (b0[0] + L * d[0], b0[1] + L * d[1])
        bw = width * s
        blade = skia.Path()
        blade.moveTo(b0[0] + n[0] * bw, b0[1] + n[1] * bw)
        blade.lineTo(b0[0] + d[0] * L * .85 + n[0] * bw, b0[1] + d[1] * L * .85 + n[1] * bw)
        blade.lineTo(*tip)
        blade.lineTo(b0[0] - n[0] * bw * .4, b0[1] - n[1] * bw * .4)
        blade.close()
        canvas.drawPath(blade, fill_paint(col('#9a9a9a'), alpha))
        edge = stroke_paint(col('#d8d8d8'), .008, alpha)
        canvas.drawLine(b0[0] + n[0] * bw * .6, b0[1] + n[1] * bw * .6,
                        b0[0] + d[0] * L * .85 + n[0] * bw * .6, b0[1] + d[1] * L * .85 + n[1] * bw * .6, edge)
        hilt = stroke_paint(col('#d9a521'), .045 * s, alpha)
        hilt.setStrokeCap(skia.Paint.kButt_Cap)
        canvas.drawLine(h[0] - .08 * s * d[0], h[1] - .08 * s * d[1], b0[0], b0[1], hilt)
        guard = stroke_paint(col('#2a2a2a'), .02 * s, alpha)
        canvas.drawLine(b0[0] + n[0] * .045 * s, b0[1] + n[1] * .045 * s, b0[0] - n[0] * .045 * s, b0[1] - n[1] * .045 * s, guard)
        if j.get('ribbon'):
            rp = stroke_paint(j['ribbon'], .022 * s, alpha)
            hb = (h[0] - .08 * s * d[0], h[1] - .08 * s * d[1])
            path = skia.Path(); path.moveTo(*hb)
            path.quadTo(hb[0] - .10 * d[0] + .05, hb[1] - .12, hb[0] - .22 * d[0], hb[1] - .20)
            canvas.drawPath(path, rp)


def _draw_face(canvas, j, hr, alpha):
    h = j['head']
    f = j.get('face', 1)
    if j.get('mask'):
        for dx in (-.28, .28):
            cx = h[0] + f * hr * .18 + dx * hr
            canvas.drawLine(cx - hr * .14, h[1] + hr * .12, cx + hr * .14, h[1] + hr * .02,
                            stroke_paint(col('#111111'), hr * .14, alpha))
        canvas.drawLine(h[0] + f * hr * .05, h[1] - hr * .35, h[0] + f * hr * .05, h[1] - hr * .7,
                        stroke_paint(col('#8a1c1c'), hr * .06, alpha * .8))
    elif j.get('eyes') is not None:
        ex = h[0] + f * hr * .45
        gp = stroke_paint(j['eyes'], hr * .16, alpha)
        gp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.BlurStyle.kSolid_BlurStyle, hr * .12))
        canvas.drawLine(ex - f * hr * .22, h[1] + hr * .12, ex + f * hr * .12, h[1] + hr * .04, gp)


def _draw_cleaver(canvas, j, alpha):
    a = math.radians(j['swa'])
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])
    h = j['R']
    s = j.get('s', 1.0)
    b0 = (h[0] + .12 * s * d[0], h[1] + .12 * s * d[1])
    L = .95 * s
    bw = .14 * s
    p = skia.Path()
    p.moveTo(b0[0] - n[0] * bw * .25, b0[1] - n[1] * bw * .25)
    p.lineTo(b0[0] + n[0] * bw * .9, b0[1] + n[1] * bw * .9)
    p.lineTo(b0[0] + d[0] * L + n[0] * bw, b0[1] + d[1] * L + n[1] * bw)
    p.lineTo(b0[0] + d[0] * L * 1.05 - n[0] * bw * .25, b0[1] + d[1] * L * 1.05 - n[1] * bw * .25)
    p.close()
    canvas.drawPath(p, fill_paint(col('#5c5c5c'), alpha))
    canvas.drawLine(b0[0] - n[0] * bw * .2, b0[1] - n[1] * bw * .2,
                    b0[0] + d[0] * L * 1.04 - n[0] * bw * .2, b0[1] + d[1] * L * 1.04 - n[1] * bw * .2,
                    stroke_paint(col('#b9b9b9'), .02 * s, alpha))
    hp = stroke_paint(col('#3a2a1a'), .05 * s, alpha)
    canvas.drawLine(h[0] - .1 * s * d[0], h[1] - .1 * s * d[1], b0[0], b0[1], hp)


# --------------------------------------------------------------------------- fx

class FX:
    space = 'world'   # 'world' or 'screen' or 'post'
    layer = 1         # 0 = behind characters, 1 = in front

    def __init__(self, f0, dur):
        self.f0, self.dur = f0, dur

    def active(self, f):
        return self.f0 <= f < self.f0 + self.dur


class Sparks(FX):
    def __init__(self, f0, pos, n=16, dur=9, seed=1, scale=1.0):
        super().__init__(f0, dur)
        r = random.Random(seed)
        self.pos = pos
        self.p = [(r.uniform(0, 2 * math.pi), r.uniform(.6, 2.4) * scale, r.uniform(.05, .18) * scale) for _ in range(n)]

    def draw(self, c, f, sc):
        a = (f - self.f0)
        u = a / self.dur
        for ang, sp, ln in self.p:
            d = (math.cos(ang), math.sin(ang))
            r0 = sp * .06 * a
            r1 = r0 + ln * (1 - u)
            cc = col('#ffd75a') if sp > 1.4 else col('#ffffff')
            c.drawLine(self.pos[0] + d[0] * r0, self.pos[1] + d[1] * r0,
                       self.pos[0] + d[0] * r1, self.pos[1] + d[1] * r1,
                       stroke_paint(cc, .022 * (1 - u) + .006, 1 - u * .7))
        if a < 2:
            c.drawCircle(self.pos[0], self.pos[1], .10 - a * .04, fill_paint(col('#ffffff'), .95))


class Dust(FX):
    layer = 1

    def __init__(self, f0, pos, vx=0.0, n=8, dur=22, seed=2, size=1.0, color='#8c8c8c'):
        super().__init__(f0, dur)
        r = random.Random(seed)
        self.pos, self.color = pos, color
        self.p = [(r.uniform(-.25, .25) * size, r.uniform(0, .1) * size, vx * r.uniform(.4, 1.2) + r.uniform(-.4, .4) * size,
                   r.uniform(.1, .6) * size, r.uniform(.06, .16) * size) for _ in range(n)]

    def draw(self, c, f, sc):
        a = f - self.f0
        u = a / self.dur
        for ox, oy, vx, vy, rad in self.p:
            t = a / FPS
            x = self.pos[0] + ox + vx * t * (1 - u * .5)
            y = self.pos[1] + oy + vy * t * (1 - u * .5) + rad
            c.drawCircle(x, y, rad * (1 + 2.2 * u), fill_paint(col(self.color), .55 * (1 - u) ** 1.5))


class Smoke(FX):
    layer = 0

    def __init__(self, f0, pos, size=1.0, dur=40, seed=3, n=14):
        super().__init__(f0, dur)
        r = random.Random(seed)
        self.pos, self.size = pos, size
        self.p = [(r.uniform(-1, 1) * .7, r.uniform(0, 1.4), r.uniform(.25, .5)) for _ in range(n)]

    def draw(self, c, f, sc):
        a = f - self.f0
        u = a / self.dur
        grow = min(1, a / 5) * (1 + .25 * u)
        alpha = 1 if u < .6 else max(0, 1 - (u - .6) / .4)
        for ox, oy, r in self.p:
            x = self.pos[0] + ox * self.size * grow * (1 - oy * .25)
            y = self.pos[1] + oy * self.size * grow * .8
            rr = r * self.size * grow
            c.drawCircle(x, y, rr, fill_paint(col('#7d7d7d'), alpha * .97))
            c.drawCircle(x, y, rr, stroke_paint(col('#a3a3a3'), .03, alpha))


class Debris(FX):
    def __init__(self, f0, pos, n=12, dur=30, seed=4, spread=1.0, color='#1a1a1a'):
        super().__init__(f0, dur)
        r = random.Random(seed)
        self.pos, self.color = pos, color
        self.p = [(r.uniform(-2.2, 2.2) * spread, r.uniform(2.5, 5.5), r.uniform(.02, .06), r.uniform(0, 6)) for _ in range(n)]

    def draw(self, c, f, sc):
        t = (f - self.f0) / FPS
        for vx, vy, s, rot in self.p:
            x = self.pos[0] + vx * t
            y = max(s * .5, self.pos[1] + vy * t - 9.8 * t * t)
            c.save(); c.translate(x, y); c.rotate(math.degrees(rot + t * 12))
            c.drawRect(skia.Rect(-s, -s * .6, s, s * .6), fill_paint(col(self.color)))
            c.restore()


class Ink(FX):
    """Black ink droplets with gravity; leave splats on the ground."""

    def __init__(self, f0, pos_fn, dur=60, seed=5, n=26, vel=(0, 3), spread=2.0, emit=6, color=None):
        super().__init__(f0, dur)
        r = random.Random(seed)
        self.pos_fn = pos_fn if callable(pos_fn) else (lambda f, p=pos_fn: p)
        self.color = color or BLOOD
        self.p = []
        for i in range(n):
            fe = f0 + int(i * emit / n)
            self.p.append((fe, vel[0] + r.uniform(-spread, spread), vel[1] + r.uniform(-.6, 1.6) * spread * .6,
                           r.uniform(.012, .03)))

    def draw(self, c, f, sc):
        for fe, vx, vy, s in self.p:
            if f < fe:
                continue
            x0, y0 = self.pos_fn(fe)
            t = (f - fe) / FPS
            tl = None
            disc = vy * vy + 2 * 9.8 * y0
            if disc >= 0:
                tl = (vy + math.sqrt(disc)) / 9.8
            if tl is not None and t >= tl:
                x = x0 + vx * tl
                c.drawOval(skia.Rect(x - s * 2.2, -.012, x + s * 2.2, .012), fill_paint(col(self.color)))
            else:
                x = x0 + vx * t
                y = y0 + vy * t - 4.9 * t * t
                v = (vx, vy - 9.8 * t)
                sp = math.hypot(*v) + 1e-6
                st = min(.09, sp * .012)
                c.drawLine(x, y, x - v[0] / sp * st, y - v[1] / sp * st, stroke_paint(col(self.color), s * 1.4))


class SlashLine(FX):
    def __init__(self, f0, dur, p0, p1, color='#ffffff', width=.05):
        super().__init__(f0, dur)
        self.p0, self.p1, self.color, self.width = p0, p1, color, width

    def draw(self, c, f, sc):
        a = f - self.f0
        grow = min(1, (a + 1) / 2)
        u = a / self.dur
        x1 = lerp(self.p0[0], self.p1[0], grow)
        y1 = lerp(self.p0[1], self.p1[1], grow)
        w = self.width * (1 - u) ** .5
        c.drawLine(self.p0[0], self.p0[1], x1, y1, stroke_paint(col('#000000'), w * 1.8, .35 * (1 - u)))
        c.drawLine(self.p0[0], self.p0[1], x1, y1, stroke_paint(col(self.color), w, 1 - u * .6))


class Ring(FX):
    def __init__(self, f0, pos, dur=10, r1=1.6, flat=.35):
        super().__init__(f0, dur)
        self.pos, self.r1, self.flat = pos, r1, flat

    def draw(self, c, f, sc):
        u = (f - self.f0) / self.dur
        r = self.r1 * EASE['out'](u)
        c.drawOval(skia.Rect(self.pos[0] - r, self.pos[1] - r * self.flat, self.pos[0] + r, self.pos[1] + r * self.flat),
                   stroke_paint(col('#ffffff'), .06 * (1 - u) + .005, 1 - u))


class GlowLine(FX):
    """Thin glowing cut line on a body, following a function of frame."""

    def __init__(self, f0, dur, fn):
        super().__init__(f0, dur)
        self.fn = fn

    def draw(self, c, f, sc):
        p0, p1 = self.fn(f)
        u = (f - self.f0) / self.dur
        c.drawLine(p0[0], p0[1], p1[0], p1[1], stroke_paint(col('#ffffff'), .022, 1 - u))


# screen space fx --------------------------------------------------------------

class Flash(FX):
    space = 'post'

    def __init__(self, f0, dur=2, kind='invert', center=None, strength=1.0):
        super().__init__(f0, dur)
        self.kind, self.center, self.strength = kind, center, strength

    def draw(self, c, f, sc):
        u = (f - self.f0) / max(1, self.dur)
        if self.kind == 'invert':
            pass  # handled in Scene.render (grayscale negative)
        elif self.kind == 'white':
            c.drawRect(skia.Rect(0, 0, W, H), fill_paint(skia.ColorWHITE, (1 - u) * self.strength))
        elif self.kind == 'red':
            rg = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), H * .75,
                                                [skia.Color(150, 0, 0, 0), skia.Color(150, 0, 0, int(200 * (1 - u) * self.strength))], [.35, 1])
            p = skia.Paint(); p.setShader(rg)
            c.drawRect(skia.Rect(0, 0, W, H), p)
        elif self.kind == 'black':
            c.drawRect(skia.Rect(0, 0, W, H), fill_paint(skia.ColorBLACK, (1 - u) * self.strength))
        elif self.kind == 'white_in':
            c.drawRect(skia.Rect(0, 0, W, H), fill_paint(skia.ColorWHITE, min(1, u * u) * self.strength))
        elif self.kind == 'radial':
            cx, cy = sc.to_screen(self.center, f) if self.center else (W / 2, H / 2)
            rad = 900 * (1 + u * .3)
            sh = skia.GradientShader.MakeRadial(skia.Point(cx, cy), rad,
                                                [skia.Color(255, 255, 255, 0), skia.Color(255, 255, 255, 0), skia.Color(10, 10, 10, int(230 * self.strength * (1 - u)))],
                                                [0, .45, 1])
            p = skia.Paint(); p.setShader(sh)
            c.drawRect(skia.Rect(0, 0, W, H), p)


class SpeedLines(FX):
    space = 'post'

    def __init__(self, f0, dur, angle=0, n=34, color='#111111', alpha=.55, seed=9, band=(0.15, 0.85)):
        super().__init__(f0, dur)
        self.angle, self.n, self.color, self.alpha, self.seed, self.band = angle, n, color, alpha, seed, band

    def draw(self, c, f, sc):
        r = random.Random(self.seed + f // 2)
        u = (f - self.f0) / self.dur
        c.save(); c.translate(W / 2, H / 2); c.rotate(self.angle)
        for _ in range(self.n):
            y = r.uniform(-H * .5, H * .5) * (self.band[1] - self.band[0]) * 2 + (self.band[0] + self.band[1] - 1) * H * .5
            x = r.uniform(-W * 1.2, W * 1.2)
            ln = r.uniform(200, 900)
            c.drawLine(x, y, x + ln, y, stroke_paint(col(self.color), r.uniform(2, 7), self.alpha * (1 - u * .5) * r.uniform(.3, 1)))
        c.restore()


class Wedges(FX):
    """Black diagonal panels sliding in (cinematic transition)."""
    space = 'post'

    def __init__(self, f0, dur, close=True, angle=12):
        super().__init__(f0, dur)
        self.close, self.angle = close, angle

    def draw(self, c, f, sc):
        u = EASE['in' if self.close else 'out']((f - self.f0) / self.dur)
        if not self.close:
            u = 1 - u
        c.save(); c.translate(W / 2, H / 2); c.rotate(self.angle)
        off = lerp(W * 1.3, 0, u)
        c.drawRect(skia.Rect(-3000, -3000, -off, 3000), fill_paint(skia.ColorBLACK))
        c.drawRect(skia.Rect(off, -3000, 3000, 3000), fill_paint(skia.ColorBLACK))
        c.restore()


class Text(FX):
    space = 'post'

    def __init__(self, f0, dur, text, y=H * .5, size=90, color='#ffffff', bold=True, fade=6):
        super().__init__(f0, dur)
        self.text, self.y, self.size, self.color, self.fade = text, y, size, color, fade
        self.font = skia.Font(skia.Typeface('Impact') or skia.Typeface('Arial', skia.FontStyle.Bold()), size)

    def draw(self, c, f, sc):
        a = f - self.f0
        al = min(1, (a + 1) / self.fade, (self.dur - a) / self.fade)
        w = self.font.measureText(self.text)
        c.drawString(self.text, W / 2 - w / 2, self.y, self.font, fill_paint(col(self.color), max(0, al)))


# --------------------------------------------------------------------------- scene

class Scene:
    def __init__(self, frames, bg_seed=11):
        self.frames = frames
        self.chars = []
        self.fx = []
        self.cam = []       # keys: f, cx, cy, zoom, rot, ease
        self.shakes = []    # (f0, dur, amp_px)
        self.audio = []     # (frame, name, kwargs)
        self.speed = []     # slo-mo windows in story frames: (s0, s1, rate)
        self.themes = [(-1e9, 'light')]
        self._smooth = False
        self._map = None
        self.bg = self._make_bg(bg_seed)
        rng = np.random.default_rng(bg_seed)
        self.grain = []
        for _ in range(3):
            g = rng.integers(0, 256, (H // 2, W // 2), dtype=np.uint8)
            g = np.repeat(np.repeat(g, 2, 0), 2, 1)
            a = np.dstack([g, g, g, np.full_like(g, 255)])
            self.grain.append(skia.Image.fromarray(np.ascontiguousarray(a)))
        self.watermark = True
        self.floor_color = '#151515'

    # ---- authoring helpers
    def add(self, ch):
        self.chars.append(ch)
        return ch

    def camkey(self, f, cx, cy, zoom, rot=0.0, ease='io'):
        self.cam.append(dict(f=f, cx=cx, cy=cy, zoom=zoom, rot=rot, ease=ease))
        self.cam.sort(key=lambda k: k['f'])

    def cut(self, f, cx, cy, zoom, rot=0.0):
        """Hard cut: camera jumps at frame f."""
        self.camkey(f - .001, *self.cam_at(f - .001)[:4], ease='lin') if self.cam else None
        self.camkey(f, cx, cy, zoom, rot, ease='step')

    def shake(self, f0, dur, amp):
        self.shakes.append((f0, dur, amp))

    def sfx(self, at, name, **kw):
        self.audio.append((at, name, kw))

    def add_fx(self, fx):
        self.fx.append(fx)
        return fx

    # ---- time remap (slo-mo). Authoring is in story frames; output frames are real video frames.
    def slowmo(self, s0, s1, rate):
        self.speed.append((s0, s1, rate)); self._map = None

    def edit(self, clips):
        """Play story ranges in this order, e.g. [(900, 960), (0, 1400)] for a cold open."""
        self.clips = clips; self._map = None

    def _rate(self, st):
        for s0, s1, r in self.speed:
            if s0 <= st < s1:
                return r
        return 1.0

    def _build_map(self):
        clips = getattr(self, 'clips', None) or [(0, 10 ** 7)]
        segs = []
        o = 0.0
        for c0, c1 in clips:
            pts = {c0, c1}
            for s0, s1, r in self.speed:
                for b in (s0, s1):
                    if c0 < b < c1:
                        pts.add(b)
            pts = sorted(pts)
            for a, b in zip(pts, pts[1:]):
                r = self._rate((a + b) / 2)
                d = (b - a) / r
                segs.append((o, o + d, a, b, r))
                o += d
        self._map = segs
        self.length = o

    def story(self, fo):
        if self._map is None:
            self._build_map()
        for o0, o1, a, b, r in self._map:
            if o0 <= fo < o1:
                return a + (fo - o0) * r, r
        o0, o1, a, b, r = self._map[-1]
        return b + (fo - o1), 1.0

    def outs_of(self, st):
        if self._map is None:
            self._build_map()
        return [o0 + (st - a) / r for o0, o1, a, b, r in self._map if a <= st < b]

    def out_of(self, st):
        o = self.outs_of(st)
        if o:
            return o[0]
        o0, o1, a, b, r = self._map[-1]
        return o1 + (st - b)

    def theme(self, f, name):
        self.themes.append((f, name)); self.themes.sort()

    def theme_at(self, f):
        cur = 'light'
        for t0, n in self.themes:
            if f >= t0:
                cur = n
        return cur

    # ---- camera
    def cam_at(self, f):
        ks = self.cam
        if f <= ks[0]['f']:
            k = ks[0]; return k['cx'], k['cy'], k['zoom'], k['rot']
        if f >= ks[-1]['f']:
            k = ks[-1]; return k['cx'], k['cy'], k['zoom'], k['rot']
        for i in range(len(ks) - 1):
            k0, k1 = ks[i], ks[i + 1]
            if k0['f'] <= f < k1['f']:
                break
        u = EASE[k1['ease']]((f - k0['f']) / max(1e-6, k1['f'] - k0['f']))
        return tuple(lerp(k0[n], k1[n], u) for n in ('cx', 'cy', 'zoom', 'rot'))

    def shake_at(self, f):
        sx = sy = 0.0
        r = random.Random(int(f // 2) * 7919)
        for f0, dur, amp in self.shakes:
            if f0 <= f < f0 + dur:
                a = amp * (1 - (f - f0) / dur) ** 2
                sx += r.uniform(-a, a); sy += r.uniform(-a, a)
        return sx, sy

    def matrix(self, f, cam=None):
        cx, cy, z, rot = cam if cam is not None else self.cam_at(f)
        sx, sy = self.shake_at(f)
        m = skia.Matrix()
        m.preTranslate(W / 2 + sx, H / 2 + sy)
        m.preRotate(rot)
        m.preScale(z, -z)
        m.preTranslate(-cx, -cy)
        return m

    def to_screen(self, p, f):
        m = self.matrix(f)
        q = m.mapXY(p[0], p[1])
        return q.x(), q.y()

    # ---- background
    def _make_bg(self, seed):
        """Dry-brush ink smudges: each smudge is a bundle of broken bristle lines."""
        r = random.Random(seed)
        strokes = []
        for _ in range(85):
            x = r.uniform(-10, 10)
            y = r.uniform(.5, 5.5) ** 1.0
            ln = r.uniform(.25, 1.4)
            thick = r.uniform(.03, .13)
            curl = r.uniform(-.06, .06)
            shade = r.choice([95, 110, 125, 140, 155])
            alpha = r.uniform(.25, .6) * (1.15 - min(1, y / 6))
            bristles = []
            for b in range(r.randint(5, 11)):
                off = r.uniform(-.5, .5) * thick
                s0 = r.uniform(0, .25); s1 = r.uniform(.7, 1.0)
                pts = []
                n = 8
                for i in range(n):
                    u = s0 + (s1 - s0) * i / (n - 1)
                    pts.append((x + ln * u, y + off + curl * math.sin(u * 3.1) + r.uniform(-.006, .006)))
                bristles.append((pts, r.uniform(.006, .02), r.uniform(.35, 1.0)))
            strokes.append((bristles, shade, alpha))
        return strokes

    def draw_bg(self, c, f, cam=None):
        cx, cy, z, rot = cam if cam is not None else self.cam_at(f)
        big = 60
        dark = self.theme_at(f) == 'dark'
        cols = ([col('#2c2c2c'), col('#3d3d3d'), col('#262626')] if dark else
                [col('#9b9b9b'), col('#cfcfcf'), col('#f4f4f2')])
        sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 3.2)], cols, [0, .28, 1])
        p = skia.Paint(); p.setShader(sh)
        c.drawRect(skia.Rect(cx - big, 0, cx + big, cy + big), p)
        rough = skia.DiscretePathEffect.Make(.04, .004, 3)
        for bristles, shade, alpha in self.bg:
            for pts, w, a in bristles:
                path = skia.Path(); path.moveTo(*pts[0])
                for q in pts[1:]:
                    path.lineTo(*q)
                v = min(255, shade + 40) if dark else shade
                sp = stroke_paint(skia.Color(v, v, v), w, alpha * a * (.45 if dark else 1))
                sp.setPathEffect(rough)
                c.drawPath(path, sp)
        c.drawRect(skia.Rect(cx - big, cy - big, cx + big, 0), fill_paint(col(self.floor_color)))

    def draw_floor(self, c, f, snap, M=None, cam=None):
        """Glossy floor: blurred dark mirror of the frame, then a thick black ground bar."""
        cx, cy, z, rot = cam if cam is not None else self.cam_at(f)
        M = M if M is not None else self.matrix(f)
        inv = skia.Matrix()
        M.invert(inv)
        R = skia.Matrix.Concat(M, skia.Matrix.Concat(skia.Matrix.Scale(1, -1), inv))
        floor = skia.Path()
        floor.addRect(skia.Rect(cx - 60, cy - 60, cx + 60, 0))
        floor.transform(M)
        c.save()
        c.clipPath(floor, skia.ClipOp.kIntersect, True)
        c.drawRect(skia.Rect(0, 0, W, H), fill_paint(col('#141414')))
        if snap is not None:
            c.save()
            c.concat(R)
            p = skia.Paint()
            p.setImageFilter(skia.ImageFilters.Blur(5, 5))
            k = .36
            p.setColorFilter(skia.ColorFilters.Matrix([k, 0, 0, 0, .02, 0, k, 0, 0, .02, 0, 0, k, 0, .02, 0, 0, 0, 1, 0]))
            c.drawImage(snap, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), p)
            c.restore()
        c.concat(M)
        sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, -2.4)],
                                            [skia.Color(0, 0, 0, 40), skia.Color(0, 0, 0, 235)])
        gp = skia.Paint(); gp.setShader(sh)
        c.drawRect(skia.Rect(cx - 60, cy - 60, cx + 60, 0), gp)
        c.drawRect(skia.Rect(cx - 60, -.075, cx + 60, 0), fill_paint(col('#050505')))
        c.restore()

    # ---- characters
    def char_joints(self, ch, f, t=None):
        s = (f if self._smooth else f - (f % 2)) if t is None else t
        trem = 0.0
        for f0, f1, amp in ch.tremble:
            if f0 <= f < f1:
                trem = amp
        return ch.joints(s, boil_seed=ch.seed * 100003 + int(s) if t is None else None, tremble=trem)

    def draw_char(self, c, ch, f, alpha=1.0):
        if not (ch.visible[0] <= f < ch.visible[1]):
            return
        s = f if self._smooth else f - (f % 2)
        # ghosts (afterimages)
        for g0, g1 in ch.ghosts:
            if g0 <= f < g1:
                for k in range(4, 0, -1):
                    jt = ch.joints(s - k * .9)
                    draw_figure(c, jt, ch.color, alpha * .14 * (5 - k) / 4, sword=True)
        af = getattr(ch, 'alpha_fn', None)
        if af is not None:
            alpha = alpha * af(f)
            if alpha <= .01:
                return
        if ch.split and ch.split['f'] <= f < ch.split['f'] + 4000:
            self._draw_split(c, ch, f, alpha)
            return
        j = self.char_joints(ch, f)
        lost = {n for n, f0 in ch.lost.items() if f0 <= f < f0 + 4000}
        j['lost'] = lost
        if lost or alpha < 1:
            draw_figure(c, j, ch.color, alpha)
            return
        # motion smear: blurred in-betweens when limbs move fast between drawings
        jp = ch.joints(s - 2)
        mv = max(math.hypot(j[n][0] - jp[n][0], j[n][1] - jp[n][1]) for n in ('R', 'L', 'F', 'B', 'head'))
        if mv > .22 and not any(g0 <= f < g1 for g0, g1 in ch.ghosts):
            lp = skia.Paint(); lp.setAlphaf(min(.32, mv * .25))
            lp.setImageFilter(skia.ImageFilters.Blur(.022, .022))
            c.saveLayer(None, lp)
            for kk in (.3, .6, .9, 1.2, 1.5, 1.8):
                draw_figure(c, ch.joints(s - 2 + kk), ch.color, .55, rough=False)
            c.restore()
        draw_figure(c, j, ch.color, alpha)

    def draw_trails(self, c, ch, f):
        s = f if self._smooth else f - (f % 2)
        for t0, t1 in ch.trails:
            if not (t0 <= s <= t1 + 4):
                continue
            for lag, al in ((0, .9), (2, .45), (4, .2)):
                e = s - lag
                if not (t0 < e <= t1 + 1):
                    continue
                pts_tip, pts_mid = [], []
                for i in range(13):
                    tt = e - 2 + 2 * i / 12
                    if tt < t0:
                        continue
                    j = ch.joints(tt)
                    h0, h1, tip = ch.blade(j)
                    mid = lerp2(h1, tip, .38)
                    pts_tip.append(tip); pts_mid.append(mid)
                if len(pts_tip) < 2:
                    continue
                d = math.hypot(pts_tip[-1][0] - pts_tip[0][0], pts_tip[-1][1] - pts_tip[0][1])
                if d < .25:
                    continue
                path = skia.Path(); path.moveTo(*pts_tip[0])
                for q in pts_tip[1:]:
                    path.lineTo(*q)
                for q in reversed(pts_mid):
                    path.lineTo(*q)
                path.close()
                sh = skia.GradientShader.MakeLinear([skia.Point(*pts_tip[0]), skia.Point(*pts_tip[-1])],
                                                    [skia.Color(120, 120, 120, 0), skia.Color(190, 190, 190, int(200 * al)),
                                                     skia.Color(250, 250, 250, int(255 * al))], [0, .6, 1])
                lp = skia.Paint(); lp.setImageFilter(skia.ImageFilters.Blur(.008, .008))
                c.saveLayer(None, lp)
                p = skia.Paint(AntiAlias=True); p.setShader(sh)
                c.drawPath(path, p)
                edge = skia.Path(); edge.moveTo(*pts_tip[0])
                for q in pts_tip[1:]:
                    edge.lineTo(*q)
                c.drawPath(edge, stroke_paint(col('#ffffff'), .016, al))
                c.restore()

    def slice_char(self, ch, f, p, ang, top_keys, bot_keys, freeze_t=None):
        """Cut character `ch` at frame f along a line through p at angle ang (deg).
        top_keys / bot_keys: [(age, dx, dy, rot_deg, pivot)] rigid motion of each piece."""
        ch.split = dict(f=f, p=p, ang=ang, top=top_keys, bot=bot_keys, t=freeze_t if freeze_t is not None else f - f % 2)

    def _piece_xform(self, keys, age):
        if age <= keys[0][0]:
            k = keys[0]; return k[1:]
        for i in range(len(keys) - 1):
            a, b = keys[i], keys[i + 1]
            if a[0] <= age < b[0]:
                u = (age - a[0]) / (b[0] - a[0])
                ez = EASE[b[5] if len(b) > 5 else 'lin'](u)
                return (lerp(a[1], b[1], ez), lerp(a[2], b[2], ez), lerp(a[3], b[3], ez), b[4])
        k = keys[-1]; return k[1:5]

    def piece_point(self, ch, which, q, f):
        """World position of a point q (in frozen pose space) on a piece at frame f."""
        sp = ch.split
        age = f - sp['f']
        dx, dy, rot, piv = self._piece_xform(sp[which], age)
        a = math.radians(rot)
        x, y = q[0] - piv[0], q[1] - piv[1]
        return (piv[0] + x * math.cos(a) - y * math.sin(a) + dx, piv[1] + x * math.sin(a) + y * math.cos(a) + dy)

    def _draw_split(self, c, ch, f, alpha):
        sp = ch.split
        j = ch.joints(sp['t'], boil_seed=ch.seed * 100003 + int(sp['t']))
        age = (f if self._smooth else f - (f % 2)) - sp['f']
        a = math.radians(sp['ang'])
        d = (math.cos(a), math.sin(a))
        n = (-d[1], d[0]) if (-d[1]) * 0 + d[0] >= 0 else (d[1], -d[0])
        if n[1] < 0:
            n = (-n[0], -n[1])
        P = sp['p']
        for which, sign in (('bot', -1), ('top', 1)):
            dx, dy, rot, piv = self._piece_xform(sp[which], max(0, age))
            c.save()
            c.translate(dx, dy)
            c.translate(piv[0], piv[1]); c.rotate(rot); c.translate(-piv[0], -piv[1])
            half = skia.Path()
            L = 20
            q0 = (P[0] - d[0] * L, P[1] - d[1] * L)
            q1 = (P[0] + d[0] * L, P[1] + d[1] * L)
            half.moveTo(*q0); half.lineTo(*q1)
            half.lineTo(q1[0] + sign * n[0] * L, q1[1] + sign * n[1] * L)
            half.lineTo(q0[0] + sign * n[0] * L, q0[1] + sign * n[1] * L)
            half.close()
            c.clipPath(half, skia.ClipOp.kIntersect, True)
            draw_figure(c, j, ch.color, alpha)
            c.restore()

    # ---- frame
    def draw_world(self, c, f, M, cam):
        c.save()
        c.concat(M)
        self.draw_bg(c, f, cam)
        for fx in self.fx:
            if fx.space == 'world' and fx.layer == 0 and fx.active(f):
                fx.draw(c, f, self)
        for ch in self.chars:
            self.draw_trails(c, ch, f)
        for ch in self.chars:
            self.draw_char(c, ch, f)
        for fx in self.fx:
            if fx.space == 'world' and fx.layer == 1 and fx.active(f):
                fx.draw(c, f, self)
        c.restore()

    def render(self, fo):
        f, rate = self.story(fo)
        self._smooth = rate < .6
        surf = skia.Surface(W, H)
        c = surf.getCanvas()
        c.clear(skia.ColorWHITE)
        split = next((fx for fx in self.fx if isinstance(fx, SplitView) and fx.active(f)), None)
        if split is not None:
            c.clear(skia.ColorBLACK)
            for poly, camfn in split.panels:
                cam = camfn(f)
                M = self.matrix(f, cam)
                c.save(); c.clipPath(poly, skia.ClipOp.kIntersect, True)
                self.draw_world(c, f, M, cam)
                self.draw_floor(c, f, None, M, cam)
                c.restore()
            split.draw_borders(c)
        else:
            cam = self.cam_at(f)
            M = self.matrix(f)
            self.draw_world(c, f, M, cam)
            self.draw_floor(c, f, surf.makeImageSnapshot(), M, cam)
        # screen fx (post)
        for fx in self.fx:
            if fx.space == 'post' and fx.active(f) and not isinstance(fx, Flash):
                fx.draw(c, f, self)
        # vignette
        vg = skia.GradientShader.MakeRadial(skia.Point(W / 2, H * .48), H * .72,
                                            [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 95)], [0, .6, 1])
        vp = skia.Paint(); vp.setShader(vg)
        c.drawRect(skia.Rect(0, 0, W, H), vp)
        # film grain, changes on twos
        gp = skia.Paint(); gp.setAlphaf(.07); gp.setBlendMode(skia.BlendMode.kOverlay)
        c.drawImage(self.grain[int(fo // 2) % len(self.grain)], 0, 0, skia.SamplingOptions(), gp)
        for fx in self.fx:
            if isinstance(fx, Flash) and fx.active(f):
                fx.draw(c, f, self)
        for fx in self.fx:
            if isinstance(fx, Grade) and fx.active(f):
                fx.apply(c, surf, f)
        img = surf.makeImageSnapshot()
        if any(isinstance(fx, Flash) and fx.kind == 'invert' and fx.active(f) for fx in self.fx):
            m = [-.30, -.59, -.11, 0, 1,
                 -.30, -.59, -.11, 0, 1,
                 -.30, -.59, -.11, 0, 1,
                 0, 0, 0, 1, 0]
            p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Matrix(m))
            c.drawImage(img, 0, 0, skia.SamplingOptions(), p)
        if self.watermark:
            self.draw_watermark(c)
        return surf.makeImageSnapshot()

    def draw_watermark(self, c):
        tf = skia.Typeface('Arial', skia.FontStyle.Bold())
        f1 = skia.Font(tf, 40)
        t = '@tillimaan'
        w = f1.measureText(t)
        p = fill_paint(skia.ColorWHITE, .85)
        sp = fill_paint(skia.ColorBLACK, .45)
        c.drawString(t, W / 2 - w / 2 + 2, 172, f1, sp)
        c.drawString(t, W / 2 - w / 2, 170, f1, p)
        f2 = skia.Font(tf, 170)
        t2 = 'TilliMaan'
        w2 = f2.measureText(t2)
        c.drawString(t2, W / 2 - w2 / 2, H * .5 + 60, f2, fill_paint(col('#808080'), .08))

    # ---- output
    def to_array(self, img):
        return img.toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)

    def write_video(self, path, f0=0, f1=None, audio=None):
        f1 = self.frames if f1 is None else f1
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
               '-r', str(FPS), '-i', '-']
        if audio:
            cmd += ['-i', audio, '-c:a', 'aac', '-b:a', '192k', '-shortest']
        cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                '-movflags', '+faststart', path]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(f0, f1):
            pr.stdin.write(self.to_array(self.render(f)).tobytes())
        pr.stdin.close()
        pr.wait()

    def audio_out(self):
        return [(o, n, kw) for a, n, kw in self.audio for o in self.outs_of(a)]

    def contact_sheet(self, frames, path, cols=6, scale=.25):
        tw, th = int(W * scale), int(H * scale)
        rows = (len(frames) + cols - 1) // cols
        surf = skia.Surface(tw * cols, th * rows)
        c = surf.getCanvas(); c.clear(skia.ColorBLACK)
        font = skia.Font(skia.Typeface('Arial', skia.FontStyle.Bold()), 22)
        for i, f in enumerate(frames):
            img = self.render(f)
            x, y = (i % cols) * tw, (i // cols) * th
            c.drawImageRect(img, skia.Rect(x, y, x + tw, y + th), skia.SamplingOptions(skia.FilterMode.kLinear))
            c.drawString(str(f), x + 8, y + 26, font, fill_paint(col('#ff2222')))
        surf.makeImageSnapshot().save(path, skia.kPNG)


# --------------------------------------------------------------------------- framing fx

class Mask(FX):
    """Black outside a band: kind 'h' (horizontal band of height size px) or 'v' (vertical band of width size px),
    rotated by angle around the screen centre. Optional open animation over `anim` frames."""
    space = 'post'

    def __init__(self, f0, dur, size=760, kind='h', angle=0.0, cy=H * .5, cx=W * .5, anim=0, size0=None):
        super().__init__(f0, dur)
        self.size, self.kind, self.angle, self.cy, self.cx, self.anim = size, kind, angle, cy, cx, anim
        self.size0 = size0 if size0 is not None else size

    def draw(self, c, f, sc):
        a = f - self.f0
        s = self.size
        if self.anim and a < self.anim:
            s = lerp(self.size0, self.size, EASE['out'](a / self.anim))
        p = skia.Path()
        p.setFillType(skia.PathFillType.kEvenOdd)
        p.addRect(skia.Rect(-10, -10, W + 10, H + 10))
        band = skia.Path()
        if self.kind == 'h':
            band.addRect(skia.Rect(-3000, -s / 2, 3000, s / 2))
        else:
            band.addRect(skia.Rect(-s / 2, -3000, s / 2, 3000))
        m = skia.Matrix(); m.preTranslate(self.cx, self.cy); m.preRotate(self.angle)
        band.transform(m)
        p.addPath(band)
        c.drawPath(p, fill_paint(skia.ColorBLACK))


class SplitView(FX):
    """Several camera panels at once. panels: [(screen polygon points, cam_fn(f) -> (cx, cy, zoom, rot))]."""
    space = 'split'

    def __init__(self, f0, dur, panels, border=26):
        super().__init__(f0, dur)
        self.border = border
        self.polys = [p for p, _ in panels]
        self.panels = []
        for pts, fn in panels:
            path = skia.Path(); path.moveTo(*pts[0])
            for q in pts[1:]:
                path.lineTo(*q)
            path.close()
            self.panels.append((path, fn))

    def draw_borders(self, c):
        for pts in self.polys:
            path = skia.Path(); path.moveTo(*pts[0])
            for q in pts[1:]:
                path.lineTo(*q)
            path.close()
            c.drawPath(path, stroke_paint(skia.ColorBLACK, self.border))


def _render_chunk(args):
    modname, a, b, path = args
    import importlib
    mod = importlib.import_module(modname)
    mod.sc.write_video(path, a, b)
    return path


def render_parallel(modname, sc, out, audio, workers=7, tmpdir='out/chunks'):
    import os
    from multiprocessing import Pool
    os.makedirs(tmpdir, exist_ok=True)
    n = sc.frames
    step = (n + workers - 1) // workers
    jobs = [(modname, a, min(n, a + step), f'{tmpdir}/c{i:02d}.mp4') for i, a in enumerate(range(0, n, step))]
    with Pool(len(jobs)) as pool:
        parts = pool.map(_render_chunk, jobs)
    lst = f'{tmpdir}/list.txt'
    with open(lst, 'w') as fh:
        for p in parts:
            fh.write(f"file '{os.path.abspath(p)}'\n")
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst]
    if audio:
        cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'copy', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)


class Grade(FX):
    """Whole-frame grade: kind 'blur' (dazed), 'desat' (flashback, warm faded), 'dark' (vignette crush)."""
    space = 'grade'

    def __init__(self, f0, dur, kind='blur', amount=1.0, fade=4):
        super().__init__(f0, dur)
        self.kind, self.amount, self.fade = kind, amount, fade

    def draw(self, c, f, sc):
        pass

    def apply(self, c, surf, f):
        a = f - self.f0
        k = self.amount * min(1, (a + 1) / self.fade, (self.dur - a) / self.fade)
        if k <= 0:
            return
        img = surf.makeImageSnapshot()
        p = skia.Paint()
        if self.kind == 'blur':
            p.setImageFilter(skia.ImageFilters.Blur(14 * k, 14 * k))
            c.drawImage(img, 0, 0, skia.SamplingOptions(), p)
        elif self.kind == 'desat':
            m = [.33, .55, .12, 0, .06, .30, .52, .11, 0, .03, .26, .46, .10, 0, 0, 0, 0, 0, 1, 0]
            p.setColorFilter(skia.ColorFilters.Matrix(m))
            p.setAlphaf(min(1, k))
            c.drawImage(img, 0, 0, skia.SamplingOptions(), p)
            c.drawRect(skia.Rect(0, 0, W, H), fill_paint(col('#f3e3c0'), .10 * k))
        elif self.kind == 'memory':
            # sepia, soft dreamy edges, dark burnt vignette: clearly 'not now'
            m = [.39, .77, .19, 0, .04, .35, .69, .17, 0, .02, .27, .53, .13, 0, -.02, 0, 0, 0, 1, 0]
            p.setColorFilter(skia.ColorFilters.Matrix(m))
            c.drawImage(img, 0, 0, skia.SamplingOptions(), p)
            edge = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), H * .62,
                                                  [skia.Color(40, 22, 8, 0), skia.Color(40, 22, 8, int(235 * k))], [.45, 1])
            v = skia.Paint(); v.setShader(edge)
            c.drawRect(skia.Rect(0, 0, W, H), v)


class Door(FX):
    """Huge tower door at world x (centre), width w, height h. open_f0..open_f1 slides the two leaves apart."""
    layer = 0

    def __init__(self, f0, dur, x, numeral='I', w=2.6, h=4.2, open_at=None, open_dur=24, glow=None,
                 glow_until=None, pairs=((0, .55),)):
        super().__init__(f0, dur)
        self.x, self.numeral, self.w, self.h = x, numeral, w, h
        self.open_at, self.open_dur, self.glow = open_at, open_dur, glow
        self.glow_until, self.pairs = glow_until, pairs

    def draw(self, c, f, sc):
        x, w, h = self.x, self.w, self.h
        u = 0.0
        if self.open_at is not None and f >= self.open_at:
            u = EASE['io'](min(1, (f - self.open_at) / self.open_dur))
        c.drawRect(skia.Rect(x - w / 2 - .25, 0, x + w / 2 + .25, h + .35), fill_paint(col('#3a3633')))
        c.drawRect(skia.Rect(x - w / 2, 0, x + w / 2, h), fill_paint(col('#050505')))
        if self.glow is not None and u > .05 and (self.glow_until is None or f < self.glow_until):
            for px, py in self.pairs:
                for ex in (-.18, .18):
                    ep = stroke_paint(self.glow, .05, min(1, u * 2))
                    ep.setMaskFilter(skia.MaskFilter.MakeBlur(skia.BlurStyle.kSolid_BlurStyle, .04))
                    c.drawLine(x + px + ex - .07, h * py, x + px + ex + .07, h * py - .01, ep)
        lw = w / 2 * (1 - u)
        for side in (-1, 1):
            x0 = x + side * (w / 2)
            x1 = x0 - side * lw
            if abs(x1 - x0) < .01:
                continue
            c.drawRect(skia.Rect(min(x0, x1), 0, max(x0, x1), h), fill_paint(col('#4a3f36')))
            for i in range(1, 6):
                yy = h * i / 6
                c.drawLine(min(x0, x1), yy, max(x0, x1), yy, stroke_paint(col('#2c2520'), .03))
            c.drawLine(x1, 0, x1, h, stroke_paint(col('#1a1512'), .05))
        tf = skia.Font(skia.Typeface('Times New Roman', skia.FontStyle.Bold()), 1)
        c.save(); c.translate(x, h + .06); c.scale(.32, -.32)
        tw = tf.measureText(self.numeral)
        c.drawString(self.numeral, -tw / 2, 0, tf, fill_paint(col('#d9a521')))
        c.restore()


class Tower(FX):
    """Distant tower silhouette with ten windows (world, behind everything)."""
    layer = 0

    def __init__(self, f0, dur, x, w=1.6, h=9.0, lit=0):
        super().__init__(f0, dur)
        self.x, self.w, self.h, self.lit = x, w, h, lit

    def draw(self, c, f, sc):
        x, w, h = self.x, self.w, self.h
        p = skia.Path()
        p.moveTo(x - w / 2, 0); p.lineTo(x - w * .38, h); p.lineTo(x, h + .9); p.lineTo(x + w * .38, h); p.lineTo(x + w / 2, 0)
        p.close()
        c.drawPath(p, fill_paint(col('#3b3b3b'), .9))
        for i in range(10):
            yy = .6 + i * (h - 1.0) / 10
            on = i < self.lit or (i == self.lit and int(f) % 30 < 15)
            c.drawRect(skia.Rect(x - .09, yy, x + .09, yy + .32), fill_paint(col('#d9a521') if on else col('#1d1d1d')))


class Crack(FX):
    """Ground crack lines radiating from x along the floor top."""
    layer = 1

    def __init__(self, f0, dur, x, size=1.2, seed=3):
        super().__init__(f0, dur)
        r = random.Random(seed)
        self.x = x
        self.lines = []
        for side in (-1, 1):
            for _ in range(3):
                pts = [(x, 0)]
                cx = x
                for i in range(4):
                    cx += side * r.uniform(.1, .35) * size
                    pts.append((cx, r.uniform(-.05, .05)))
                self.lines.append(pts)

    def draw(self, c, f, sc):
        a = min(1, (f - self.f0 + 1) / 3)
        for pts in self.lines:
            path = skia.Path(); path.moveTo(*pts[0])
            n = max(2, int(len(pts) * a))
            for q in pts[1:n]:
                path.lineTo(*q)
            c.drawPath(path, stroke_paint(col('#8c8c8c'), .025, .9))


class Bubble(FX):
    """Comic speech bubble (screen space) above a character's head, tail pointing at it."""
    space = 'post'

    def __init__(self, f0, dur, ch, text, size=64, up=230, dx=0, pop=4):
        super().__init__(f0, dur)
        self.ch, self.text, self.size, self.up, self.dx, self.pop = ch, text, size, up, dx, pop
        self.font = skia.Font(skia.Typeface('Impact') or skia.Typeface('Arial', skia.FontStyle.Bold()), size)

    def draw(self, c, f, sc):
        a = f - self.f0
        k = min(1, (a + 1) / self.pop)
        k = 1 + .25 * math.sin(k * math.pi) if k < 1 else 1      # little overshoot pop
        al = max(0, min(1, (self.dur - a) / 4))
        hx, hy = sc.to_screen(self.ch.joints(f)['head'], f)
        tw = self.font.measureText(self.text)
        bw, bh = tw + 70, self.size + 56
        bx = min(max(hx + self.dx, bw / 2 + 30), W - bw / 2 - 30)
        by = max(hy - self.up, bh / 2 + 220)
        c.save(); c.translate(bx, by); c.scale(k * min(1, (a + 1) / 2), k * min(1, (a + 1) / 2))
        path = skia.Path()
        path.addRRect(skia.RRect.MakeRectXY(skia.Rect(-bw / 2, -bh / 2, bw / 2, bh / 2), bh / 2, bh / 2))
        tail = skia.Path()
        tx, ty = (hx - bx) * .55, bh / 2 + 70
        tail.moveTo(-22, bh / 2 - 6); tail.lineTo(tx, ty); tail.lineTo(22, bh / 2 - 6); tail.close()
        path = skia.Op(path, tail, skia.PathOp.kUnion_PathOp) or path
        c.drawPath(path, fill_paint(col('#ffffff'), al))
        c.drawPath(path, stroke_paint(col('#111111'), 6, al))
        c.drawString(self.text, -tw / 2, self.size * .36, self.font, fill_paint(col('#111111'), al))
        c.restore()


class EndCard(FX):
    """Fade to black, then stacked text lines: [(text, size, color, y_frac, delay_frames)]."""
    space = 'post'

    def __init__(self, f0, dur, lines, fade=12):
        super().__init__(f0, dur)
        self.lines, self.fade = lines, fade
        tf = skia.Typeface('Impact') or skia.Typeface('Arial', skia.FontStyle.Bold())
        self.fonts = [skia.Font(tf, s) for _, s, _, _, _ in lines]

    def draw(self, c, f, sc):
        a = f - self.f0
        c.drawRect(skia.Rect(0, 0, W, H), fill_paint(col('#000000'), min(1, (a + 1) / self.fade)))
        for (t, s, colr, yf, d), font in zip(self.lines, self.fonts):
            al = max(0, min(1, (a - self.fade - d) / 8))
            if al <= 0:
                continue
            w = font.measureText(t)
            c.drawString(t, W / 2 - w / 2, H * yf + (1 - al) * 30, font, fill_paint(col(colr), al))


class Limb(FX):
    """A severed body part that flies, spins, lands and rests on the ground, bleeding.
    Points are world positions at the cut frame; cut end is pts[0]."""
    layer = 1

    def __init__(self, f0, pts, color, width, vel=(1.0, 2.0), spin=-600, dur=400, head=None, weapon_j=None,
                 seed=0, bleed=True):
        super().__init__(f0, dur)
        self.color, self.width, self.head, self.weapon_j = color, width, head, weapon_j
        self.pts0 = pts
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        self.c0 = (cx, cy)
        hr = head[1] if head else 0
        # precompute rigid-body states per frame (x, y, ang)
        x, y, a = cx, cy, 0.0
        vx, vy, w = vel[0], vel[1], spin
        dt = 1 / FPS
        self.st = []
        rest = False
        for i in range(int(dur) + 2):
            self.st.append((x, y, a))
            if rest:
                continue
            vy -= 9.8 * dt
            x += vx * dt; y += vy * dt; a += w * dt
            lo = min(self._xf(p, x, y, a)[1] for p in pts) - hr
            if lo < .012:
                y += .012 - lo
                if abs(vy) < 1.2:
                    rest = True
                vy = -vy * .22; vx *= .45; w *= .35
        r = random.Random(seed)
        self.bleed = bleed

    def _xf(self, p, x, y, a):
        ra = math.radians(a)
        dx, dy = p[0] - self.c0[0], p[1] - self.c0[1]
        return (x + dx * math.cos(ra) - dy * math.sin(ra), y + dx * math.sin(ra) + dy * math.cos(ra))

    def point(self, f, i=0):
        k = max(0, min(len(self.st) - 1, int(f - self.f0)))
        return self._xf(self.pts0[i], *self.st[k])

    def draw(self, c, f, sc):
        k = max(0, min(len(self.st) - 1, int(f - self.f0)))
        x, y, a = self.st[k]
        P = [self._xf(p, x, y, a) for p in self.pts0]
        if len(P) > 1 and self.width > 0:
            path = skia.Path(); path.moveTo(*P[0])
            for q in P[1:]:
                path.lineTo(*q)
            _matte_stroke(c, path, self.color, self.width, 1.0)
        if self.bleed:
            c.drawCircle(P[0][0], P[0][1], self.width * .42, fill_paint(col(BLOOD)))
        if self.head:
            hc, hr, hj = self.head
            hp = self._xf(hc, x, y, a)
            _matte_head(c, hp, hr, col('#e9e5dc') if hj.get('mask') else self.color, 1.0)
            fj = dict(hj); fj['head'] = hp
            _draw_face(c, fj, hr, 1.0)
        if self.weapon_j:
            wj = dict(self.weapon_j)
            wj['R'] = P[-1]
            wj['swa'] = self.weapon_j['swa'] + a
            draw_weapon(c, wj, 1.0)


def _cut_pts(j, a, m, e):
    return [lerp2(j[a], j[m], .45), j[m], j[e]]


def sever(sc, ch, f, part='R', vel=(1.2, 2.2), spin=-700, spurt=True, seed=None):
    """Cut a limb ('R','L','F','B') or the 'head' off `ch` at story frame f.
    The part flies off as a Limb, the stump spurts red blood."""
    seed = f if seed is None else seed
    j = ch.joints(f)
    s = j['s']
    w = LEN['width'] * s
    ch.lost[part] = f
    head = None
    wj = None
    if part == 'head':
        hr = LEN['head'] * (s ** .7)
        pts = [j['neck'], lerp2(j['neck'], j['head'], .6)]
        head = (j['head'], hr, dict(face=j['face'], mask=j['mask'], eyes=j['eyes'], s=s))
        stump = lambda ff: ch.joints(ff)['neck']
    else:
        names = {'R': ('sh', 'eR', 'R'), 'L': ('sh', 'eL', 'L'), 'F': ('hip', 'kF', 'F'), 'B': ('hip', 'kB', 'B')}[part]
        pts = _cut_pts(j, *names)
        if part == 'R' and j['sword']:
            wj = dict(swa=j['swa'], s=s, weapon=j['weapon'], ribbon=j.get('ribbon'), sword=True)
        stump = lambda ff, nm=names: lerp2(ch.joints(ff)[nm[0]], ch.joints(ff)[nm[1]], .45)
    lb = sc.add_fx(Limb(f, pts, ch.color, w, vel=vel, spin=spin, head=head, weapon_j=wj, seed=seed))
    if spurt:
        sc.add_fx(Ink(f, stump, dur=70, n=34, vel=(vel[0] * -.4, 2.2), spread=.7, emit=26, seed=seed))
        sc.add_fx(Ink(f, lambda ff, lb=lb: lb.point(ff, 0), dur=60, n=14, vel=(0, .6), spread=.5, emit=14, seed=seed + 1))
    return lb


def bisect(sc, ch, f, frac=.45, d=1, tilt=12, fall=1, spurt=True):
    """Cut `ch` in half across the torso at story frame f. d = direction the top half slides (+1 / -1).
    The top half slides, tips over and lands; the legs stand a moment, then fold."""
    j = ch.joints(f)
    s = j['s']
    P = lerp2(j['hip'], j['neck'], frac)
    foot = (j['hip'][0], .02)
    drop = -(P[1] - .09 * s)
    top = [(0, 0, 0, 0, P), (6, d * .18 * s, -.05, -d * 18, P, 'in'), (13, d * .5 * s, drop * .9, -d * 80, P, 'in'),
           (17, d * .55 * s, drop, -d * 88, P, 'out')]
    bot = [(0, 0, 0, 0, foot), (9, 0, 0, 0, foot), (21, 0, 0, d * 86 * fall, foot, 'in')]
    sc.slice_char(ch, f, P, tilt * d, top, bot, freeze_t=f)
    if spurt:
        sc.add_fx(Ink(f, lambda ff: sc.piece_point(ch, 'top', P, ff), dur=60, n=26, vel=(d * .6, 1.6), spread=.8, emit=14, seed=f))
        sc.add_fx(Ink(f, lambda ff: sc.piece_point(ch, 'bot', P, ff), dur=60, n=20, vel=(0, 2.2), spread=.6, emit=20, seed=f + 7))
    return P


class Block(FX):
    """Static world rectangles: rects = [(x0, y0, x1, y1, color)]. Optional fall: (f, pivot, ang_deg, dur)."""
    layer = 0

    def __init__(self, f0, dur, rects, fall=None, layer=0):
        super().__init__(f0, dur)
        self.rects, self.fall, self.layer = rects, fall, layer

    def draw(self, c, f, sc):
        c.save()
        if self.fall and f >= self.fall[0]:
            ff, piv, ang, d = self.fall
            u = min(1, (f - ff) / d) ** 2
            c.translate(*piv); c.rotate(ang * u); c.translate(-piv[0], -piv[1])
            c.translate(0, -u * u * 6)
        for x0, y0, x1, y1, colr in self.rects:
            c.drawRect(skia.Rect(x0, y0, x1, y1), fill_paint(col(colr)))
        c.restore()


class Rain(FX):
    """Screen-space slanted rain streaks."""
    space = 'post'

    def __init__(self, f0, dur, n=90, slant=.25, alpha=.35, seed=4, color='#cfd6de'):
        super().__init__(f0, dur)
        r = random.Random(seed)
        self.drops = [(r.uniform(-200, W + 200), r.uniform(0, H), r.uniform(.7, 1.3)) for _ in range(n)]
        self.slant, self.alpha, self.color = slant, alpha, color

    def draw(self, c, f, sc):
        for x, y, v in self.drops:
            yy = (y + f * 95 * v) % (H + 200) - 100
            xx = x + (yy - y) * self.slant
            ln = 60 * v
            c.drawLine(xx, yy, xx - ln * self.slant, yy - ln, stroke_paint(col(self.color), 2.2, self.alpha))


class Chain(FX):
    """Chain between two moving world points: fn(f) -> (p0, p1) or None."""
    layer = 1

    def __init__(self, f0, dur, fn, color='#8a8a8a', width=.025):
        super().__init__(f0, dur)
        self.fn, self.color, self.width = fn, color, width

    def draw(self, c, f, sc):
        r = self.fn(f)
        if not r:
            return
        p0, p1 = r
        p = stroke_paint(col(self.color), self.width)
        p.setPathEffect(skia.DashPathEffect.Make([.05, .025], f * .01))
        c.drawLine(*p0, *p1, p)


class Projectile(FX):
    """An arrow / thrown thing from p0 to p1 over [f0, f0+fly], then stuck to stick_fn(f) (or p1)."""
    layer = 1

    def __init__(self, f0, dur, p0, p1, fly=6, kind='arrow', stick_fn=None):
        super().__init__(f0, dur)
        self.p0, self.p1, self.fly, self.kind, self.stick_fn = p0, p1, fly, kind, stick_fn

    def draw(self, c, f, sc):
        a = f - self.f0
        d = (self.p1[0] - self.p0[0], self.p1[1] - self.p0[1])
        n = math.hypot(*d) or 1
        u = (d[0] / n, d[1] / n)
        if a < self.fly:
            p = lerp2(self.p0, self.p1, a / self.fly)
        else:
            p = self.stick_fn(f) if self.stick_fn else self.p1
        tail = (p[0] - u[0] * .7, p[1] - u[1] * .7)
        c.drawLine(*tail, *p, stroke_paint(col('#3a2a1a'), .025))
        c.drawLine(tail[0], tail[1], tail[0] + u[0] * .12 - u[1] * .06, tail[1] + u[1] * .12 + u[0] * .06, stroke_paint(col('#8a1c1c'), .02))
        c.drawLine(tail[0], tail[1], tail[0] + u[0] * .12 + u[1] * .06, tail[1] + u[1] * .12 - u[0] * .06, stroke_paint(col('#8a1c1c'), .02))
