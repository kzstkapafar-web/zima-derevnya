#!/usr/bin/env python3
"""Rebuilds everything that the mod ships, from the generator to the structure file:

  generator/  ->  pipeline/conv.py  ->  pipeline/build_final.py  ->  pipeline/check.py  ->  pipeline/export_nbt.py
  (model)         (real block states)   (launchers, beds, bells,    (validator, fails the    (writes src/main/resources/
                                         villagers, forest thinning)  build on any problem)    data/xmasvillage/* and datapack/)

  python tools/build_all.py            # data only
  python tools/build_all.py --images   # also the pictures in docs/images
"""
import argparse, os, subprocess, sys
from pathlib import Path
T = Path(__file__).resolve().parent; P = T / 'pipeline'
ap = argparse.ArgumentParser(); ap.add_argument('--images', action='store_true'); args = ap.parse_args()
env = dict(os.environ, PYTHONHASHSEED='0')                       # the generator is deterministic
def run(script, *a, **extra): subprocess.check_call([sys.executable, str(P / script), *a], cwd=P, env=dict(env, **extra))
if not (T / 'registry' / 'blocks.json').exists(): subprocess.check_call([sys.executable, str(T / 'fetch_registry.py')])
for s in ('conv.py', 'build_final.py', 'check.py', 'export_nbt.py'):
    print('==', s, flush=True); run(s)
if args.images:
    run('simulate.py')
    work = str(T / 'out')
    for which, model in (('overview', 'final'), ('launcher', 'final'), ('before', 'sim_before'), ('after', 'sim'), ('edge', 'sim')):
        print('== image', which, flush=True); run('docs_images.py', which, XMAS_MODEL=f'{work}/{model}.pkl')
print('done')
