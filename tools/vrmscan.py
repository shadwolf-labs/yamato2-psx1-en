"""Find every picture file (.vrm chunk list) in the extracted DATA files and make contact sheets (4-bit grey view,
labelled FILE:sector #image x,y) to spot Japanese text.  (needs Pillow, no -I)

  python -X utf8 tools/vrmscan.py OUTDIR [DATA00 DATA0V ...]     default: the shared files

A chunk list starts at a sector: u32 total size, then chunks $1B image (u16 x, y, w, h, u32 offset), $1C palette
(u16 id, u16 colours, u32 offset), $16 separator, ending with $FFFF001A (tools/vrm.py). Distinct images only.
"""
import hashlib
import os
import struct
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

SHARED = ["DATA00", "DATA01", "DATA02", "DATA04", "DATA0V", "DATA0Y"]


def lists(d):
    for s in range(len(d) // 2048):
        o = s * 2048
        total, t = struct.unpack_from("<II", d, o)
        if not (16 < total < 0x200000 and t in (0x1B, 0x1C)):
            continue
        i, imgs, ok = o + 4, [], True
        while i < o + total and i < len(d) - 16:
            t = struct.unpack_from("<I", d, i)[0]
            if t == 0x1B:
                x, y, w, h, off = struct.unpack_from("<HHHHI", d, i + 4)
                if not (x < 1024 and y < 512 and 0 < w <= 1024 and 0 < h <= 512 and off < total):
                    ok = False
                    break
                imgs.append((x, y, w, h, o + off))
                i += 16
            elif t == 0x1C:
                i += 12
            elif t == 0x16:
                i += 4
            else:
                break
        if ok and imgs:
            yield s, imgs


def main():
    out = sys.argv[1]
    files = sys.argv[2:] or SHARED
    os.makedirs(out, exist_ok=True)
    seen, thumbs = set(), []
    for f in files:
        p = None
        for n in (1, 2, 3):
            q = os.path.join(paths.discdir(n), "D", f + ".DAT")
            if os.path.exists(q):
                p = q
                break
        d = open(p, "rb").read()
        for s, imgs in lists(d):
            for k, (x, y, w, h, off) in enumerate(imgs):
                px = d[off:off + w * h * 2]
                if len(px) < w * h * 2:
                    continue
                key = hashlib.sha1(px).hexdigest()
                if key in seen:
                    continue
                seen.add(key)
                im = Image.new("L", (w * 4, h))
                im.putdata([((px[i // 2] >> ((i & 1) * 4)) & 15) * 17 for i in range(w * h * 4)])
                im.thumbnail((256, 128))
                thumbs.append(("%s:%d #%d %d,%d %dx%d" % (f, s, k, x, y, w, h), im))
    per = 24
    for n in range(0, len(thumbs), per):
        sheet = Image.new("L", (4 * 260, 6 * 142), 40)
        dr = ImageDraw.Draw(sheet)
        for i, (label, im) in enumerate(thumbs[n:n + per]):
            cx, cy = (i % 4) * 260, (i // 4) * 142
            sheet.paste(im, (cx + 2, cy + 12))
            dr.text((cx + 2, cy), label, fill=255)
        sheet.save(os.path.join(out, "sheet%03d.png" % (n // per)))
    print(len(thumbs), "images,", (len(thumbs) + per - 1) // per, "sheets in", out)


if __name__ == "__main__":
    main()
