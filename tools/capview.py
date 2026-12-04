"""Contact sheets of work/captions.json pieces, brightness-stretched (palette colours -> grey), for reading by eye.
  python -X utf8 tools/capview.py   -> captures/capv_N.png"""
import json, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths


def piece_image(d, e):
    from PIL import Image
    px, py = (e["tpage"] & 15) * 64, ((e["tpage"] >> 4) & 1) * 256
    u0, v0, u1, v1 = e["uv"]
    w2 = e["iw"] * 2
    bx, by = (px - e["ix"]) * 2 + u0, py - e["iy"] + v0
    cols = None
    if e.get("palchunk"):
        c0, n, poff = e["palchunk"]
        base = poff + ((e["clut"] - 0x3980) - c0) * 32
        cols = [struct.unpack_from("<H", d, base + 2 * k)[0] for k in range(256)]
    vals = []
    for yy in range(v1 - v0):
        for xx in range(u1 - u0):
            v = d[e["img"] + (by + yy) * w2 + bx + xx]
            if cols:
                c = cols[v]
                v = ((c & 31) + (c >> 5 & 31) + (c >> 10 & 31)) * 255 // 93
            vals.append(v)
    lo, hi = min(vals), max(vals)
    im = Image.new("L", (u1 - u0, v1 - v0))
    im.putdata([0 if hi == lo else (v - lo) * 255 // (hi - lo) for v in vals])
    return im


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    C = json.load(open(os.path.join(paths.ROOT, "work", "captions.json")))
    cache = {}
    per = 50
    for s in range(0, len(C), per):
        sh = Image.new("L", (2 * 330, 25 * 34), 40)
        dr = ImageDraw.Draw(sh)
        for i, e in enumerate(C[s:s + per]):
            disc, f = e["name"].split(":")
            p = os.path.join(paths.discdir(int(disc)), "D", f)
            d = cache.setdefault(p, open(p, "rb").read())
            im = piece_image(d, e)
            x, y = (i % 2) * 330, (i // 2) * 34
            sh.paste(im.crop((0, 0, 260, min(30, im.height))), (x + 66, y + 2))
            dr.text((x + 1, y + 4), "%d %s" % (s + i, e["name"][2:8]), fill=255)
            dr.text((x + 1, y + 16), "y%d" % e["box"][1], fill=160)
        sh.resize((sh.width * 2, sh.height * 2)).save(os.path.join(paths.ROOT, "captures", "capv_%d.png" % (s // per)))
