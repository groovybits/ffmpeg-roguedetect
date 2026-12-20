"""Check RogueDetect against owned source and donor clips without saving media."""
import argparse
import json
import math
import re
import subprocess as sp
from pathlib import Path

FRAMES, FPS, WIDTH, HEIGHT = 192, 24, 320, 180
SIZE = WIDTH * HEIGHT * 3 // 2
RAW = ['-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{WIDTH}x{HEIGHT}', '-r', str(FPS)]
POSITIONS = tuple(range(12, FRAMES, FPS))


def pipe(exe, *args, data=b''):
    try:
        p = sp.run([exe, '-v', 'error', '-nostdin', *args], input=data,
                   capture_output=True, timeout=60)
    except sp.TimeoutExpired:
        raise RuntimeError("Media processing timed out") from None
    if p.returncode or p.stderr:
        raise RuntimeError(f"Media processing failed with exit code {p.returncode}")
    return p.stdout


def read(filename, start):
    if not filename.is_file() or not math.isfinite(start) or start < 0:
        raise ValueError("Provide a local video and nonnegative start time")
    frames = pipe('ffmpeg', '-ss', str(start), '-i', filename.resolve(),
                  '-map', '0:v:0', '-an', '-vf',
                  f'fps={FPS},scale={WIDTH}:{HEIGHT}:flags=lanczos,format=yuv420p',
                  '-frames:v', str(FRAMES), '-f', 'rawvideo', '-')
    if len(frames) != FRAMES * SIZE:
        raise ValueError("Need eight full seconds of video after each start time")
    return frames


def scan(exe, frames, crf):
    fmt = RAW
    if crf is not None:
        frames = pipe('ffmpeg', *RAW, '-i', '-', '-c:v', 'libx264', '-preset', 'fast',
                      '-g', str(FPS), '-threads', '1', '-crf', str(crf), '-f', 'h264',
                      '-', data=frames)
        fmt = ['-f', 'h264']
    meta = pipe(exe, *fmt, '-i', '-', '-an', '-vf',
                'roguedetect=hash=1:log=0,metadata=print:file=-', '-f', 'null', '-',
                data=frames).decode()
    if meta.count('lavfi.roguedetect.hash=') != FRAMES:
        raise ValueError("Unexpected output frame count")
    events = []
    for block in meta.split("frame:")[1:]:
        attrs = dict(re.findall(r'lavfi\.roguedetect\.(start|length)=(\d+)', block))
        if attrs:
            if len(attrs) != 2 or int(attrs['start']) != int(block.split()[0]):
                raise ValueError("Inconsistent event metadata")
            events.append((int(attrs['start']), int(attrs['length'])))
    return events


def check(exe, src, donor, start, donor_start):
    base = read(src, start)
    other = read(donor, donor_start)
    changed = bytearray(base)
    black = bytes([16]) * (WIDTH * HEIGHT) + bytes([128]) * (SIZE - WIDTH * HEIGHT)
    expected = {}
    for i, n in enumerate(POSITIONS):
        a, b = n * SIZE, (n + 1) * SIZE
        frame = black if i % 2 == 0 else other[a:b]
        if frame == base[a:b]:
            raise ValueError("Replacement equals original picture. Choose distinct clips.")
        changed[a:b] = frame
        expected[n] = "black" if i % 2 == 0 else "donor"
    for crf in [None, 18, 32, 44]:
        clean = scan(exe, base, crf)
        events = scan(exe, changed, crf)
        hits = {idx for idx, length in events if idx in expected and length == 1}
        yield dict(crf=crf, frames=FRAMES, control=clean, events=events,
                   black_hits=sum(expected[n] == 'black' for n in hits),
                   donor_hits=sum(expected[n] == 'donor' for n in hits),
                   missed=sorted(set(expected) - hits), other_flags=len(events) - len(hits))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('binary', type=Path)
    p.add_argument('source', type=Path)
    p.add_argument('donor', type=Path)
    p.add_argument('--start', type=float, default=0)
    p.add_argument('--donor-start', type=float, default=0)
    args = p.parse_args()
    for row in check(args.binary.resolve(), args.source, args.donor, args.start, args.donor_start):
        print(json.dumps(row), flush=True)
