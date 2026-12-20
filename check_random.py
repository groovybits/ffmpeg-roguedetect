#!/usr/bin/env python3
"""Optional grayscale oracle on seeded random inputs at 13 sizes."""
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np

exe = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / 'ffmpeg-rogue')
rng = np.random.default_rng(1044)
cases = [(32,32,80), (64,64,200), (96,96,100), (160,90,100), (256,256,90),
         (480,270,50), (640,480,50), (854,480,50), (1280,720,40),
         (1920,1080,30), (3840,2160,8), (65,49,50), (31,25,15)]
failures = 0
for w,h,num in cases:
    frames = rng.integers(0, 256, (num,h,w), dtype=np.uint8)
    cmd = [exe, '-v', 'error', '-f', 'rawvideo', '-s', f'{w}x{h}', '-pix_fmt', 'gray',
           '-i', 'pipe:0', '-vf', 'roguedetect=hash=1,metadata=print:key=lavfi.roguedetect.hash:file=-',
           '-f', 'null', '-']
    raw = subprocess.check_output(cmd, input=frames.tobytes())
    actual = [int(s.split(b'=')[1],16) for s in raw.splitlines() if s.startswith(b'lavfi')]
    ref = [int.from_bytes(cv2.img_hash.pHash(cv2.resize(x, (32,32), interpolation=cv2.INTER_AREA)).tobytes(), 'big')
           for x in frames]
    if len(ref) != len(actual):
        raise SystemExit('Missing frames')
    bits = [(x^y).bit_count() for x,y in zip(ref,actual)]
    failures += num-bits.count(0)
    print(w,h,num,'mismatch',num-bits.count(0),'max',max(bits),'bits',sum(bits))
sys.exit(int(failures > 0))
