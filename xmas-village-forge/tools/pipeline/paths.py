from pathlib import Path
PIPE = Path(__file__).resolve().parent
TOOLS = PIPE.parent
REPO = TOOLS.parent
WORK = TOOLS / 'out'                       # intermediate files (git-ignored)
WORK.mkdir(exist_ok=True)
REGISTRY = TOOLS / 'registry' / 'blocks.json'   # block registry of 1.21.11, see tools/fetch_registry.py
RES = REPO / 'src' / 'main' / 'resources' / 'data' / 'xmasvillage'
DOCS = REPO / 'docs' / 'images'
