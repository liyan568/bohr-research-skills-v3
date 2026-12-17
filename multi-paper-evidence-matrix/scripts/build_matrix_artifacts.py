#!/usr/bin/env python3
"""Build CSV, Markdown report, validation report, and result.json from a matrix JSON."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

try:
    from validate_matrix import validate_document
except Exception as e:  # pragma: no cover
    print(f"ERROR: cannot import validate_matrix.py: {e}", file=sys.stderr)
    raise


def fmt_item(x: Any) -> str:
    if isinstance(x, str):
        return x
    return json.dumps(x, ensure_ascii=False)


def build_markdown(matrix: dict[str, Any], vreport: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Multi-Paper Evidence Matrix Report")
    lines.append("")
    lines.append(f"- case_id: {matrix.get('case_id', '')}")
    lines.append(f"- question: {matrix.get('question', '')}")
    lines.append(f"- documents: {len(matrix.get('documents') or [])}")
    lines.append(f"- validation: {'PASS' if vreport.get('ok') else 'FAIL'}")
    lines.append("")
    lines.append("## Field definitions")
    for f in matrix.get("field_definitions") or []:
        lines.append(f"- **{f.get('field_id')}**: {f.get('name','')} — {f.get('definition','')}")
    lines.append("")
    lines.append("## Documents")
    for d in matrix.get("documents") or []:
        lines.append(f"- **{d.get('source_document_id')}**: {d.get('title','')} ({d.get('file','')})")
    lines.append("")
    lines.append("## Comparability checks")
    lines.append("| Axis | Status | Documents | Values | Reason |")
    lines.append("|---|---|---|---|---|")
    for chk in matrix.get("comparability_checks") or []:
        vals = "; ".join(fmt_item(x) for x in (chk.get("values") or []))
        docs = ", ".join(str(x) for x in (chk.get("documents") or []))
        lines.append(f"| {chk.get('axis','')} | {chk.get('status','')} | {docs} | {vals} | {chk.get('reason','')} |")
    lines.append("")
    lines.append("## Synthesis")
    synth = matrix.get("synthesis") or {}
    labels = [
        ("consistent_findings", "Consistent findings"),
        ("partial_consistency", "Partial consistency"),
        ("conflicts", "Conflicts"),
        ("gaps", "Gaps"),
    ]
    for key, title in labels:
        lines.append(f"### {title}")
        val = synth.get(key)
        if isinstance(val, list) and val:
            for item in val:
                lines.append(f"- {fmt_item(item)}")
        elif val:
            lines.append(fmt_item(val))
        else:
            lines.append("- none reported")
        lines.append("")
    lines.append("### Comparability summary")
    lines.append(str(synth.get("comparability_summary", "")))
    lines.append("")
    lines.append("### Quantitative pooling")
    lines.append("" + json.dumps(synth.get("quantitative_pooling"), ensure_ascii=False, indent=2))
    lines.append("")
    lines.append("## Uncertainties")
    for u in matrix.get("uncertainties") or []:
        lines.append(f"- {fmt_item(u)}")
    if not matrix.get("uncertainties"):
        lines.append("- none")
    lines.append("")
    lines.append("## Validation")
    if vreport.get("errors"):
        lines.append("### Errors")
        for e in vreport["errors"]:
            lines.append(f"- {e}")
    if vreport.get("warnings"):
        lines.append("### Warnings")
        for w in vreport["warnings"]:
            lines.append(f"- {w}")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="evidence_matrix.json")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args(argv)

    outp = Path(args.out_dir)
    outp.mkdir(parents=True, exist_ok=True)
    matrix = json.loads(Path(args.input).read_text(encoding="utf-8"))
    vreport, errors, warnings = validate_document(matrix)

    # validation report
    (outp / "validation_report.json").write_text(json.dumps(vreport, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # CSV
    cols = [
        "source_document_id", "field_id", "status", "value", "normalized_value", "unit",
        "quote", "paragraph_id", "page", "table_id", "figure_id", "confidence",
        "context_json", "reason",
    ]
    with (outp / "comparison_matrix.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for cell in matrix.get("cells") or []:
            row = {k: cell.get(k, "") for k in cols if k != "context_json"}
            row["context_json"] = json.dumps(cell.get("context") or {}, ensure_ascii=False)
            row["value"] = "" if cell.get("value") is None else cell.get("value")
            row["normalized_value"] = json.dumps(cell.get("normalized_value"), ensure_ascii=False) if isinstance(cell.get("normalized_value"), (dict, list)) else ("" if cell.get("normalized_value") is None else cell.get("normalized_value"))
            row["reason"] = cell.get("reason", cell.get("noncomparability_reason", ""))
            w.writerow(row)

    # Markdown report
    (outp / "comparison_report.md").write_text(build_markdown(matrix, vreport) + "\n", encoding="utf-8")

    # result.json: preserve existing extra fields, update computed ones
    existing: dict[str, Any] = {}
    res_path = outp / "result.json"
    if res_path.exists():
        try:
            old = json.loads(res_path.read_text(encoding="utf-8"))
            if isinstance(old, dict):
                existing = old
        except Exception:
            existing = {}
    synth = matrix.get("synthesis") or {}
    computed = {
        "case_id": matrix.get("case_id"),
        "status": "completed" if vreport.get("ok") else "partial",
        "summary": synth.get("comparability_summary", ""),
        "field_definitions": matrix.get("field_definitions", []),
        "documents": matrix.get("documents", []),
        "comparability_checks": matrix.get("comparability_checks", []),
        "synthesis": synth,
        "uncertainties": matrix.get("uncertainties", []),
        "sources": matrix.get("documents", []),
        "artifacts": [
            "evidence_matrix.json",
            "comparison_matrix.csv",
            "comparison_report.md",
            "validation_report.json",
        ],
        "validation": {"ok": vreport.get("ok"), "errors": errors, "warnings": warnings},
    }
    result = dict(existing)
    result.update(computed)
    res_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({"ok": vreport.get("ok"), "outputs": [str(outp / x) for x in ["evidence_matrix.json", "comparison_matrix.csv", "comparison_report.md", "validation_report.json", "result.json"]]}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
