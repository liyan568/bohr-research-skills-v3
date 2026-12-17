#!/usr/bin/env python3
"""Inventory input files and JSON keys for a multi-paper comparison case."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def json_summary(p: Path) -> dict[str, Any]:
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        return {"json_error": str(e)}
    out: dict[str, Any] = {"json_type": type(data).__name__}
    if isinstance(data, dict):
        out["keys"] = list(data.keys())[:80]
        for k in ["case_id", "id", "question", "task", "title", "output_contract", "fields", "documents", "corpus"]:
            if k in data:
                v = data[k]
                out[k] = v if isinstance(v, (str, int, float, bool)) else (list(v.keys()) if isinstance(v, dict) else [str(x)[:120] for x in v[:10]] if isinstance(v, list) else str(v)[:300])
    elif isinstance(data, list):
        out["length"] = len(data)
        if data and isinstance(data[0], dict):
            out["item_keys"] = list(data[0].keys())[:40]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="/input")
    ap.add_argument("--out", help="write JSON inventory here")
    args = ap.parse_args()
    root = Path(args.input).resolve()
    files = []
    if root.exists():
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            if any(part in {".git", "__pycache__", "node_modules", ".venv", "venv"} for part in p.parts):
                continue
            info: dict[str, Any] = {
                "path": str(p),
                "relpath": p.relative_to(root).as_posix(),
                "bytes": p.stat().st_size,
                "sha256": sha256_file(p),
                "suffix": p.suffix.lower(),
            }
            if p.suffix.lower() == ".json":
                info["json"] = json_summary(p)
            files.append(info)
    inv = {
        "input_root": str(root),
        "file_count": len(files),
        "files": files,
        "likely_workorders": [f for f in files if any(k in Path(f["relpath"]).name.lower() for k in ["workorder", "comparison", "case"])],
    }
    text = json.dumps(inv, ensure_ascii=False, indent=2)
    print(text)
    if args.out:
        outp = Path(args.out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
