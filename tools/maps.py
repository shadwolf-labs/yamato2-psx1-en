"""Space-map area names in English (the battle's SPACE MAP screen, Comms > Star Map).

Each battle area has a map picture: DATA00, a picture list every 17 sectors from $10CC000 (21 maps, same order
as the area list in the menu text), one 4-bit 64x256-halfword image (offset 84 in the list). Its label bar
(rows ~168-187) says TITLE on the left and the area name on the right, drawn in index 13 on the transparent
background 15 above the bar (rows < 184) and in index 14 with outline 10 over the bar (rows 184-186).
The name is cleared (bar rows restored from a column left of the name) and the English drawn right-aligned
to the same right edge.

  build(data00) -> data00            python tools/maps.py OUT.png (preview)
"""
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf")
FIRST, STEP, COUNT = 0x10CC000, 0x8800, 21
NAMES = ["Earth Sphere", "Earth-Mars Defense", "Asteroid Belt", "Outer Solar System",
         "Procyon Sector", "Pollux Sector", "Castor Sector", "Great Space Current", "The Sargasso",
         "Space Current Exit", "Aldebaran Sector", "Taurus Straits", "Hyades Lighthouses",
         "Telezart Sector", "Kuiper Belt", "Near Planet 11", "Neptune-Uranus", "Saturn: Phoebe Orbit",
         "Saturn Defense Line", "Near Ganymede", "Earth: City Empire"]
X0, X1, Y0, BAR, Y1 = 100, 232, 166, 184, 188     # name area; bar rows BAR..Y1-1


def build(d0, report=False):
    from PIL import Image, ImageDraw, ImageFont
    d = bytearray(d0)
    for k in range(COUNT):
        lst = FIRST + STEP * k
        assert struct.unpack_from("<IHHHH", d, lst + 16) == (0x1B, 0, 0, 64, 256), hex(lst)
        img = lst + struct.unpack_from("<I", d, lst + 28)[0]

        def g(x, y):
            return (d[img + y * 128 + x // 2] >> ((x & 1) * 4)) & 15

        def p(x, y, v):
            o = img + y * 128 + x // 2
            d[o] = (d[o] & (0xF0 if x & 1 == 0 else 0x0F)) | (v << ((x & 1) * 4))
        right = max(x for x in range(X0, X1) for y in range(Y0, BAR) if g(x, y) != 15) + 1
        bar = [g(X0 - 2, y) for y in range(BAR, Y1)]
        for y in range(Y0, Y1):
            for x in range(X0, X1):
                p(x, y, 15 if y < BAR else bar[y - BAR])
        for size in range(11, 7, -1):
            f = ImageFont.truetype(FONT, size)
            l, t, r, b = f.getbbox(NAMES[k])
            if r - l + 2 <= right - X0:
                break
        m = Image.new("L", (X1 - X0, Y1 - Y0), 0)
        top = f.getbbox("H")[1]
        ImageDraw.Draw(m).text((right - X0 - (r - l) - 1 - l, (BAR + 2 - Y0) - (f.getbbox("H")[3] - top) - top),
                               NAMES[k], font=f, fill=255)
        ring = m.copy()
        from PIL import ImageFilter
        ring = m.filter(ImageFilter.MaxFilter(3))
        for y in range(Y1 - Y0):
            for x in range(X1 - X0):
                on = m.getpixel((x, y)) >= 110
                yy = Y0 + y
                if on:
                    p(X0 + x, yy, 13 if yy < BAR else 14)
                elif yy >= BAR and ring.getpixel((x, y)) >= 110:
                    p(X0 + x, yy, 10)
        if report:
            print(k, hex(lst), size, NAMES[k])
    return bytes(d)


if __name__ == "__main__":
    import sys
    from PIL import Image
    sys.path.insert(0, HERE)
    import paths
    d = build(open(os.path.join(paths.discdir(1), "D", "DATA00.DAT"), "rb").read(), report=True)
    sh = Image.new("L", (160, COUNT * 22), 40)
    for k in range(COUNT):
        lst = FIRST + STEP * k
        img = lst + struct.unpack_from("<I", d, lst + 28)[0]
        for y in range(166, 188):
            for x in range(80, 240):
                sh.putpixel((x - 80, k * 22 + y - 166), ((d[img + y * 128 + x // 2] >> ((x & 1) * 4)) & 15) * 17)
    sh.resize((640, COUNT * 88), Image.NEAREST).save(sys.argv[1])
