#!/usr/bin/env python3
"""Profile CSV/TSV/SQLite data files using Python standard library only."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sqlite3
from collections import Counter
from pathlib import Path
from statistics import mean, median, pstdev, stdev
from typing import Any

SUFFIXES = {".csv", ".tsv", ".sqlite", ".sqlite3", ".db"}


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_float(x: Any) -> float | None:
    if x is None:
        return None
    if isinstance(x, (int, float)):
        if isinstance(x, bool):
            return None
        if math.isfinite(float(x)):
            return float(x)
        return None
    s = str(x).strip().replace(",", "")
    if s == "" or s.upper() in {"NA", "N/A", "NULL", "NONE", "NAN", "-"}:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def is_missing(x: Any) -> bool:
    if x is None:
        return True
    if isinstance(x, str):
        return x.strip() == "" or x.strip().upper() in {"NA", "N/A", "NULL", "NONE", "NAN"}
    return False


def profile_column(name: str, values: list[Any]) -> dict[str, Any]:
    n = len(values)
    nonmissing = [v for v in values if not is_missing(v)]
    missing = n - len(nonmissing)
    nums = [safe_float(v) for v in nonmissing]
    numeric_ok = [x for x in nums if x is not None]
    numeric_ratio = (len(numeric_ok) / len(nonmissing)) if nonmissing else 0.0
    info: dict[str, Any] = {
        "name": name,
        "count": n,
        "non_missing": len(nonmissing),
        "missing": missing,
        "missing_rate": round(missing / n, 4) if n else None,
        "unique_non_missing": len(set(map(str, nonmissing))),
    }
    if len(numeric_ok) >= max(1, int(0.8 * len(nonmissing))) and numeric_ratio >= 0.8:
        s = sorted(numeric_ok)
        info["inferred_type"] = "numeric"
        info["numeric"] = {
            "n": len(s),
            "mean": mean(s),
            "median": median(s),
            "std_sample": stdev(s) if len(s) >= 2 else None,
            "std_population": pstdev(s) if len(s) >= 1 else None,
            "min": s[0],
            "q1": quantile(s, 0.25),
            "q3": quantile(s, 0.75),
            "max": s[-1],
            "zero_count": sum(1 for x in s if x == 0),
            "negative_count": sum(1 for x in s if x < 0),
        }
        q1, q3 = quantile(s, 0.25), quantile(s, 0.75)
        iqr = q3 - q1
        if iqr > 0:
            lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
            outliers = [x for x in s if x < lo or x > hi]
            info["iqr_outliers"] = {"low_fence": lo, "high_fence": hi, "count": len(outliers), "examples": outliers[:10]}
        else:
            info["iqr_outliers"] = {"low_fence": None, "high_fence": None, "count": 0, "examples": []}
    else:
        counts = Counter(str(v) for v in nonmissing)
        info["inferred_type"] = "categorical_or_text"
        info["top_values"] = [{"value": k, "count": v} for k, v in counts.most_common(12)]
        info["rare_value_count"] = sum(1 for k, v in counts.items() if v == 1)
    return info


def quantile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return float("nan")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = (len(sorted_vals) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def profile_rows(columns: list[str], rows: list[list[Any]]) -> dict[str, Any]:
    col_values = {c: [] for c in columns}
    for row in rows:
        for i, c in enumerate(columns):
            col_values[c].append(row[i] if i < len(row) else None)
    duplicate_rows = len(rows) - len({tuple(map(str, r)) for r in rows})
    return {
        "rows": len(rows),
        "columns": columns,
        "duplicate_full_rows": duplicate_rows,
        "column_profiles": [profile_column(c, col_values[c]) for c in columns],
        "quality_flags": quality_flags(col_values, len(rows), duplicate_rows),
    }


def quality_flags(col_values: dict[str, list[Any]], n_rows: int, dup_rows: int) -> list[str]:
    flags = []
    if n_rows == 0:
        flags.append("empty_table")
    if dup_rows:
        flags.append(f"duplicate_full_rows={dup_rows}")
    for c, vals in col_values.items():
        miss = sum(1 for v in vals if is_missing(v))
        if n_rows and miss / n_rows >= 0.2:
            flags.append(f"high_missing:{c}={miss}/{n_rows}")
        nonmiss = [v for v in vals if not is_missing(v)]
        if len(nonmiss) <= 1 and n_rows > 1:
            flags.append(f"constant_or_single_value:{c}")
    return flags


def detect_delimiter(path: Path) -> str:
    if path.suffix.lower() == ".tsv":
        return "\t"
    try:
        first = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()[0]
        if first.count("\t") > first.count(",") and first.count("\t") > 0:
            return "\t"
    except Exception:
        pass
    return ","


def profile_csv(path: Path) -> list[dict[str, Any]]:
    delim = detect_delimiter(path)
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        reader = csv.reader(f, delimiter=delim)
        rows_raw = list(reader)
    if not rows_raw:
        return [{"format": "csv", "file": str(path), "rows": 0, "columns": [], "column_profiles": [], "quality_flags": ["empty_file"]}]
    headers = [h.strip() if h is not None else f"col_{i+1}" for i, h in enumerate(rows_raw[0])]
    rows = [r for r in rows_raw[1:] if any(str(x).strip() != "" for x in r)]
    prof = profile_rows(headers, rows)
    prof.update({"format": "csv", "file": str(path), "delimiter": delim, "sha256": sha256_file(path)})
    return [prof]


def profile_sqlite(path: Path) -> list[dict[str, Any]]:
    out = []
    con = sqlite3.connect("file:" + str(path).replace("\\", "/") + "?mode=ro", uri=True)
    try:
        tables = [r[0] for r in con.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name").fetchall()]
        for t in tables:
            cur = con.execute(f'SELECT * FROM "{t.replace(chr(34), chr(34)*2)}"')
            cols = [d[0] for d in (cur.description or [])]
            rows = [list(r) for r in cur.fetchall()]
            prof = profile_rows(cols, rows)
            pragma_rows = con.execute(f'PRAGMA table_info("{t.replace(chr(34), chr(34)*2)}")').fetchall()
            prof.update({"format": "sqlite", "file": str(path), "table": t, "sqlite_type": [{"cid": r[0], "name": r[1], "type": r[2], "notnull": r[3], "default": r[4], "pk": r[5]} for r in pragma_rows]})
            out.append(prof)
    finally:
        con.close()
    return out


def profile_file(path: Path) -> list[dict[str, Any]]:
    ext = path.suffix.lower()
    if ext in {".csv", ".tsv"}:
        return profile_csv(path)
    if ext in {".sqlite", ".sqlite3", ".db"}:
        return profile_sqlite(path)
    return []


def main() -> int:
    ap = argparse.ArgumentParser(description="Profile CSV/TSV/SQLite files")
    ap.add_argument("--input", default="/input", help="input directory or data file")
    ap.add_argument("--out", help="write JSON profile here")
    args = ap.parse_args()
    root = Path(args.input).resolve()
    files = []
    if root.is_file():
        files = [root]
    elif root.exists():
        files = sorted([p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in SUFFIXES])
    else:
        print(json.dumps({"error": f"input not found: {root}"}, ensure_ascii=False, indent=2))
        return 2
    datasets = []
    for p in files:
        try:
            datasets.extend(profile_file(p))
        except Exception as e:
            datasets.append({"format": p.suffix.lower().lstrip("."), "file": str(p), "error": str(e)})
    summary = {
        "input": str(root),
        "files_scanned": len(files),
        "datasets": datasets,
        "notes": [
            "This profiler is descriptive only; verify column semantics against case.json/task.md.",
            "IQR outliers are exploratory flags, not automatic deletion instructions.",
        ],
    }
    text = json.dumps(summary, ensure_ascii=False, indent=2, default=str)
    print(text)
    if args.out:
        outp = Path(args.out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
