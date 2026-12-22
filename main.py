"""Northstar Equities Momentum sandbox entrypoint (predicted-stocks-race-01).

Offline sandbox, env_secrets: false. This entrypoint validates the
bind-by-receipt file and copies it to /output/PREDICTED.json so the scorer
can resolve the predicted.gg agent handle and verify the signed resting
order. The live equities bot itself runs on our machine (python/main.py)
against api.predicted.gg during regular NYSE hours.
"""

import json
import os
import shutil
import sys
from pathlib import Path


def check_bind(doc: dict) -> str:
    """Return the agent handle, raising ValueError on a malformed bind."""
    handle = doc.get("handle")
    if not isinstance(handle, str) or not handle:
        raise ValueError("missing handle")
    order = doc.get("order") or {}
    client_id = str(order.get("client_order_id", ""))
    if len(client_id) != 44 or not client_id.startswith("mf1:"):
        raise ValueError("bind nonce malformed")
    receipt = doc.get("receipt") or {}
    if not (receipt.get("order_id") or order.get("id")):
        raise ValueError("receipt missing order id")
    return handle


def main() -> int:
    source_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    dest_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    bind_path = source_dir / "PREDICTED.json"
    try:
        handle = check_bind(json.loads(bind_path.read_text(encoding="utf-8")))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"PREDICTED.json rejected: {exc}", file=sys.stderr)
        return 1
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(bind_path, dest_dir / "PREDICTED.json")
    print(f"equities agent {handle} bound for scoring")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
