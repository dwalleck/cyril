#!/usr/bin/env python3
"""region.py <ver> <start> <end> : masked strings whose offset lies in [start,end), one per line with offset."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import lines
v, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for o, s in lines(v):
    if a <= o < b: print(f'@{o}: {s}')
