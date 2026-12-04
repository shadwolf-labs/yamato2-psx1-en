"""Experiment (test discs): replace DATA00 menu/battle messages in place with English of the SAME record count,
to see how the game lays them out (record x kept or re-laid?). YM_UITEST="JA=EN;JA=EN" (EN letters only).
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import enfont


def build(d0):
    spec = os.environ.get("YM_UITEST")
    if not spec:
        return d0
    d = bytearray(d0)
    L = [l.rstrip("\n").split("\t", 2) for l in open(os.path.join(HERE, "..", "work", "script_ja.txt"),
                                                      encoding="utf8") if l.startswith("DATA00")]
    E = json.load(open(enfont.JSON, encoding="utf8"))["letters"]
    for pair in spec.split(";"):
        ja, en = pair.split("=")
        n = 0
        for _, off, t in L:
            if t != ja:
                continue
            o = int(off, 16)
            assert len(en) == len(ja), (ja, en)
            x = 0
            for k, c in enumerate(en):
                r = o + 12 * k
                fl, code = struct.unpack_from("<Hh", d, r)
                struct.pack_into("<hh", d, r + 2, E[c]["glyph"] * 18, x)
                x += E[c]["width"] + enfont.GAP
            n += 1
        print("uitest", ja, "->", en, n, "copies")
    return bytes(d)
