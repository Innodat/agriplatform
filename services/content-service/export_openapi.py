"""Generate owner HTTP contract from its source DTOs; no runtime/provider calls."""
import json
from pathlib import Path
from main import create_app


def export():
    destination=Path(__file__).resolve().with_name('openapi.json')
    destination.write_text(json.dumps(create_app().openapi(),indent=2,sort_keys=True)+'\n')


if __name__=='__main__':export()
