#!/usr/bin/env python3
"""Optional OpenCV oracle for vf_roguedetect. Requires Python 3.10+, cv2.img_hash and NumPy.

    python3 check_opencv.py delivery.mp4 --native ./ffmpeg-rogue
    python3 check_opencv.py delivery.mp4 --native ./ffmpeg-rogue --pixels bgra
    python3 check_opencv.py delivery.mp4 --dump ref.txt
    python3 check_opencv.py delivery.mp4 --candidate native.txt

Use a stream with fixed dimensions. The default mode compares the video's
8-bit Y plane directly. Packed modes send identical raw pixels to both
implementations, including the original NDI BGRA-to-gray conversion step.
The filter itself never depends on this checker or OpenCV.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

import cv2 as cv
import numpy as np


META = 'lavfi.roguedetect.hash'
GRAPH = f'roguedetect=hash=1,metadata=print:key={META}:file=-'
HEX = re.compile(r'(?:0[xX])?([0-9a-fA-F]{16})')


def hashes(text):
    """Read one hex hash per line or ffmpeg metadata=print output."""
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(('#', 'frame:')):
            continue
        if line.startswith(META + '='):
            line = line.split('=', 1)[1].strip()
        m = HEX.fullmatch(line)
        if not m:
            raise ValueError(f'Expected 16 hex digits, got {line!r}')
        yield int(m[1], 16)


def image_size(args):
    data = json.loads(sp.check_output([
        args.probe, '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream=width,height,pix_fmt', '-of', 'json', str(args.video.resolve())]))
    if not data.get('streams'):
        raise ValueError('No video stream')
    stream = data['streams'][0]
    fmt = stream['pix_fmt']
    if args.pixels == 'y' and fmt not in ('gray', 'nv12', 'nv21') and not re.fullmatch(
            r'yuva?j?4[0124][0124]p', fmt):
        raise ValueError(f'Expected 8-bit YUV or gray input, got {fmt}. Use --pixels bgra.')
    return stream['width'], stream['height'], fmt


def reference(args, w, h, fmt, native_pipe=None):
    channels = {'y': 1, 'bgr24': 3, 'bgra': 4}[args.pixels]
    target = 'gray' if channels == 1 else args.pixels
    cmd = [args.decoder, '-nostdin', '-v', 'error', '-noautorotate', '-i',
           str(args.video.resolve()), '-map', '0:v:0', '-an']
    if channels == 1 and fmt != 'gray':
        cmd += ['-vf', 'extractplanes=y']
    cmd += ['-fps_mode', 'passthrough', '-pix_fmt', target, '-f', 'rawvideo', 'pipe:1']
    nbytes = w*h*channels
    ph = cv.img_hash.PHash_create()
    out = []
    with sp.Popen(cmd, stdout=sp.PIPE) as proc:
        try:
            while raw := proc.stdout.read(nbytes):
                if len(raw) != nbytes:
                    raise ValueError('Truncated raw video frame')
                if native_pipe is not None:
                    native_pipe.write(raw)
                image = np.frombuffer(raw, np.uint8).reshape(h, w, channels)
                if channels == 1:
                    gray = image[:, :, 0]
                else:
                    code = cv.COLOR_BGRA2GRAY if channels == 4 else cv.COLOR_BGR2GRAY
                    gray = cv.cvtColor(image, code)
                thumb = cv.resize(gray, (32, 32), interpolation=cv.INTER_AREA)
                out.append(int.from_bytes(ph.compute(thumb).tobytes(), 'big'))
        finally:
            proc.stdout.close()
        if proc.wait():
            raise sp.CalledProcessError(proc.returncode, cmd)
    if not out:
        raise ValueError('No decoded frames')
    return out


def collect(args):
    w, h, fmt = image_size(args)
    if args.native is None:
        ref = reference(args, w, h, fmt)
        if args.candidate:
            text = sys.stdin.read() if args.candidate == '-' else Path(args.candidate).read_text()
            return ref, list(hashes(text))
        return ref, None
    cmd = [args.native, '-hide_banner', '-nostdin', '-v', 'error']
    output = ['-an', '-vf', GRAPH, '-f', 'null', '-']
    if args.pixels == 'y':
        cmd += ['-noautorotate', '-i', str(args.video.resolve()), '-map', '0:v:0'] + output
        text = sp.check_output(cmd, text=True)
        return reference(args, w, h, fmt), list(hashes(text))
    # Avoid pipe deadlocks without retaining the raw video on disk.
    cmd += ['-f', 'rawvideo', '-pix_fmt', args.pixels, '-s', f'{w}x{h}',
            '-framerate', '30', '-i', 'pipe:0'] + output
    with tempfile.TemporaryFile(mode='w+t') as log:
        with sp.Popen(cmd, stdin=sp.PIPE, stdout=log) as proc:
            ref = reference(args, w, h, fmt, proc.stdin)
            proc.stdin.close()
            if proc.wait():
                raise sp.CalledProcessError(proc.returncode, cmd)
        log.seek(0)
        return ref, list(hashes(log.read()))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('video', type=Path)
    p.add_argument('--pixels', choices=['y', 'bgr24', 'bgra'], default='y')
    p.add_argument('--decoder', default='ffmpeg', help='Reference decoder executable')
    p.add_argument('--probe', default='ffprobe')
    group = p.add_mutually_exclusive_group()
    group.add_argument('--native', help='Patched FFmpeg executable')
    group.add_argument('--candidate', help='Native text hashes or metadata dump, or - for stdin')
    p.add_argument('--dump', help='Write reference hashes to a new file, or - for stdout')
    p.add_argument('--max-hamming', type=int, default=0, help='Allowed maximum difference, default 0')
    args = p.parse_args()
    if not (args.native or args.candidate or args.dump):
        p.error('Specify --native, --candidate or --dump')
    if not 0 <= args.max_hamming <= 64:
        p.error('--max-hamming must be between 0 and 64')
    ref, actual = collect(args)
    if args.dump:
        dump = ''.join(f'{x:016x}\n' for x in ref)
        if args.dump == '-':
            sys.stdout.write(dump)
        else:
            with open(args.dump, 'x', encoding='ascii') as f:
                f.write(dump)
    out = sys.stderr if args.dump == '-' else sys.stdout
    print(f'{args.video.name} pixels={args.pixels} OpenCV={cv.__version__} frames={len(ref)}', file=out)
    if actual is None:
        return 0
    if len(ref) != len(actual):
        raise ValueError(f'Frame count mismatch. OpenCV {len(ref)} vs native {len(actual)}')
    distances = [(a ^ b).bit_count() for a, b in zip(ref, actual)]
    histogram = dict(sorted(Counter(distances).items()))
    print(f'exact={distances.count(0)}/{len(ref)} mean={sum(distances)/len(ref):.6f} '
          f'max={max(distances)} hamming={histogram}', file=out)
    mismatches = [i for i, d in enumerate(distances) if d]
    for i in mismatches[:5]:
        print(f'frame={i} ref={ref[i]:016x} native={actual[i]:016x} bits={distances[i]}', file=out)
    return int(max(distances) > args.max_hamming)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, sp.CalledProcessError, cv.error) as err:
        sys.exit(str(err))
