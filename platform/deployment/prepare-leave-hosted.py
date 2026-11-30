"""Prepare a private retained Leave candidate; no deployment operation exists."""
import argparse
import json
from pathlib import Path
from leave_hosted import prepare, strict

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.inputs.stat().st_mode & 0o077: raise ValueError()
        plan = prepare(strict(args.inputs.read_bytes()), args.output)
        print(json.dumps({'status': plan['status'], 'activation_authorized': False,
                          'missing_bindings': plan['missing_bindings']}))
    except Exception:
        raise SystemExit('Leave hosted preparation refused; inspect protected inputs and retained evidence') from None
