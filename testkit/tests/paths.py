"""Where the app and the output folder are. The tests never use absolute paths."""
import os
from pathlib import Path
import netguard  # blocks every network request that is not to this computer; see netguard.py
HERE=Path(__file__).resolve().parent
def _root():
    for c in [os.environ.get('TL_ROOT'),HERE.parent/'app',HERE.parent.parent]:  # release folder (app/) or the repository (testkit/ next to index.html)
        if c and (Path(c)/'index.html').exists() and (Path(c)/'client'/'app.html').exists() and (Path(c)/'client'/'index.html').exists():return Path(c).resolve()
    raise SystemExit('App not found. Run from the extracted release folder or the testkit folder of the repository, or set TL_ROOT to the folder with index.html, client/index.html and client/app.html')
ROOT=_root();OUT=HERE/'out';OUT.mkdir(exist_ok=True)
