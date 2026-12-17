#!/usr/bin/env python3
"""Validate output structure, artifacts, output_contract keys, and numeric traceability."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

ALLOWED_STATUS = {"completed", "partial", "unable_to_determine", "failed"}
NUM_RE = re.compile(r"(?<![A-Za-z0-9_])\d+(?:\.\d+)?%?")


def flatten_keys(obj: Any, out: set[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.add(str(k))
            flatten_keys(v, out)
    elif isinstance(obj, list):
        for x in obj:
            flatten_keys(x, out)


def collect_required_contract_fields(case: dict[str, Any]) -> list[str]:
    oc = case.get("output_contract")
    if oc is None:
        return []
    names: list[str] = []
    if isinstance(oc, str):
        if oc.strip():
            names.append(oc.strip())
    elif isinstance(oc, list):
        for x in oc:
            if isinstance(x, str):
                names.append(x)
            elif isinstance(x, dict):
                for k in ["field", "name", "key", "id"]:
                    if isinstance(x.get(k), str):
                        names.append(x[k])
                        break
    elif isinstance(oc, dict):
        # output_contract may itself be the field-to-description mapping or may have a fields list.
        if isinstance(oc.get("fields"), list):
            for x in oc["fields"]:
                if isinstance(x, str): names.append(x)
                elif isinstance(x, dict):
                    for k in ["field", "name", "key", "id"]:
                        if isinstance(x.get(k), str):
                            names.append(x[k]); break
        else:
            names.extend(str(k) for k in oc.keys() if k not in {"version", "description", "notes"})
    return list(dict.fromkeys(names))


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate data-analysis output directory")
    ap.add_argument("--out-dir", default="/app/output")
    ap.add_argument("--case", help="optional case.json")
    ap.add_argument("--report", help="optional validation report path")
    args = ap.parse_args()

    out_dir = Path(args.out_dir).resolve()
    errors: list[str] = []
    warnings: list[str] = []
    if not out_dir.exists():
        print(json.dumps({"ok": False, "errors": [f"output dir missing: {out_dir}"], "warnings": []}, ensure_ascii=False, indent=2))
        return 2
    res_path = out_dir / "result.json"
    result: dict[str, Any] = {}
    if not res_path.exists():
        errors.append("missing result.json")
    else:
        try:
            loaded = json.loads(res_path.read_text(encoding="utf-8"))
            if not isinstance(loaded, dict):
                errors.append("result.json must be a JSON object")
            else:
                result = loaded
        except Exception as e:
            errors.append(f"cannot parse result.json: {e}")

    if result:
        if not result.get("case_id"):
            errors.append("result.json missing case_id")
        if result.get("status") not in ALLOWED_STATUS:
            errors.append(f"result.json status must be one of {sorted(ALLOWED_STATUS)}")
        if not result.get("summary"):
            warnings.append("result.json summary is empty")
        for key in ["results", "metrics", "artifacts", "sources", "uncertainties"]:
            if key not in result:
                if key in {"results", "metrics"}:
                    warnings.append(f"result.json has neither results nor metrics (or one is missing): {key}")
                else:
                    warnings.append(f"result.json missing optional key: {key}")

    # Case contract checks
    if args.case:
        cp = Path(args.case)
        if not cp.exists():
            warnings.append(f"case file not found: {cp}")
        else:
            try:
                case = json.loads(cp.read_text(encoding="utf-8"))
                if result and case.get("case_id") and str(result.get("case_id")) != str(case.get("case_id")):
                    errors.append(f"case_id mismatch: result={result.get('case_id')} case={case.get('case_id')}")
                req = collect_required_contract_fields(case)
                if req and result:
                    present: set[str] = set()
                    flatten_keys(result, present)
                    missing = [f for f in req if f not in present]
                    if missing:
                        errors.append("result.json missing output_contract fields: " + ", ".join(missing))
            except Exception as e:
                warnings.append(f"cannot parse case file: {e}")

    # Required report / logs per this Skill's output contract
    for name, required in [("analysis_report.md", True), ("cleaning_log.json", True), ("analysis_log.json", False)]:
        p = out_dir / name
        if not p.exists() or p.stat().st_size == 0:
            (errors if required else warnings).append(f"{'missing' if not p.exists() else 'empty'} {name}")
    if any(p.suffix.lower() in {".png", ".svg", ".pdf"} for p in out_dir.rglob("*") if p.is_file()) is False:
        warnings.append("no figure artifacts (png/svg/pdf) found under output dir")
    figures = [p for p in out_dir.rglob("*") if p.is_file() and p.suffix.lower() in {".png", ".svg", ".pdf"}]
    for fp in figures:
        if fp.stat().st_size == 0:
            errors.append(f"empty figure artifact: {fp.relative_to(out_dir)}")

    # Verify artifacts referenced in result.json exist
    arts = result.get("artifacts") if isinstance(result, dict) else None
    if isinstance(arts, list):
        for a in arts:
            if isinstance(a, str):
                rel = a
            elif isinstance(a, dict):
                rel = a.get("path") or a.get("file") or a.get("name")
            else:
                rel = None
            if not rel:
                warnings.append(f"artifact entry has no path: {a!r}")
                continue
            p = Path(rel)
            if not p.is_absolute():
                p = out_dir / p
            if not p.exists():
                errors.append(f"artifact referenced in result.json does not exist: {rel}")
            elif p.is_file() and p.stat().st_size == 0:
                errors.append(f"artifact is empty: {rel}")

    # Numeric traceability: report numbers should appear in result.json (warnings only)
    unmatched: list[str] = []
    report_path = out_dir / "analysis_report.md"
    if report_path.exists() and result:
        rep = report_path.read_text(encoding="utf-8", errors="replace")
        rblob = json.dumps(result, ensure_ascii=False)
        for m in NUM_RE.finditer(rep):
            tok = m.group(0).rstrip("%")
            if tok in {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"}:
                # tiny numbers are commonly section/list counts, but still check if present elsewhere in result
                pass
            if re.search(r"(?<![0-9])" + re.escape(tok) + r"(?![0-9])", rblob) is None:
                if tok not in unmatched:
                    unmatched.append(tok)
            if len(unmatched) > 40:
                break
    if unmatched:
        warnings.append("report numbers not directly found in result.json (verify each is sourced from code): " + ", ".join(unmatched[:40]))

    report = {
        "ok": not errors,
        "out_dir": str(out_dir),
        "errors": errors,
        "warnings": warnings,
        "result_status": result.get("status") if result else None,
        "artifacts_found": len(figures),
        "unmatched_report_numbers": unmatched[:40],
    }
    text = json.dumps(report, ensure_ascii=False, indent=2)
    print(text)
    if args.report:
        rp = Path(args.report)
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(text + "\n", encoding="utf-8")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
