#!/usr/bin/env python3
"""Deterministic warning-oriented helper for Discussion drafting prevention.

Usage:
  python check_discussion.py --case /input/case.json --draft /app/output/discussion.md [--report /app/work/check_report.json]

It does not judge scientific correctness. It checks format, length target,
numeric tokens from evidence materials, and prompts for outline/hedging review.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

NUM_RE = re.compile(r"\d+(?:\.\d+)?")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
RANGE_RE = re.compile(r"(\d{2,4})\s*[—–\-~～至到]\s*(\d{2,4})\s*字")
EMPTY_HEDGES = [
    "由于各种原因", "可能还存在许多未知因素", "可能存在许多未知因素",
    "可能还存在其他因素", "可能存在其他因素", "结果仅供参考",
    "尚需进一步深入研究", "仍需进一步深入研究", "有待进一步研究",
]
OVERCLAIM_TERMS = ["证明", "充分说明", "完全排除", "首次"]
LIST_LINE_RE = re.compile(r"^\s*(?:[-*•]|\d+[.、])\s+")


def candidate_roots(case_path: Path, case: dict[str, Any]) -> list[Path]:
    roots = []
    mb = case.get("material_base")
    if isinstance(mb, str) and mb.strip() and not any(x in mb for x in ["相对", "relative"]):
        p = Path(mb)
        if p.is_dir():
            roots.append(p)
    roots += [case_path.parent, Path("/input"), Path("/app/input"), Path("/app/work"), Path.cwd()]
    out = []
    seen = set()
    for r in roots:
        key = str(r)
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def find_materials(case_path: Path, case: dict[str, Any]) -> tuple[list[Path], list[str]]:
    raw = case.get("materials") or case.get("material_files") or []
    if isinstance(raw, str):
        raw = [raw]
    roots = candidate_roots(case_path, case)
    found: list[Path] = []
    missing: list[str] = []
    for item in raw:
        s = str(item).strip()
        if not s:
            continue
        p = Path(s)
        cands: list[Path] = []
        if p.is_absolute():
            cands.append(p)
        else:
            for root in roots:
                cands.append(root / p)
                if not s.startswith("materials/"):
                    cands.append(root / "materials" / p.name)
                cands.append(root / p.name)
        hit = next((c for c in cands if c.exists() and c.is_file()), None)
        if hit is None:
            missing.append(s)
        else:
            rp = hit.resolve()
            if rp not in [x.resolve() for x in found]:
                found.append(hit)
    for root in [case_path.parent / "materials", case_path.parent, Path("/input/materials"), Path("/app/input/materials")]:
        if root.is_dir():
            for name in ["evidence.json", "evidence.md", "outline.md"]:
                p = root / name
                if p.exists() and p.is_file() and p.resolve() not in [x.resolve() for x in found]:
                    found.append(p)
    return found, missing


def read_text_materials(paths: list[Path]) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in paths:
        try:
            out[str(p)] = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            out[str(p)] = ""
    return out


def extract_numbers(text: str) -> list[str]:
    vals = []
    for m in NUM_RE.finditer(text):
        v = m.group(0)
        if v not in vals:
            vals.append(v)
    return vals


def number_in_text(num: str, text: str) -> bool:
    return re.search(r"(?<![0-9])" + re.escape(num) + r"(?![0-9])", text) is not None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check a Discussion draft against evidence and formatting constraints")
    ap.add_argument("--case", required=True)
    ap.add_argument("--draft", required=True, help="draft .md/.txt path, or - for stdin")
    ap.add_argument("--report", help="optional JSON report output path")
    args = ap.parse_args(argv)

    case_path = Path(args.case).resolve()
    case = json.loads(case_path.read_text(encoding="utf-8"))
    if args.draft == "-":
        draft = sys.stdin.read()
    else:
        draft = Path(args.draft).read_text(encoding="utf-8", errors="replace")

    materials, missing = find_materials(case_path, case)
    material_texts = read_text_materials(materials)
    evidence_texts = [txt for path, txt in material_texts.items() if "evidence" in Path(path).name.lower()]
    outline_texts = [txt for path, txt in material_texts.items() if "outline" in Path(path).name.lower()]
    evidence_all = "\n".join(evidence_texts)
    outline_all = "\n".join(outline_texts)

    task_text = "\n".join(str(case.get(k, "")) for k in ["task", "instruction", "request", "prompt"])
    rng_m = RANGE_RE.search(task_text + "\n" + json.dumps(case, ensure_ascii=False))
    target_range = [int(rng_m.group(1)), int(rng_m.group(2))] if rng_m else None

    cjk_count = len(CJK_RE.findall(draft))
    nonspace_count = len(re.sub(r"\s+", "", draft))
    warnings: list[str] = []
    errors: list[str] = []

    if not draft.strip():
        errors.append("draft is empty")
    if draft.lstrip().startswith(("{", "[")):
        errors.append("draft looks like JSON; main response must be Discussion prose only")
    if (chr(96) * 3) in draft:
        errors.append("draft contains a fenced code block; main response must be prose only")
    if re.search(r"(?m)^\s*\|.*\|\s*$", draft) and re.search(r"(?m)^\s*\|?\s*:?-{3,}", draft):
        errors.append("draft contains a Markdown table; no source/self-evaluation table in main response")
    for term in ["自评表", "来源表", "修改说明"]:
        if term in draft:
            warnings.append(f"draft contains output-like meta term: {term}")

    if target_range:
        lo, hi = target_range
        if cjk_count < lo or cjk_count > hi:
            warnings.append(f"Chinese-character count {cjk_count} outside target range {lo}-{hi} (editorial target, not a hard failure)")
        if nonspace_count < lo or nonspace_count > hi:
            warnings.append(f"non-space character count {nonspace_count} outside target range {lo}-{hi}")

    exp_nums = extract_numbers(evidence_all)
    missing_nums = [n for n in exp_nums if not number_in_text(n, draft)] if exp_nums else []
    if not evidence_texts:
        warnings.append("no evidence material found or resolved; numeric checks skipped")
    if missing_nums:
        warnings.append("numeric tokens present in evidence but absent from draft: " + ", ".join(missing_nums[:40]))

    for phrase in EMPTY_HEDGES:
        if phrase in draft:
            warnings.append(f"possible empty defensive phrase: {phrase}")
    for term in OVERCLAIM_TERMS:
        if term in draft:
            warnings.append(f"overclaim term requires evidence-level review: {term}")

    open_q_lines = []
    for line in outline_all.splitlines():
        s = line.strip(" -*\t")
        if not s:
            continue
        if any(k in s for k in ["待核实", "是否", "会不会", "可能", "也许", "尚不清楚", "?", "？"]):
            open_q_lines.append(s[:300])
    if open_q_lines:
        warnings.append("outline contains open-question/uncertain items; verify none was written as a fact or defect (see report)")

    if re.search(r"(无显著|非显著|无统计学|not significant|non-significant)", evidence_all, re.I):
        if re.search(r"(没有差异|无差异|等效|no difference|equivalent)", draft, re.I):
            warnings.append("evidence mentions non-significance; draft contains equivalent/no-difference wording — verify not equating non-significance with equivalence")

    list_lines = [ln for ln in draft.splitlines() if LIST_LINE_RE.match(ln)]
    if len(list_lines) >= 2:
        warnings.append(f"draft has {len(list_lines)} list-like lines; target genre is continuous Discussion prose")

    report = {
        "ok": not errors,
        "case_file": str(case_path),
        "found_materials": [str(p) for p in materials],
        "missing_materials": missing,
        "target_character_range": target_range,
        "chinese_char_count": cjk_count,
        "nonspace_char_count": nonspace_count,
        "evidence_number_count": len(exp_nums),
        "missing_evidence_numbers": missing_nums,
        "outline_open_question_lines": open_q_lines[:30],
        "errors": errors,
        "warnings": warnings,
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
