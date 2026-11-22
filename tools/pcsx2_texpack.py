"""Turn a PCSX2 texture replacement pack for the PS2 Aggressive Inline into
an Aggro Royale texture pack.

PCSX2 names each image by a hash of the PS2's texture memory; Aggro Royale
names them by a hash of the Xbox's texture bytes, so no name carries over.
The art is the same on both, though, so each Xbox texture is matched to the
pack image that looks like it: both are shrunk to 8x8 and compared colour
for colour, with the same shape required. The Xbox side comes from a
texture dump: switch on Dump textures (Mods tab) and play the levels you
want covered first.

    py -3 tools/pcsx2_texpack.py <pack.zip or replacements folder>
        <texture_dump folder> <output pack folder> [--decoder ddsdecode.exe]

ddsdecode.exe is the project's ddsdecode target (build/Release).

The pack's images are BC7 DDS with PS2 alpha (opaque is 128). Each matched
one is written as a PNG named for its Xbox texture, alpha doubled, by
ddsdecode (tools/ddsdecode.cpp), which decodes on the GPU.
"""
import argparse
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio  # noqa: E402

SIG = 8            # signatures are SIG x SIG, RGBA
LIMIT = 14.0       # mean difference per channel, out of 255, to call it a match
MARGIN = 1.15      # the best must beat the runner-up by this much
# The best is then compared again at CHECK x CHECK. Busy pictures blur to
# the same grey at 8x8 (the menu font matched a streaky wall); at 32x32 a
# real match stays under ~20 and those come out near 50.
CHECK = 32
CHECK_LIMIT = 25.0


def shrink(w, h, rows, ps2_alpha=False, size=SIG):
    """Box-average an RGBA image to size x size floats; colour is weighted by
    alpha, so what's behind transparent texels doesn't count."""
    out = []
    for sy in range(size):
        y0, y1 = sy * h // size, max(sy * h // size + 1, (sy + 1) * h // size)
        for sx in range(size):
            x0, x1 = sx * w // size, max(sx * w // size + 1, (sx + 1) * w // size)
            r = g = b = a = 0.0
            n = 0
            for y in range(y0, y1):
                row = rows[y]
                for x in range(x0, x1):
                    al = row[x * 4 + 3]
                    if ps2_alpha:
                        al = min(255, al * 2)
                    f = al / 255.0
                    r += row[x * 4] * f
                    g += row[x * 4 + 1] * f
                    b += row[x * 4 + 2] * f
                    a += al
                    n += 1
            out += [r / n, g / n, b / n, a / n]
    return out


def diff(p, q):
    return sum(abs(x - y) for x, y in zip(p, q)) / len(p)


def dds_size(path):
    with open(path, 'rb') as f:
        h = f.read(20)
    return struct.unpack_from('<II', h, 12)[::-1]   # width, height


def find_decoder():
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (os.path.join(here, '..', 'build', 'Release'), here, os.path.join(here, '..')):
        p = os.path.join(d, 'ddsdecode.exe')
        if os.path.isfile(p):
            return p
    return shutil.which('ddsdecode')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('pack')
    ap.add_argument('dump')
    ap.add_argument('out')
    ap.add_argument('--decoder', help='ddsdecode.exe (default: the first found in build/Release, '
                                       'next to this script, or on PATH)')
    args = ap.parse_args()
    decoder = args.decoder or find_decoder()
    if not decoder:
        sys.exit('ddsdecode.exe not found: build the project (it is the ddsdecode target) or pass --decoder')
    decoder = os.path.abspath(decoder)
    work = tempfile.mkdtemp(prefix='pcsx2pack-')
    try:
        if zipfile.is_zipfile(args.pack):
            src = os.path.join(work, 'src')
            os.makedirs(src)
            with zipfile.ZipFile(args.pack) as z:
                for name in z.namelist():
                    base = os.path.basename(name)
                    if base.lower().endswith('.dds'):
                        with z.open(name) as a, open(os.path.join(src, base), 'wb') as b:
                            shutil.copyfileobj(a, b)
        else:
            src = args.pack
        ps2 = []
        names = sorted(n for n in os.listdir(src) if n.lower().endswith('.dds') and '-r' not in n)
        print('%d PCSX2 images; reading their 8x8 mips...' % len(names))
        thumb = os.path.join(work, 'thumb.png')
        for i, n in enumerate(names):
            path = os.path.join(src, n)
            if subprocess.run([decoder, path, thumb, str(SIG)], capture_output=True).returncode:
                continue
            w, h, rows = pngio.read_png(thumb)
            fw, fh = dds_size(path)
            ps2.append((n, path, fw * 1.0 / fh, shrink(w, h, rows, ps2_alpha=True)))
            if i % 200 == 199:
                print('  %d' % (i + 1))
        dumps = sorted(n for n in os.listdir(args.dump) if n.lower().endswith('.png'))
        print('%d Xbox textures in the dump; matching...' % len(dumps))
        os.makedirs(args.out, exist_ok=True)
        matched = rejected = 0
        for n in dumps:
            w, h, rows = pngio.read_png(os.path.join(args.dump, n))
            if w < 16 or h < 16:
                continue                    # too small to tell apart, and no gain
            sig = shrink(w, h, rows)
            aspect = w * 1.0 / h
            scored = sorted((diff(sig, s), name, path) for name, path, a, s in ps2 if abs(a - aspect) < 0.01)
            if not scored:
                continue
            best = scored[0]
            second = scored[1][0] if len(scored) > 1 else 1e9
            if best[0] > LIMIT or second < best[0] * MARGIN:
                continue
            key = n[:-4]
            if subprocess.run([decoder, best[2], thumb, str(CHECK)], capture_output=True).returncode:
                continue
            tw, tl, trows = pngio.read_png(thumb)
            close = diff(shrink(w, h, rows, size=CHECK), shrink(tw, tl, trows, ps2_alpha=True, size=CHECK))
            if close > CHECK_LIMIT:
                rejected += 1
                print('  %s: %s looked alike at %dx%d but not at %dx%d (%.1f), skipped'
                      % (key, best[1], SIG, SIG, CHECK, CHECK, close))
                continue
            if subprocess.run([decoder, best[2], os.path.join(args.out, key + '.png'), '0', 'x2'],
                              capture_output=True).returncode == 0:
                matched += 1
                print('  %s <- %s (%.1f)' % (key, best[1], best[0]))
        print('%d of %d Xbox textures matched, written to %s (%d failed the %dx%d check)'
              % (matched, len(dumps), args.out, rejected, CHECK, CHECK))
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    main()
