#!/usr/bin/env python3
"""Reusable data analysis helpers for research-data-analysis-ledger.

Requires pandas + numpy + scipy; plotting functions additionally require matplotlib.
Import this module from your case-specific /app/work/analysis.py script, or use
it as a reference implementation for the statistical checks required by SKILL.md.
"""
from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd
import numpy as np
from scipy import stats


def load_table(path: str | Path, table: str | None = None, **kwargs: Any) -> pd.DataFrame:
    p = Path(path)
    suf = p.suffix.lower()
    if suf in {".csv", ".tsv"}:
        sep = "\t" if suf == ".tsv" else kwargs.pop("sep", ",")
        return pd.read_csv(p, sep=sep, **kwargs)
    if suf in {".sqlite", ".sqlite3", ".db"}:
        con = sqlite3.connect(p)
        try:
            if table is None:
                tables = pd.read_sql_query("select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name", con)
                if len(tables) != 1:
                    raise ValueError(f"specify table=...; tables={tables['name'].tolist()}")
                table = str(tables.iloc[0, 0])
            return pd.read_sql_query(f'SELECT * FROM "{table}"', con)
        finally:
            con.close()
    if suf in {".xlsx", ".xls"}:
        return pd.read_excel(p, sheet_name=table if table is not None else 0, **kwargs)
    return pd.read_csv(p, **kwargs)


def group_summary(df: pd.DataFrame, group_col: str, value_col: str) -> pd.DataFrame:
    s = df[[group_col, value_col]].copy()
    s[value_col] = pd.to_numeric(s[value_col], errors="coerce")
    rows = []
    for g, part in s.groupby(group_col, dropna=False, sort=False):
        x = part[value_col].dropna()
        rows.append({
            "group": g,
            "n": int(len(x)),
            "missing": int(len(part) - len(x)),
            "mean": float(x.mean()) if len(x) else None,
            "std": float(x.std(ddof=1)) if len(x) >= 2 else None,
            "median": float(x.median()) if len(x) else None,
            "q1": float(x.quantile(0.25)) if len(x) else None,
            "q3": float(x.quantile(0.75)) if len(x) else None,
            "min": float(x.min()) if len(x) else None,
            "max": float(x.max()) if len(x) else None,
        })
    return pd.DataFrame(rows)


def assumption_checks(df: pd.DataFrame, group_col: str, value_col: str) -> dict[str, Any]:
    groups = []
    normality = {}
    for g, part in df[[group_col, value_col]].groupby(group_col, dropna=False):
        x = pd.to_numeric(part[value_col], errors="coerce").dropna().to_numpy(dtype=float)
        groups.append((str(g), x))
        if 3 <= len(x) <= 5000:
            try:
                stat, p = stats.shapiro(x)
                normality[str(g)] = {"test": "Shapiro-Wilk", "n": int(len(x)), "statistic": float(stat), "p": float(p), "normal_5pct": bool(p >= 0.05)}
            except Exception as e:
                normality[str(g)] = {"error": str(e), "n": int(len(x))}
        else:
            normality[str(g)] = {"test": "Shapiro-Wilk", "n": int(len(x)), "note": "not run (n<3 or n>5000)"}
    out: dict[str, Any] = {"normality": normality}
    if len(groups) >= 2:
        try:
            stat, p = stats.levene(*[x for _, x in groups], center="median")
            out["levene"] = {"test": "Levene (median)", "statistic": float(stat), "p": float(p), "equal_variance_5pct": bool(p >= 0.05)}
        except Exception as e:
            out["levene"] = {"error": str(e)}
    return out


def _mean_diff_ci(x: np.ndarray, y: np.ndarray, alpha: float = 0.05) -> tuple[float, float, float]:
    # Welch 95% CI for mean(x)-mean(y)
    nx, ny = len(x), len(y)
    diff = float(np.mean(x) - np.mean(y))
    if nx < 2 or ny < 2:
        return diff, float("nan"), float("nan")
    vx, vy = np.var(x, ddof=1), np.var(y, ddof=1)
    se = math.sqrt(vx / nx + vy / ny)
    df = (vx / nx + vy / ny) ** 2 / ((vx / nx) ** 2 / (nx - 1) + (vy / ny) ** 2 / (ny - 1)) if se > 0 else nx + ny - 2
    tcrit = float(stats.t.ppf(1 - alpha / 2, df))
    return diff, diff - tcrit * se, diff + tcrit * se


def compare_two_groups(df: pd.DataFrame, group_col: str, value_col: str, alpha: float = 0.05) -> dict[str, Any]:
    d = df[[group_col, value_col]].copy()
    d[value_col] = pd.to_numeric(d[value_col], errors="coerce")
    levels = [g for g in d[group_col].dropna().unique()]
    if len(levels) != 2:
        raise ValueError(f"expected 2 groups, got {levels}")
    a = d.loc[d[group_col] == levels[0], value_col].dropna().to_numpy(dtype=float)
    b = d.loc[d[group_col] == levels[1], value_col].dropna().to_numpy(dtype=float)
    if len(a) < 2 or len(b) < 2:
        return {"error": "each group needs >=2 non-missing values", "n": {str(levels[0]): len(a), str(levels[1]): len(b)}}
    ac = assumption_checks(d, group_col, value_col)
    normals = [v.get("normal_5pct") for v in ac.get("normality", {}).values() if "normal_5pct" in v]
    use_welch = all(normals) and ac.get("levene", {}).get("equal_variance_5pct") is True
    t_res = stats.ttest_ind(a, b, equal_var=False)
    mw_res = stats.mannwhitneyu(a, b, alternative="two-sided")
    diff, lo, hi = _mean_diff_ci(a, b, alpha=alpha)
    pooled_sd = math.sqrt(((len(a) - 1) * np.var(a, ddof=1) + (len(b) - 1) * np.var(b, ddof=1)) / (len(a) + len(b) - 2)) if len(a) + len(b) > 2 else float("nan")
    cohen_d = diff / pooled_sd if pooled_sd and not math.isnan(pooled_sd) else float("nan")
    u_stat = float(mw_res.statistic)
    rank_biserial = 2 * u_stat / (len(a) * len(b)) - 1
    return {
        "groups": [str(levels[0]), str(levels[1])],
        "n": {str(levels[0]): int(len(a)), str(levels[1]): int(len(b))},
        "assumptions": ac,
        "recommended_primary": "Welch t-test" if use_welch else "Mann-Whitney U",
        "welch_t": {"statistic": float(t_res.statistic), "p": float(t_res.pvalue), "df": float(t_res.df), "mean_diff": diff, "ci95": [lo, hi], "cohen_d": cohen_d},
        "mann_whitney": {"statistic": u_stat, "p": float(mw_res.pvalue), "rank_biserial": rank_biserial},
    }


def compare_multiple_groups(df: pd.DataFrame, group_col: str, value_col: str, alpha: float = 0.05) -> dict[str, Any]:
    d = df[[group_col, value_col]].copy()
    d[value_col] = pd.to_numeric(d[value_col], errors="coerce")
    groups = []
    names = []
    for g, part in d.groupby(group_col, dropna=False):
        x = part[value_col].dropna().to_numpy(dtype=float)
        if len(x) >= 2:
            names.append(str(g)); groups.append(x)
    if len(groups) < 2:
        return {"error": "need at least two groups with >=2 observations"}
    ac = assumption_checks(d, group_col, value_col)
    anova = stats.f_oneway(*groups)
    kw = stats.kruskal(*groups)
    all_vals = np.concatenate(groups)
    grand = float(np.mean(all_vals))
    ss_between = sum(len(x) * (float(np.mean(x)) - grand) ** 2 for x in groups)
    ss_total = float(np.sum((all_vals - grand) ** 2))
    eta2 = ss_between / ss_total if ss_total > 0 else float("nan")
    n_total = len(all_vals)
    k = len(groups)
    # epsilon squared for Kruskal-Wallis
    H = float(kw.statistic)
    eps2 = max(0.0, (H - k + 1) / (n_total - k)) if n_total > k else float("nan")
    # pairwise Welch + Holm
    pair_rows = []
    for i in range(len(groups)):
        for j in range(i + 1, len(groups)):
            r = stats.ttest_ind(groups[i], groups[j], equal_var=False)
            pair_rows.append({"a": names[i], "b": names[j], "welch_t": float(r.statistic), "p_raw": float(r.pvalue)})
    # Holm adjustment
    m = len(pair_rows)
    order = sorted(range(m), key=lambda i: pair_rows[i]["p_raw"])
    running = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, pair_rows[idx]["p_raw"] * (m - rank))
        running = max(running, adj)
        pair_rows[idx]["p_holm"] = min(1.0, running)
    return {
        "groups": names,
        "n": {name: int(len(x)) for name, x in zip(names, groups)},
        "assumptions": ac,
        "anova": {"statistic": float(anova.statistic), "p": float(anova.pvalue), "eta_squared": eta2},
        "kruskal": {"statistic": H, "p": float(kw.pvalue), "epsilon_squared": eps2},
        "pairwise_welch_holm": pair_rows,
    }


def correlation_analysis(df: pd.DataFrame, x_col: str, y_col: str) -> dict[str, Any]:
    d = df[[x_col, y_col]].apply(pd.to_numeric, errors="coerce").dropna()
    if len(d) < 3:
        return {"error": "need >=3 complete pairs", "n": int(len(d))}
    x = d[x_col].to_numpy(dtype=float)
    y = d[y_col].to_numpy(dtype=float)
    pear = stats.pearsonr(x, y)
    spear = stats.spearmanr(x, y)
    def fisher_ci(r: float, n: int) -> list[float]:
        if n <= 3 or abs(r) >= 1: return [float("nan"), float("nan")]
        z = np.arctanh(r); se = 1 / math.sqrt(n - 3)
        return [float(np.tanh(z - 1.96 * se)), float(np.tanh(z + 1.96 * se))]
    r = float(pear.statistic)
    return {
        "n": int(len(d)),
        "pearson": {"r": r, "p": float(pear.pvalue), "ci95": fisher_ci(r, len(d))},
        "spearman": {"rho": float(spear.statistic), "p": float(spear.pvalue)},
    }


def save_boxplot(df: pd.DataFrame, group_col: str, value_col: str, out_png: str | Path, out_svg: str | Path | None = None, title: str = "") -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = df[[group_col, value_col]].copy()
    d[value_col] = pd.to_numeric(d[value_col], errors="coerce")
    groups = [str(g) for g in d[group_col].dropna().unique()]
    data = [d.loc[d[group_col] == g, value_col].dropna().to_numpy(dtype=float) for g in groups]
    fig, ax = plt.subplots(figsize=(max(4, 1.4 * len(groups) + 2), 4.5))
    ax.boxplot(data, labels=groups, showmeans=True)
    for i, arr in enumerate(data, 1):
        jitter = np.linspace(-0.08, 0.08, len(arr)) if len(arr) else []
        ax.scatter(np.full(len(arr), i) + jitter, arr, alpha=0.55, s=18)
    ax.set_xlabel(group_col); ax.set_ylabel(value_col); ax.set_title(title or f"{value_col} by {group_col}")
    fig.tight_layout()
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=200)
    if out_svg:
        fig.savefig(out_svg)
    plt.close(fig)


def save_scatter(df: pd.DataFrame, x_col: str, y_col: str, out_png: str | Path, out_svg: str | Path | None = None, group_col: str | None = None) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = df.copy()
    d[x_col] = pd.to_numeric(d[x_col], errors="coerce"); d[y_col] = pd.to_numeric(d[y_col], errors="coerce")
    d = d.dropna(subset=[x_col, y_col])
    fig, ax = plt.subplots(figsize=(6, 4.5))
    if group_col and group_col in d.columns:
        for g, part in d.groupby(group_col, dropna=False):
            ax.scatter(part[x_col], part[y_col], alpha=0.65, label=str(g), s=24)
        ax.legend(frameon=False)
    else:
        ax.scatter(d[x_col], d[y_col], alpha=0.65, s=24)
    if len(d) >= 2:
        b, a = np.polyfit(d[x_col], d[y_col], 1)
        xs = np.linspace(d[x_col].min(), d[x_col].max(), 100)
        ax.plot(xs, a + b * xs, color="black", lw=1.5)
    ax.set_xlabel(x_col); ax.set_ylabel(y_col); ax.set_title(f"{y_col} vs {x_col} (n={len(d)})")
    fig.tight_layout()
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=200)
    if out_svg:
        fig.savefig(out_svg)
    plt.close(fig)


def to_builtin(obj: Any) -> Any:
    if isinstance(obj, dict): return {str(k): to_builtin(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)): return [to_builtin(v) for v in obj]
    if isinstance(obj, (np.floating,)): return float(obj)
    if isinstance(obj, (np.integer,)): return int(obj)
    if isinstance(obj, (np.bool_,)): return bool(obj)
    return obj
