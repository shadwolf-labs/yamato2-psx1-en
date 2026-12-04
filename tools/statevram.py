"""Test helper: copy a rebuilt picture into a PCSX-Redux save state's video memory (pictures loaded once, before
the state was made, would otherwise stay old). The state is gzip(protobuf); video memory is one 1024x512x2 block,
found by a row of the ORIGINAL picture.

  python -I tools/statevram.py IN.sstate OUT.sstate     (DATA00 sector 33 images #1, #2 -> video memory x 832, 768)
"""
import gzip
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths
import uisheet


def main():
    s = bytearray(gzip.decompress(open(sys.argv[1], "rb").read()))
    orig = open(os.path.join(paths.discdir(1), "D", "DATA00.DAT"), "rb").read()
    new = uisheet.build(orig)
    o = uisheet.OFF
    i = bytes(s).find(orig[o + 128 * 5:o + 128 * 6])
    assert i > 0, "picture not found in the state"
    base = i - (5 * 1024 + 832) * 2
    for off, vx in ((uisheet.OFF, 832), (uisheet.OFF2, 768)):
        for y in range(256):
            s[base + (y * 1024 + vx) * 2:base + (y * 1024 + vx) * 2 + 128] = new[off + 128 * y:off + 128 * (y + 1)]
    open(sys.argv[2], "wb").write(gzip.compress(bytes(s)))
    print("patched", sys.argv[2])


if __name__ == "__main__":
    main()
