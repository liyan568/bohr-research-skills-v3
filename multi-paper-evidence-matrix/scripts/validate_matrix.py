#!/usr/bin/env python3
"""Validate a common-field multi-paper evidence matrix JSON.

Checks coverage, evidence anchors, status semantics, mandatory comparability axes,
and guards against quantitative pooling across incompatible conditions.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ALLOWED_CELL_STATUS = {"supported", "not_reported", "unclear", "noncomparable", "conflict", "failed"}
ALLOWED_AXIS_STATUS = {"compatible", "incompatible", "unclear"}
DEFAULT_REQUIRED_AXES = ["task", "metric", "unit", "material", "pollutant", "budget"]
HEX64 = re.compile(r"^[a-f0-9]{64}$")


def nonempty(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return bool(value)
    return True


def has_locator(cell: dict[str, Any]) -> bool:
    return any(nonempty(cell.get(k)) for k in ["paragraph_id", "page", "table_id", "figure_id", "locator", "section"])


def validate_document(data: Any) -> tuple[dict[str, Any], list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        return {"ok": False, "errors": ["root must be a JSON object"]}, ["root must be a JSON object"], []

    if not nonempty(data.get("case_id")):
        errors.append("case_id is required")
    fields = data.get("field_definitions")
    if not isinstance(fields, list) or not fields:
        errors.append("field_definitions must be a non-empty array")
        fields = []
    field_ids: list[str] = []
    required_fields: list[str] = []
    for i, f in enumerate(fields):
        if not isinstance(f, dict):
            errors.append(f"field_definitions[{i}] must be an object")
            continue
        fid = f.get("field_id")
        if not nonempty(fid):
            errors.append(f"field_definitions[{i}].field_id missing")
            continue
        if fid in field_ids:
            errors.append(f"duplicate field_id: {fid}")
        field_ids.append(fid)
        if not nonempty(f.get("definition")):
            warnings.append(f"field {fid}: definition is empty")
        if f.get("required", True) is not False:
            required_fields.append(fid)
    field_set = set(field_ids)

    docs = data.get("documents")
    if not isinstance(docs, list) or not docs:
        errors.append("documents must be a non-empty array")
        docs = []
    doc_ids: list[str] = []
    for i, d in enumerate(docs):
        if not isinstance(d, dict):
            errors.append(f"documents[{i}] must be an object")
            continue
        sid = d.get("source_document_id")
        if not nonempty(sid):
            errors.append(f"documents[{i}].source_document_id missing")
            continue
        if sid in doc_ids:
            errors.append(f"duplicate source_document_id: {sid}")
        doc_ids.append(sid)
        sha = d.get("sha256")
        if sha is not None and (not isinstance(sha, str) or not HEX64.match(sha)):
            warnings.append(f"document {sid}: sha256 is not 64 lowercase hex chars")
    doc_set = set(doc_ids)

    cells = data.get("cells")
    if not isinstance(cells, list) or not cells:
        errors.append("cells must be a non-empty array")
        cells = []
    cell_map: dict[tuple[str, str], dict[str, Any]] = {}
    counts: Counter[str] = Counter()
    for i, c in enumerate(cells):
        if not isinstance(c, dict):
            errors.append(f"cells[{i}] must be an object")
            continue
        sid = c.get("source_document_id")
        fid = c.get("field_id")
        status = c.get("status")
        if sid not in doc_set:
            errors.append(f"cells[{i}]: unknown source_document_id {sid!r}")
        if fid not in field_set:
            errors.append(f"cells[{i}]: unknown field_id {fid!r}")
        if status not in ALLOWED_CELL_STATUS:
            errors.append(f"cells[{i}]: invalid status {status!r}")
            continue
        counts[status] += 1
        key = (sid, fid)
        if key in cell_map:
            errors.append(f"duplicate cell for {sid}/{fid}")
        else:
            cell_map[key] = c

        if status == "supported":
            for k in ["value", "quote", "unit"]:
                if not nonempty(c.get(k)):
                    errors.append(f"cell {sid}/{fid} [supported]: {k} is required")
            if not has_locator(c):
                errors.append(f"cell {sid}/{fid} [supported]: paragraph_id/page/table/figure locator is required")
        elif status == "conflict":
            if not nonempty(c.get("quote")) and not nonempty(c.get("value")):
                errors.append(f"cell {sid}/{fid} [conflict]: value or quote required")
            if not has_locator(c):
                errors.append(f"cell {sid}/{fid} [conflict]: locator is required")
        elif status == "noncomparable":
            if not nonempty(c.get("reason")) and not nonempty(c.get("noncomparability_reason")):
                errors.append(f"cell {sid}/{fid} [noncomparable]: reason is required")
            if nonempty(c.get("value")) and not has_locator(c):
                errors.append(f"cell {sid}/{fid} [noncomparable]: locator required when value is provided")
        else:
            if nonempty(c.get("value")):
                errors.append(f"cell {sid}/{fid} [{status}]: must not carry a value")
        if "confidence" in c and c.get("confidence") is not None:
            conf = c.get("confidence")
            if not isinstance(conf, (int, float)) or isinstance(conf, bool) or not (0 <= float(conf) <= 1):
                errors.append(f"cell {sid}/{fid}: confidence must be within [0,1]")
    for sid in doc_ids:
        for fid in required_fields:
            if (sid, fid) not in cell_map:
                errors.append(f"missing cell for required field: {sid}/{fid}")

    checks = data.get("comparability_checks")
    if not isinstance(checks, list) or not checks:
        errors.append("comparability_checks must be a non-empty array")
        checks = []
    required_axes = data.get("required_comparability_axes")
    if not isinstance(required_axes, list) or not required_axes:
        required_axes = DEFAULT_REQUIRED_AXES
    axes_seen: dict[str, list[dict[str, Any]]] = {}
    for i, chk in enumerate(checks):
        if not isinstance(chk, dict):
            errors.append(f"comparability_checks[{i}] must be object")
            continue
        axis = chk.get("axis")
        if not nonempty(axis):
            errors.append(f"comparability_checks[{i}].axis missing")
            continue
        axes_seen.setdefault(str(axis), []).append(chk)
        if chk.get("status") not in ALLOWED_AXIS_STATUS:
            errors.append(f"comparability check {axis}: invalid status {chk.get('status')!r}")
        if not isinstance(chk.get("documents"), list) or not chk.get("documents"):
            errors.append(f"comparability check {axis}: non-empty documents list required")
        else:
            for did in chk["documents"]:
                if did not in doc_set:
                    errors.append(f"comparability check {axis}: unknown document {did!r}")
        if not nonempty(chk.get("reason")):
            warnings.append(f"comparability check {axis}: reason is empty")
    missing_axes = [a for a in required_axes if a not in axes_seen]
    for a in missing_axes:
        errors.append(f"missing comparability check for required axis: {a}")

    synth = data.get("synthesis")
    if not isinstance(synth, dict):
        errors.append("synthesis object is required")
        synth = {}
    if len(doc_ids) >= 2:
        if not any(nonempty(synth.get(k)) for k in ["consistent_findings", "partial_consistency", "conflicts", "gaps", "comparability_summary"]):
            errors.append("multi-document matrix requires a non-empty synthesis")
        # synthesis should mention at least 2 document IDs somewhere
        blob = json.dumps(synth, ensure_ascii=False)
        if sum(1 for did in doc_ids if did in blob) < 2:
            warnings.append("synthesis does not appear to reference at least two source_document_id values")

    pooling = synth.get("quantitative_pooling") if isinstance(synth, dict) else None
    if isinstance(pooling, dict) and pooling.get("performed") is True:
        pooled = pooling.get("documents")
        if not isinstance(pooled, list) or len(pooled) < 2:
            errors.append("quantitative_pooling.performed=true requires at least two documents")
        else:
            for did in pooled:
                if did not in doc_set:
                    errors.append(f"quantitative_pooling references unknown document {did!r}")
            if not nonempty(pooling.get("method")):
                errors.append("quantitative_pooling.performed=true requires method")
            # Guard against pooling across an explicitly incompatible required axis.
            for axis, chks in axes_seen.items():
                for chk in chks:
                    if chk.get("status") != "incompatible":
                        continue
                    cdocs = set(chk.get("documents") or [])
                    if cdocs.intersection(set(pooled)):
                        errors.append(f"quantitative pooling includes documents from incompatible axis {axis}: {sorted(cdocs.intersection(set(pooled)))}")
    elif isinstance(pooling, dict) and pooling.get("performed") is False and not nonempty(pooling.get("reason")):
        warnings.append("quantitative_pooling.performed=false without reason")

    expected = len(doc_ids) * len(required_fields)
    report = {
        "ok": not errors,
        "case_id": data.get("case_id"),
        "documents": len(doc_ids),
        "required_fields": len(required_fields),
        "expected_cells": expected,
        "provided_cells": len(cells),
        "cell_status_counts": dict(counts),
        "required_axes": required_axes,
        "missing_axes": missing_axes,
        "errors": errors,
        "warnings": warnings,
    }
    return report, errors, warnings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate a multi-paper evidence matrix JSON")
    ap.add_argument("--input", required=True)
    ap.add_argument("--report", help="optional report output path")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failure")
    args = ap.parse_args(argv)
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    except Exception as e:
        report = {"ok": False, "errors": [f"cannot read JSON: {e}"], "warnings": []}
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2
    report, errors, warnings = validate_document(data)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    print(text)
    if args.report:
        rp = Path(args.report)
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(text + "\n", encoding="utf-8")
    if errors:
        return 1
    if args.strict and warnings:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
