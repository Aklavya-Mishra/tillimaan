import sys, skia
from engine import *
from poses import P, HIP
names = list(P)
cols = 6
tw, th = 360, 420
surf = skia.Surface(tw*cols, th*((len(names)+cols-1)//cols))
c = surf.getCanvas(); c.clear(skia.ColorWHITE)
font = skia.Font(skia.Typeface('Arial'), 20)
for i,n in enumerate(names):
    ch = Character('p', col('#8a3fa0'), P)
    y = HIP.get(n, 1.3)
    ch.key(0, n, 0, y)
    j = ch.joints(0)
    x0, y0 = (i%cols)*tw, (i//cols)*th
    c.save(); c.translate(x0+tw/2, y0+th-60); c.scale(150,-150)
    c.drawLine(-1.2,0,1.2,0,stroke_paint(col('#000000'),.01))
    draw_figure(c, j, col('#8a3fa0'))
    c.restore()
    c.drawString(n, x0+8, y0+24, font, fill_paint(col('#000000')))
surf.makeImageSnapshot().save('out/gallery.png', skia.kPNG)
