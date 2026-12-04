"""Walk the game's heap (InitHeap($80010000, ...): blocks {u32 next, u32 prev, u32 flags|size/4}) in a RAM dump
and print the highest address in use.   python -X utf8 -I tools/heappeak.py DUMP.ram [...]"""
import struct
import sys

LIMIT = 0x800EA000      # our code block starts here (tools/progpatch.py BASE)


def walk(r):
    w = lambda a: struct.unpack_from("<I", r, a & 0x1FFFFF)[0]
    cur, top, used, free = 0x80010000, 0, 0, 0
    for _ in range(5000):
        nx, fl = w(cur), w(cur + 8)
        if not (0x80010000 < nx <= 0x80100000) or nx <= cur:
            return cur, used, free
        size = nx - cur
        if fl & 0x80000000:
            used += size
            top = nx
        else:
            free += size
        cur = nx
    return cur, used, free


for p in sys.argv[1:]:
    end, used, free = walk(open(p, "rb").read())
    print("%s: heap end marker %08x, in use %d KB, free holes %d KB, room left below our block %d KB"
          % (p, end, used // 1024, free // 1024, (LIMIT - end) // 1024))
