"""Load this standalone owner's modules when pytest runs from the workspace root."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
