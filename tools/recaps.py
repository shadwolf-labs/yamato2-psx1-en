"""Chapter-end recap pages in English (NOTES.md "Pictures with Japanese text").

DATA00 sectors 5154 + 18*k (k = 0..13) are .vrm files holding one full page of brush-lettered Japanese: the same
words the narrator reads (voice bank NA, clips at the sectors in CLIPS, same order). Each page = two 4-bit images
(x 576: 64 halfwords = 256 px, x 640: 18 halfwords = 72 px; 224 rows), palette: 15 transparent, 0 white,
1-13 grey ramp dark -> light. The English (script/voices.json, the NA clip's subtitles joined) is drawn centred in
DejaVu Serif Bold Italic: light letters with a dark edge, as the original.
Because the page now says it in English, those clips get no voice subtitle (tools/voicesubs.py skips RECAP keys).

  build(data00) -> data00 with the 14 pages redrawn          python tools/recaps.py OUT.png   (preview, Pillow)
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SECTORS = [5154 + 18 * k for k in range(14)]
CLIPS = [0, 169, 320, 530, 738, 1019, 1228, 1401, 1629, 1808, 1933, 2102, 2340, 2556]
RECAP = ["NA:%d" % c for c in CLIPS]
FONT = os.path.join(HERE, "fonts", "DejaVuSerif-BoldItalic.ttf")
W, H = 328, 224
# On screen the page shows columns 0-251 then 256-323 (seen in play, test_rc: columns 252-255 are hidden, the
# screen is 320 wide), so the text is laid out on a 320-px screen and mapped onto the page around that gap.
SW, GAP = 320, (252, 4)


def text_of(key):
    v = json.load(open(os.path.join(HERE, "..", "script", "voices.json"), encoding="utf8"))
    return " ".join(t.replace("\n", " ") for _, _, t in v[key])


def images(d, sec):
    o = sec * 2048
    total = struct.unpack_from("<I", d, o)[0]
    i, out = o + 4, []
    while i < o + total:
        t = struct.unpack_from("<I", d, i)[0]
        if t == 0x1B:
            x, y, w, h, off = struct.unpack_from("<HHHHI", d, i + 4)
            out.append((x, w, h, o + off))
            i += 16
        elif t == 0x1C:
            i += 12
        elif t == 0x16:
            i += 4
        else:
            break
    return sorted(out)            # x 576 first, then 640


def page(text):
    """English page -> 328x224 list of palette indices"""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    for size in range(15, 9, -1):
        f = ImageFont.truetype(FONT, size)
        lines, cur = [], ""
        for wd in text.split():
            t = (cur + " " + wd).strip()
            if f.getlength(t) <= SW - 16:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        lines.append(cur)
        step = size + 6
        if len(lines) * step <= H - 30:
            break
    m = Image.new("L", (SW, H), 0)
    dr = ImageDraw.Draw(m)
    y0 = (H - len(lines) * step) // 2
    for k, ln in enumerate(lines):
        dr.text(((SW - f.getlength(ln)) / 2, y0 + k * step), ln, font=f, fill=255)
    edge = m.filter(ImageFilter.MaxFilter(3))
    out = []
    for y in range(H):
        for x in range(W):
            sx = x if x < GAP[0] else x - GAP[1]
            if GAP[0] <= x < GAP[0] + GAP[1] or sx >= SW:
                out.append(15)                           # never shown
                continue
            c, e = m.getpixel((sx, y)), edge.getpixel((sx, y))
            if c >= 140:
                out.append(13 if c >= 220 else 11)     # light letter
            elif c >= 50:
                out.append(7)                            # soft edge
            elif e >= 100:
                out.append(1)                            # dark rim
            else:
                out.append(15)                           # transparent
    return out


def build(d0):
    d = bytearray(d0)
    for sec, key in zip(SECTORS, RECAP):
        px = page(text_of(key))
        col = 0
        for x, w, h, off in images(d, sec):
            for y in range(h):
                for k in range(w * 4):
                    n = px[y * W + col + k]
                    b = off + y * w * 2 + k // 2
                    d[b] = (d[b] & (0xF0 if k & 1 == 0 else 0x0F)) | (n << ((k & 1) * 4))
            col += w * 4
    return bytes(d)


if __name__ == "__main__":
    from PIL import Image
    px = page(text_of(RECAP[int(sys.argv[2]) if len(sys.argv) > 2 else 0]))
    pal = {15: (0, 0, 90), 0: (255, 255, 255), 1: (60, 60, 60), 7: (150, 150, 150), 11: (215, 215, 215), 13: (245, 245, 245)}
    im = Image.new("RGB", (W, H))
    im.putdata([pal.get(n, (128, 0, 0)) for n in px])
    im.resize((W * 2, H * 2), Image.NEAREST).save(sys.argv[1])
