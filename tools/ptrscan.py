"""For each DATA00 message (work/script_ja.txt): find u32 pointers to it of the form base + value = message, with base
sector-aligned and the pointer inside [base, message + 256 KB). Prints a summary; used by tools/menutext.py."""
import struct
import os
import sys
import collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ALIGN = 4          # pointer tables are relative to block starts (4-aligned), not only sectors


def scan(d, offs, span=0x60000):
    a = np.frombuffer(d[:len(d) // 4 * 4], dtype="<u4")
    out = {}
    for off in offs:
        lo, hi = max(0, off - span) // 4, min(len(a), (off + span) // 4)
        w = a[lo:hi].astype(np.int64)
        pos = np.arange(lo, hi, dtype=np.int64) * 4
        base = off - w
        ok = (w > 0) & (w < span) & (base % ALIGN == 0) & (base <= pos)
        out[off] = [(int(p), int(b)) for p, b in zip(pos[ok], base[ok])]
    return out


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    import paths
    d = open(os.path.join(paths.discdir(1), "D", "DATA00.DAT"), "rb").read()
    L = [(int(o, 16), t) for f, o, t in (l.rstrip("\n").split("\t", 2) for l in
         open(os.path.join(HERE, "..", "work", "script_ja.txt"), encoding="utf8")) if f.startswith("DATA00")]
    r = scan(d, [o for o, _ in L])
    c = collections.Counter(min(len(v), 3) for v in r.values())
    print(c)
    for o, t in L:
        if not r[o]:
            print("none", hex(o), t[:20])


def confirmed(r, near=(4, 8, 12, 16)):
    """keep candidates whose base also points to another message from a neighbouring word (pointer tables)"""
    bypos = {}
    for off, c in r.items():
        for p, b in c:
            bypos.setdefault((p, b), off)
    out = {}
    for off, c in r.items():
        out[off] = [(p, b) for p, b in c if any((p + k, b) in bypos and bypos[(p + k, b)] != off
                                                 for k in near + tuple(-x for x in near))]
    return out


def tables(r, minrun=3):
    """pointers that are part of a table: >= minrun consecutive words with one base pointing at different messages
    in ascending order (or 2 words when the base is sector-aligned). -> {message: [(pos, base)]}"""
    bybase = {}
    for off, c in r.items():
        for p, b in c:
            bybase.setdefault(b, {})[p] = off
    out = {off: [] for off in r}
    for b, m in bybase.items():
        for p in sorted(m):
            if p - 4 in m:
                continue                       # not a run start
            run = [p]
            while run[-1] + 4 in m and m[run[-1] + 4] > m[run[-1]]:
                run.append(run[-1] + 4)
            if len(run) >= minrun or (len(run) >= 2 and b % 2048 == 0):
                for q in run:
                    out[m[q]].append((q, b))
    return out


def tables2(r, minrun=2):
    """Like tables(), but each table word belongs to one table only: the base giving the longest run through it
    (evenly spaced tables and messages make shifted false runs one entry shorter). Ties: the sector-aligned base,
    else the one nearest below the word. -> {message: [(pos, base)]}"""
    bybase = {}
    for off, c in r.items():
        for p, b in c:
            bybase.setdefault(b, {})[p] = off
    runs = []
    for b, m in bybase.items():
        for p in sorted(m):
            if p - 4 in m and m[p - 4] < m[p]:
                continue
            run = [p]
            while run[-1] + 4 in m and m[run[-1] + 4] > m[run[-1]]:
                run.append(run[-1] + 4)
            runs.append((len(run), b % 2048 == 0, -(run[0] - b), b, run))
    runs.sort(reverse=True)
    taken = set()
    out = {off: [] for off in r}
    for n, _, _, b, run in runs:
        if n < minrun or any(q in taken for q in run):
            continue
        taken.update(run)
        for q in run:
            out[bybase[b][q]].append((q, b))
    return out
