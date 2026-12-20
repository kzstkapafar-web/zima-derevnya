#!/usr/bin/env python3
"""Downloads the block registry of Minecraft 1.21.11 (names and block-state properties) from PrismarineJS/minecraft-data.
The validator in tools/pipeline/check.py uses it to prove that every block of the village really exists in the game."""
import urllib.request
from pathlib import Path
URL = 'https://raw.githubusercontent.com/PrismarineJS/minecraft-data/master/data/pc/1.21.11/blocks.json'
dest = Path(__file__).resolve().parent / 'registry' / 'blocks.json'
dest.parent.mkdir(exist_ok=True)
with urllib.request.urlopen(URL, timeout=60) as r: data = r.read()
dest.write_bytes(data)
print('saved', dest, len(data), 'bytes')
