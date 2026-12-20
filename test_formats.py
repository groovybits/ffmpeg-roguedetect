#!/usr/bin/env python3
"""Exercise common packed, planar and high bit depth paths. No third-party modules."""
from pathlib import Path
import re
import subprocess
import sys

exe = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / 'ffmpeg-rogue')
formats = ['gray', 'yuv420p', 'yuv422p', 'yuv444p', 'nv12', 'nv21', 'yuyv422',
           'uyvy422', 'yuv420p10le', 'yuv422p10le', 'yuv444p12le', 'p010le',
           'p016le', 'gray16le', 'bgr24', 'rgb24', 'bgra', 'rgba', 'argb', 'abgr']
for fmt in formats:
    results = []
    for extra in ('', ',roguedetect=hash=1'):
        graph = f'format={fmt},vflip{extra}'
        cmd = [exe, '-hide_banner', '-v', 'error', '-f', 'lavfi', '-i',
               'testsrc2=s=322x182:r=10:d=1', '-vf', graph, '-pix_fmt', '+'+fmt,
               '-f', 'framehash', '-']
        # The explicit scale enables conversion before the no-conversion check.
        cmd[cmd.index(graph)] = 'scale=322:182,' + graph
        data = subprocess.check_output(cmd, text=True)
        if len(re.findall('^0,', data, re.M)) != 10:
            raise SystemExit('Wrong frame count for ' + fmt)
        results.append(data)
    if results[0] != results[1]:
        raise SystemExit('Pixel or timestamp mismatch for ' + fmt)
    print('PASS', fmt)
print(len(formats), 'pixel formats passed')
