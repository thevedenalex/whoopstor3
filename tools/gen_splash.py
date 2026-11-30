#!/usr/bin/env python3
"""Generate src/splash.c + src/splash.h from a monochrome logo (tools/VDN_logo.png): a 1-bit,
row-major bitmap (bit set = foreground), packed MSB first, rows padded to whole bytes.
The logo is fitted to the full 160 px width of the panel; the height follows its aspect.
Run from the repository root:  python3 tools/gen_splash.py"""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tools", "VDN_logo.png")
W = 160                      # the panel width: the logo always spans it


def main():
    im = Image.open(SRC).convert("L")
    h = round(im.height * W / im.width)
    im = im.resize((W, h), Image.LANCZOS)
    px = im.load()
    stride = (W + 7) // 8
    rows = []
    for y in range(h):
        row = bytearray(stride)
        for x in range(W):
            if px[x, y] > 127:                        # bright pixel -> set bit
                row[x >> 3] |= 0x80 >> (x & 7)
        rows.append(row)

    def cname(path):
        return os.path.relpath(path, ROOT).replace(os.sep, "/")

    with open(os.path.join(ROOT, "src", "splash.h"), "w") as f:
        f.write("/* GENERATED from %s by %s - do not edit. */\n" % (cname(SRC), cname(__file__)))
        f.write("#ifndef SPLASH_IMG_H\n#define SPLASH_IMG_H\n#include \"compat.h\"\n\n")
        f.write("#define SPLASH_W   %d\n#define SPLASH_H   %d\n#define SPLASH_Y   %d   /* centred vertically on the 80 px panel */\n\n"
                % (W, h, (80 - h) // 2))
        f.write("extern const CODE uint8_t SPLASH_BITS[];   /* row-major, MSB first, row stride %d bytes */\n\n" % stride)
        f.write("#endif\n")

    with open(os.path.join(ROOT, "src", "splash.c"), "w") as f:
        f.write("/* GENERATED from %s by %s - do not edit. */\n" % (cname(SRC), cname(__file__)))
        f.write("#include \"splash.h\"\n\n")
        f.write("const CODE uint8_t SPLASH_BITS[%d] = {\n" % (stride * h))
        for r in rows:
            f.write("    " + ", ".join("0x%02X" % b for b in r) + ",\n")
        f.write("};\n")
    print("wrote src/splash.h + src/splash.c (%d x %d, %d bytes)" % (W, h, stride * h))


main()
