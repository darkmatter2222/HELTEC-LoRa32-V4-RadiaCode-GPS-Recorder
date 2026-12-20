"""Build the replacement rail enclosure. Revision A is withdrawn."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parent/'rev-c/build.py'),run_name='__main__')
