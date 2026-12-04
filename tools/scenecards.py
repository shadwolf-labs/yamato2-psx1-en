"""Scene caption cards in English (place/time cards and ship/person introductions shown over scenes).

Each card is drawn from 8-bit picture pixels in the scene's own block (found by tools/capscan2.py +
tools/capsheet2.py -> work/captions.json): one or more 32-byte pieces {.., tpage, clut, s16 x0 y0 x1 y1 (x from
the screen centre), the same x15, u0 v0 u1 v1 ..}. Pixel values: the background is the piece's highest index
(16-22), letters use 1 .. bg-1 as a dark -> light ramp (grey palettes). Here every card's pieces are redrawn:
the English (DejaVu Serif Bold Italic, white, like the original brush italic) is drawn into the same picture
boxes, one line per original line, centred on the screen like the original. Lines that the original cut into
several pieces are drawn across them in order (left to right on screen).

CARDS: [(file, [piece indices of line 1], [piece indices of line 2] ...), English lines]
  build(name, data) -> data          python -X utf8 tools/scenecards.py   (preview captures/cards_en.png)
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths

FONT = os.path.join(HERE, "fonts", "DejaVuSerif-BoldItalic.ttf")

# work/captions.json indices (see captures/capgroups.png); one entry per card, lines top to bottom
CARDS = [
    ("1:DATA0A.DAT", [[32], [33]], ["Next Day", "EDF Science Lab"], {32: [0, 148, 60, 168], 33: [62, 148, 184, 168]}),
    ("1:DATA0A.DAT", [[34, 35]], ["Underground: Old EDF Command HQ"]),
    ("1:DATA0E.DAT", [[43, 44, 45], [41, 46, 47, 42]],
     ["Flagship: Fast Carrier", "\"Eureka\", Solar Strike Fleet"]),
    ("1:DATA0E.DAT", [[40]], ["White Comet Empire"]),
    ("1:DATA0I.DAT", [[86], [87]], ["Flagship: Large Missile Ship", "\"Lubelk III\""]),
    ("1:DATA0L.DAT", [[99, 100, 101, 102, 103], [104]],
     ["Comet Empire: Minister of Propaganda", "Lazeller"]),
    ("2:DATA0M.DAT", [[110]], ["\"Dessler's Ship\""]),
    ("2:DATA0N.DAT", [[112, 113], [114]], ["Comet Empire Fleet Commander", "Mil"]),
    ("2:DATA0N.DAT", [[119, 120], [118, 117]], ["Comet Empire Assault Division", "General Zabaibal"]),
    ("2:DATA0Q.DAT", [[129], [128]], ["EDF Main Battleship Class", "Battleship \"Satsuma\""]),
    ("2:DATA0R.DAT", [[130], [131]], ["EDF Battle Carrier Class", "\"Matsushima\""]),
    ("2:DATA0S.DAT", [[132], [133]], ["Flagship: Fire Battleship", "\"Medalusa\""]),
    ("2:DATA0T.DAT", [[135]], ["Jupiter Sphere: Ganymede Base"]),
    ("2:DATA0T.DAT", [[136], [137, 138, 139, 140]], ["In the base", "Ship Repair Dock, Hangar 2"]),
]


def pieces():
    return json.load(open(os.path.join(paths.ROOT, "work", "captions.json")))


def geom(e):
    px, py = (e["tpage"] & 15) * 64, ((e["tpage"] >> 4) & 1) * 256
    u0, v0, u1, v1 = e["uv"]
    w2 = e["iw"] * 2
    return e["img"] + (py - e["iy"] + v0) * w2 + (px - e["ix"]) * 2 + u0, w2, u1 - u0, v1 - v0


def bg_of(d, e):
    o, w2, w, h = geom(e)
    return max(d[o + y * w2 + x] for y in range(h) for x in range(w))


def render(text, w, h, size=None):
    """English line -> w x h coverage image, centred; size: font size (default: as large as fits, max 13)"""
    from PIL import Image, ImageDraw, ImageFont
    for sz in ([size] if size else range(min(13, h - 2), 7, -1)):
        f = ImageFont.truetype(FONT, sz)
        l, t, r, b = f.getbbox(text)
        if size or (r - l + 4 <= w and b - t <= h - 2):
            break
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).text(((w - (r - l)) // 2 - l, (h - (b - t)) // 2 - t), text, font=f, fill=255)
    return im, sz


def fit(text, w, h):
    from PIL import ImageFont
    for sz in range(min(13, h - 2), 7, -1):
        l, t, r, b = ImageFont.truetype(FONT, sz).getbbox(text)
        if r - l + 4 <= w and b - t <= h - 2:
            return sz
    return 8


def build(name, d0, report=False):
    P = pieces()
    d = bytearray(d0)
    for card in CARDS:
        fname, lines, english = card[:3]
        if fname != name:
            continue
        P = regrow(P, d, card[3] if len(card) > 3 else {})
        spans = []
        for idx in lines:
            es = sorted((P[k] for k in idx), key=lambda e: e["box"][0])
            spans.append((es, min(e["box"][0] for e in es), max(e["box"][2] for e in es),
                          max(e["box"][3] - e["box"][1] for e in es)))
        card_size = min(fit(t, x1 - x0, h) for (es, x0, x1, h), t in zip(spans, english))   # one size per card
        for (es, x0, x1, h), text in zip(spans, english):
            im, size = render(text, x1 - x0, h, card_size)
            for e in es:
                o, w2, w, hh = geom(e)
                bg = bg_of(d0, e)
                sx = e["box"][0] - x0
                for y in range(hh):
                    for x in range(w):
                        a = im.getpixel((sx + x, y)) if sx + x < im.width and y < im.height else 0
                        d[o + y * w2 + x] = bg if a < 30 else max(1, min(bg - 1, a * (bg - 1) // 255))
            if report:
                print(name, idx, size, text)
    return bytes(d)


def regrow(P, d, wider):
    """WIDER: {piece: new uv} - a piece whose box is too narrow for its English is widened into its strip's
    background (the strip row it is cut from must be free there; the screen box is re-centred to match)"""
    if not wider:
        return P
    P = [dict(e) for e in P]
    for k, uv in wider.items():
        e = P[k]
        u0, v0, u1, v1 = uv
        w = u1 - u0
        e["uv"] = uv
        e["box"] = [-(w // 2), e["box"][1], w - w // 2, e["box"][3]]
        o = e["off"]
        struct.pack_into("<8h", d, o + 8, *e["box"], *(c * 15 for c in e["box"]))
        d[o + 24:o + 30] = bytes([u0, v0, u1, v1, u1 - 1, v1 - 1])
    return P


def files():
    return sorted({c[0] for c in CARDS})


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    P = pieces()
    tiles = []
    for name in files():
        disc, f = name.split(":")
        d0 = open(os.path.join(paths.discdir(int(disc)), "D", f), "rb").read()
        d = build(name, d0, report=True)
        for card in CARDS:
            fname, lines, english = card[:3]
            if fname != name:
                continue
            P = regrow(pieces(), bytearray(d0), card[3] if len(card) > 3 else {})
            ks = [k for ln in lines for k in ln]
            top = min(P[k]["box"][1] for k in ks)
            cv = Image.new("L", (320, 60), 40)
            for k in ks:
                e = P[k]
                o, w2, w, hh = geom(e)
                bg = bg_of(d0, e)
                for y in range(hh):
                    for x in range(w):
                        v = d[o + y * w2 + x]
                        cv.putpixel((160 + e["box"][0] + x, e["box"][1] - top + y), 0 if v == bg else v * 255 // bg)
            tiles.append(cv)
    sh = Image.new("L", (2 * 330, (len(tiles) + 1) // 2 * 64), 20)
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % 2) * 330, (i // 2) * 64))
    sh.resize((sh.width * 2, sh.height * 2)).save(os.path.join(paths.ROOT, "captures", "cards_en.png"))
