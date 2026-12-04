"""Menu / battle / system texts in English (DATA00), two letters per character slot.

Why two letters per slot: the game lays most of these labels out itself, one 12-px slot per record (checked on
test_u1: "Nav" came out as "N a v"), and other screens place records at fixed x (Yes / No, numbers drawn into
gaps). So each English record shows a picture of a letter PAIR (tools/pairfont.py) in a font cell English never
needs (the Japanese kana/kanji among glyphs 0-768, the same in all 22 chapter fonts; DATA03 keeps its size).

Where the texts are: tables of u32 offsets (from a base) followed by a 0 word and the messages
(tools/msgtables.py: 288 tables cover every DATA00 message, including ~900 the text scan never saw). Each table's
messages are rewritten together: English messages are packed into the space the old ones used plus the zero
tail of the file they are in (files: entries in DATA00's master table, or referenced by several battle files),
and the table entries are updated. Files never change size.

Layout of one message: each Japanese line (records with one y) is split into segments (runs 12 px apart); the
English line is split the same way ("|" in the English separates segments; else words are shared out), and each
segment's pairs start at the old segment's x, 12 px apart. Flags of each line's first record are kept.

English: script/data00_en.json {Japanese text (lines joined with "/"): English}.

  build_all({"DATA00": .., "DATA02": ..}) -> ({name: data}, cells {pair: glyph})   patch_fonts(data03, cells)
  python -X utf8 tools/menutext.py                       report (fit problems, untranslated)
"""
import json
import os
import pickle
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import enfont
import fonts
import msgtables
import paths
import pairfont

EN = os.path.join(HERE, "..", "script", "data00_en.json")
CACHE = os.path.join(paths.ROOT, "work", "msgtables_cache.pkl")
NL, TAB = chr(10), chr(9)
EMPTY = bytes([0xFF, 0xFF, 0, 0])


def free_cells():
    used = set(range(0, 21)) | set(enfont.letters().values()) | set(range(198, 252)) | set(enfont.FREE)
    top = min(fonts.count(k) for k in range(len(fonts.SECTORS)))
    junk = set(range(21, top, 22))
    # + the chapter kanji cells from 769 that every chapter font has: only Japanese dialogue used them, and all
    # dialogue is English now (shared files never use them, tools/fonts.py)
    return [g for g in range(top) if g not in used and g not in junk]


def charmap():
    return json.load(open(os.path.join(HERE, "..", "script", "chars.json"), encoding="utf8"))


def records(d, o):
    out = []
    while True:
        fl, code, x, y = struct.unpack_from("<HhhH", d, o)
        if fl == 0xFFFF:
            return out
        out.append((fl, code, x, y))
        o += 12


def lines_of(recs):
    """records -> [(y, flags of first record, [(x0, n) segments])]"""
    out = []
    for fl, code, x, y in recs:
        if not out or out[-1][0] != y:
            out.append([y, fl, []])
        segs = out[-1][2]
        # one blank slot or less between runs is a space inside the text (加藤 三郎, ムービー １): same part
        if segs and segs[-1][0] + 12 * segs[-1][1] <= x <= segs[-1][0] + 12 * segs[-1][1] + 12:
            segs[-1][1] += 1
        else:
            segs.append([x, 1])
    return out


def japanese(recs, tab):
    s, prev = "", None
    for fl, code, x, y in recs:
        if prev is not None and y != prev:
            s += "/"
        prev = y
        g = code // 18
        s += tab.get(fonts.key(0, g), "?") if 0 <= g < fonts.COMMON else "?"
    return s


def split_segments(line, n):
    if n == 1:
        return [line]
    if "|" in line:
        parts = line.split("|")
        assert len(parts) == n, (line, n)
        return parts
    w = line.split()
    if len(w) < n:
        w += [""] * (n - len(w))
    k = len(w) // n
    return [" ".join(w[i * k:(i + 1) * k] if i < n - 1 else w[i * k:]) for i in range(n)]


def encode(recs, english, cells, problems, label):
    """English -> [(flags, letter pair, x, y)] laid out like the Japanese records"""
    lines = lines_of(recs)
    out = []
    el = english.split("/") if english else [""]
    if len(el) != len(lines):
        problems.append("%s: %d lines in English, %d in Japanese" % (label, len(el), len(lines)))
        el = (el + [""] * len(lines))[:len(lines)]
    for (y, fl, segs), text in zip(lines, el):
        first = True
        for (x0, n), part in zip(segs, split_segments(text, len(segs))):
            ps = pairfont.pairs_of(part) if part else []
            room = None
            nxt = [s for s in segs if s[0] > x0]
            if nxt:
                room = (min(s[0] for s in nxt) - x0) // 12
            if room is not None and len(ps) > room:
                problems.append("%s: %r needs %d slots, %d before the next part" % (label, part, len(ps), room))
            if room is not None:
                ps = ps[:room]
            for k, p in enumerate(ps):
                cells[p] = None
                out.append((fl if first else 0, p, x0 + 12 * k, y))
                first = False
    return out


def regions(d):
    E = {}
    for o in range(0, len(d) - 8, 4):
        f, s, c = struct.unpack_from("<IHH", d, o)
        if f == 0 and 0 < c <= 400 and 0 < s and s + c <= len(d) // 2048:
            E.setdefault((s, c), set()).add(o)
    return [(s * 2048, (s + c) * 2048) for (s, c), where in E.items() if min(where) < 0x2000 or len(where) >= 5]


def analyse(name, d):
    """-> (tables, file regions) for a shared file, cached in work/"""
    cache = CACHE.replace(".pkl", "_%s.pkl" % name)
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    L = [int(o, 16) for f, o, t in (l.rstrip(NL).split(TAB, 2) for l in
         open(os.path.join(paths.ROOT, "work", "script_ja.txt"), encoding="utf8")) if f == name + ".DAT"]
    T = msgtables.find(d, set(L) | msgtables.seeds(d))   # seeds: messages the text scan missed
    if name == "DATA00":
        R = regions(d)
    else:   # no file table known: a table's messages and the zero bytes after them up to their sector's end
        R = []
        for t in T:
            lo = min(t["pos"], t["base"])
            hi = max(msgtables.msg_end(d, x) for x in t["targets"])
            R.append((lo - lo % 2048, (hi + 2047) // 2048 * 2048))
    res = (T, R)
    pickle.dump(res, open(cache, "wb"))
    return res


FILES = ("DATA00", "DATA02")


def plan_file(d, T, R, tab, en, cells, problems, missing):
    groups = {}
    for t in T:
        cand = [(b - a, a, b) for a, b in R if a <= t["pos"] < b and a <= t["base"] and
                all(a <= x < b for x in t["targets"])]
        if not cand:
            problems.append("table at %x: no file region" % t["pos"])
            continue
        _, a, b = min(cand)
        groups.setdefault((a, b), []).append(t)
    plan = []
    for (a, b), ts in sorted(groups.items()):
        refs = {}                                  # message -> [(table pos + 4 * i, base)]
        for t in ts:
            for i, x in enumerate(t["targets"]):
                refs.setdefault(x, []).append((t["pos"] + 4 * i, t["base"]))
        old = {m: (m, msgtables.msg_end(d, m)) for m in refs}
        new = {}
        for m in refs:
            recs = records(d, m)
            ja = japanese(recs, tab)
            if not recs:
                new[m] = EMPTY
                continue
            e = en.get(ja)
            if e is None:
                missing[ja] = missing.get(ja, 0) + 1
                new[m] = bytes(d[m:old[m][1]])     # keep the Japanese
                continue
            new[m] = encode(recs, e, cells, problems, ja)
        # free space: the old message areas, then the file's zero tail
        merged = []
        for s, e in sorted(set(old.values())):
            if merged and s <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], e)
            else:
                merged.append([s, e])
        end = b
        while end > a and d[end - 1] == 0:
            end -= 1
        tail = (end + 4 + 3) & ~3
        if tail < b:
            merged.append([tail, b])
        plan.append((a, b, refs, old, new, merged))
    return plan


def write_file(d, plan, cellmap, problems):
    def blob_of(v):
        if isinstance(v, bytes):
            return v                               # untranslated: the Japanese records as they were
        return b"".join(struct.pack("<HhhHBBH", fl, cellmap[p] * 18, x, y, 0, 0, 0x3820)
                        for fl, p, x, y in v) + EMPTY
    for a, b, refs, old, new, merged in plan:
        for s, e in merged:                        # clear the old areas, then place biggest first (first fit)
            d[s:e] = bytes(e - s)
        holes = [list(x) for x in merged]
        for m in sorted(new, key=lambda m: -len(blob_of(new[m]))):
            blob = blob_of(new[m])
            need = len(blob)
            bases = [bb for _, bb in refs[m]]
            spot = None
            for h in holes:
                s = (h[0] + 3) & ~3
                if s + need <= h[1] and all(s >= bb for bb in bases):
                    spot = s
                    h[0] = s + need
                    break
            if spot is None:
                problems.append("no room for %x (%d bytes) in file %x-%x" % (m, need, a, b))
                continue
            d[spot:spot + need] = blob
            for p, bb in refs[m]:
                struct.pack_into("<I", d, p, spot - bb)


def build_all(files, report=False):
    """files {"DATA00": bytes, "DATA02": bytes} -> ({name: bytes}, cellmap)"""
    tab = charmap()
    en = json.load(open(EN, encoding="utf-8"))
    problems, missing, cells = [], {}, {}
    plans, out, ntab = {}, {}, 0
    for name, d0 in files.items():
        T, R = analyse(name, bytes(d0))
        ntab += len(T)
        out[name] = bytearray(d0)
        plans[name] = plan_file(out[name], T, R, tab, en, cells, problems, missing)
    free = free_cells()
    pairs = sorted(cells)
    if len(pairs) > len(free):
        raise SystemExit("%d letter pairs, only %d free font cells" % (len(pairs), len(free)))
    cellmap = {p: free[i] for i, p in enumerate(pairs)}
    json.dump(cellmap, open(os.path.join(paths.ROOT, "work", "cellmap.json"), "w"))   # for tools/glyphcheck.py
    for name in files:
        write_file(out[name], plans[name], cellmap, problems)
    if report:
        for p in problems:
            print("PROBLEM", p)
        for ja, n in sorted(missing.items(), key=lambda x: -x[1]):
            print("UNTRANSLATED", n, ja)
        print(ntab, "tables,", len(cellmap), "letter pairs of", len(free), "free cells,", len(problems),
              "problems,", len(missing), "untranslated texts")
    return {k: bytes(v) for k, v in out.items()}, cellmap


def cell_bytes(px):
    out = bytearray(72)
    for y in range(12):
        for x in range(12):
            v = px[y][x]
            out[y * 6 + x // 2] |= v << ((x & 1) * 4)
    return bytes(out)


def patch_fonts(d3, cellmap):
    d = bytearray(d3)
    for p, g in cellmap.items():
        b = cell_bytes(pairfont.pair(p[0], p[1]))
        for s, n in fonts.SECTORS:
            d[s * 2048 + g * 72:s * 2048 + g * 72 + 72] = b
    return bytes(d)


if __name__ == "__main__":
    build_all({n: open(os.path.join(paths.discdir(1), "D", n + ".DAT"), "rb").read() for n in FILES}, report=True)
