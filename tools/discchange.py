"""Disc-change screen messages in English (NOTES.md "Pictures with Japanese text").

DATA00 sectors 8962 + 97*k (k = 0..8; 0-2 ask for disc 1, 3-5 disc 2, 6-8 disc 3) each hold a 4-bit strip image
at video memory (320,260), 62x240 halfwords = 248 px wide, palette $3D41 (chunk id $341 in the file). Rows (v):
   7-29 glow "ディスクが入っていません。"   32-46 the same, sharp      48-78 the sharp rows sliced (animation)
  81-94 "DISC nを入れて下さい。" (spaced)  97-110 the same, compact  (drawn: v80-96 as the prompt, v96-112 cut into
        pieces for the shine sweep)
 113-136 glow "ディスクが違います。"       140-154 sharp             156-186 sliced
 188-244 small logo (not changed here); "DISC CHANGE" (English already) at x 148-244, v 112-124 is kept.
Sliced rows: sharp row r -> r + 16 + 4 * chunk (chunks: rows 0-1, 2-5, 6-9, 10-13, 14).

  build(data00) -> data00 with the nine strips redrawn          python tools/discchange.py OUT.png (preview)
"""
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SECTORS = [8962 + 97 * k for k in range(9)]
FONT = os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf")
W = 200            # text area width (the DISC CHANGE label starts at x 148 in rows 112-124 only)
SETS = [("No disc inserted.", 7, 30, 32, 47, 48), ("Wrong disc.", 113, 137, 140, 155, 156)]
SWEEP = [(60, 78, 12), (72, 90, 16), (88, 105, 16), (104, 120, 12), (116, 133, 16), (132, 149, 12), (144, 162, 16),
         (160, 176, 8)]        # (u, screen x, width) of the sweep pieces (captured on the disc 2 screen)
SLICE = [(0, 2, 16), (2, 6, 20), (6, 10, 24), (10, 14, 28), (14, 15, 32)]


def strip(d, sec):
    o = sec * 2048
    total = struct.unpack_from("<I", d, o)[0]
    i, img, pal = o + 4, None, None
    while i < o + total:
        t = struct.unpack_from("<I", d, i)[0]
        if t == 0x1B:
            x, y, w, h, off = struct.unpack_from("<HHHHI", d, i + 4)
            if (x, y, w, h) == (320, 260, 62, 240):
                img = o + off
            i += 16
        elif t == 0x1C:
            cid, n, off = struct.unpack_from("<HHI", d, i + 4)
            if cid <= 0x341 < cid + n // 16:
                pal = [struct.unpack_from("<H", d, o + off + 2 * ((0x341 - cid) * 16 + k))[0] for k in range(16)]
            i += 12
        elif t == 0x16:
            i += 4
        else:
            break
    return img, pal


def lum(c):
    return ((c & 31) + (c >> 5 & 31) + (c >> 10 & 31)) if c else -1


def get(d, img, x, v):
    b = d[img + (v - 4) * 124 + x // 2]
    return (b >> ((x & 1) * 4)) & 15


def put(d, img, x, v, n):
    o = img + (v - 4) * 124 + x // 2
    d[o] = (d[o] & (0xF0 if x & 1 == 0 else 0x0F)) | (n << ((x & 1) * 4))


def render(text, h, spaced=False, maxw=W - 6):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    for size in range(14, 7, -1):
        f = ImageFont.truetype(FONT, size)
        l, t, r, b = f.getbbox(text)
        extra = 1 if spaced else 0
        width = (r - l) + extra * len(text)
        if b - t <= h - 2 and width <= maxw:
            break
    m = Image.new("L", (W, h), 0)
    dr = ImageDraw.Draw(m)
    x = 4
    for c in text:
        dr.text((x - l, (h - (b - t)) // 2 - t), c, font=f, fill=255)
        x += f.getlength(c) + extra
    return m


def build(d0):
    from PIL import ImageFilter
    d = bytearray(d0)
    for k, sec in enumerate(SECTORS):
        img, pal = strip(d, sec)
        n = k // 3 + 1
        light = max(range(16), key=lambda i: lum(pal[i]))
        dark = min((i for i in range(16) if pal[i]), key=lambda i: lum(pal[i]))
        ramp = sorted((i for i in range(16) if pal[i]), key=lambda i: lum(pal[i]))

        for v in range(4, 188):                                # clear everything above the logo, except the
            for x in range(248):                               # "DISC CHANGE" label
                if not (x >= 144 and 110 <= v <= 126):
                    put(d, img, x, v, 15)

        def draw(mask, v0, glow=False):
            ring = mask.filter(ImageFilter.MaxFilter(3))
            soft = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
            for y in range(mask.height):
                for x in range(W):
                    if x >= 144 and 110 <= v0 + y <= 126:
                        continue
                    if glow:
                        a = soft.getpixel((x, y))
                        idx = ramp[min(len(ramp) - 1, a * len(ramp) // 200)] if a > 25 else 15
                    else:
                        idx = light if mask.getpixel((x, y)) >= 110 else (dark if ring.getpixel((x, y)) >= 110 else 15)
                    put(d, img, x, v0 + y, idx)

        for text, g0, g1, s0, s1, c0 in SETS:
            sharp = render(text, s1 - s0)
            draw(sharp, s0)
            from PIL import Image
            g = Image.new("L", (W, g1 - g0), 0)
            g.paste(sharp, (0, (g1 - g0 - sharp.height) // 2))
            draw(g, g0, glow=True)
            for y in range(c0, c0 + 31):                       # clear the sliced area, then copy the chunks
                for x in range(W):
                    put(d, img, x, y, 15)
            for r0, r1, shift in SLICE:
                for r in range(r0, r1):
                    for x in range(W):
                        put(d, img, x, s0 + r + shift, get(d, img, x, s0 + r))
        prompt = "Please insert DISC %d." % n
        draw(render(prompt, 14, spaced=True, maxw=162), 81)     # the prompt piece is uv 4-172 wide
        # The shine sweep is cut from the compact row (v96-112) in pieces, each drawn where a Japanese character
        # of the prompt (v80-96, drawn at screen x = 14 + u - 4) stood: fill each piece with the part of the
        # English prompt it covers on screen, so the sweep lines up with our letters.
        for u0, x0, w in SWEEP:
            for u in range(u0, u0 + w):
                us = x0 + (u - u0) - 10
                for r in range(16):
                    put(d, img, u, 96 + r, get(d, img, us, 80 + r) if 0 <= us < 248 else 15)
    return bytes(d)


if __name__ == "__main__":
    import sys
    from PIL import Image
    import paths
    d = build(open(os.path.join(paths.discdir(1), "D", "DATA00.DAT"), "rb").read())
    img, pal = strip(d, SECTORS[0])
    im = Image.new("RGB", (248, 240))
    for v in range(4, 244):
        for x in range(248):
            c = pal[get(d, img, x, v)]
            im.putpixel((x, v - 4), (0, 0, 80) if not c else ((c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8))
    im.resize((496, 480), Image.NEAREST).save(sys.argv[1])
