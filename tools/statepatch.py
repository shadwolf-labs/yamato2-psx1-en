"""Test helper: bring a PCSX-Redux save state up to date with a rebuilt disc, so a check from a mid-game state runs
the NEW code. A state holds main memory as it was when saved: our code block (below $80100000), the program's
hook words, the chapter font and the interface pictures are all old. This copies into the state:
  - our code block [BASE, $80100000) and every hooked word of the program (diffed against the original), from
    the built program work/en/discN/SLPS_027.6N,
  - the chapter font (YM font number, default 1 = chapter B) from the built DATA03 at $8001F824,
  - the battle interface sheets into video memory (tools/statevram.py logic).
Only for test states: variables of our code restart from their initial values.

  python -I tools/statepatch.py IN.sstate OUT.sstate [DISC] [FONTNO]
"""
import gzip
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths


def main():
    src, dst = sys.argv[1], sys.argv[2]
    disc = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    fontno = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    s = bytearray(gzip.decompress(open(src, "rb").read()))
    name = "SLPS_027.6%d" % disc
    orig = open(os.path.join(paths.discdir(disc), name), "rb").read()
    new = open(os.path.join(paths.ROOT, "work", "en", "disc%d" % disc, name), "rb").read()
    o_base = struct.unpack_from("<I", orig, 0x18)[0]
    n_base = struct.unpack_from("<I", new, 0x18)[0]
    # find main memory in the state by a stretch of original program code
    probe = orig[0x800 + 0x10000:0x800 + 0x10040]
    i = bytes(s).find(probe)
    assert i > 0, "program code not found in the state"
    ram = i - (o_base + 0x10000 - 0x80000000)

    def put(addr, data):
        a = ram + (addr & 0x1FFFFF)
        s[a:a + len(data)] = data
    put(n_base, new[0x800:0x800 + (o_base - n_base)])          # our block
    n = 0
    for k in range(0, len(orig) - 0x800, 4):                    # hooked words of the program
        a = o_base + k
        w_new = new[0x800 + (a - n_base):0x800 + (a - n_base) + 4]
        if orig[0x800 + k:0x800 + k + 4] != w_new:
            put(a, w_new)
            n += 1
    import fonts
    d3 = open(os.path.join(paths.ROOT, "work", "en", "disc%d" % disc, "DATA03.DAT"), "rb").read() \
        if os.path.exists(os.path.join(paths.ROOT, "work", "en", "disc%d" % disc, "DATA03.DAT")) else None
    if d3:
        fs, fn = fonts.SECTORS[fontno]
        put(0x8001F824, d3[fs * 2048:(fs + fn) * 2048])
    open(dst, "wb").write(gzip.compress(bytes(s)))
    print("block %08x, %d program words, font %s -> %s" % (n_base, n, "yes" if d3 else "no", dst))


if __name__ == "__main__":
    main()
