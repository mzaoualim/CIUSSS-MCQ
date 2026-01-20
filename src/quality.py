# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date
from typing import List, Tuple
import pandas as pd

from .schema import required_columns


def run_quality_checks(df: pd.DataFrame, as_of: date | None = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
    issues: List[dict] = []
    n = len(df)

    missing_cols = [c for c in required_columns() if c not in df.columns]
    for c in missing_cols:
        issues.append({"issue": f"Missing required column: {c}", "severity": "Critical", "count": n})

    # Basic numeric bounds
    if "occupancy_pct" in df.columns:
        occ = pd.to_numeric(df["occupancy_pct"], errors="coerce")
        bad = (occ < 0) | (occ > 100)
        if bad.any():
            issues.append({"issue": "occupancy_pct outside 0..100", "severity": "High", "count": int(bad.sum())})

    for c in ["arrivals_total", "staff_on_duty", "avg_wait_min", "lwbs_count"]:
        if c in df.columns:
            x = pd.to_numeric(df[c], errors="coerce")
            bad = x < 0
            if bad.any():
                issues.append({"issue": f"{c} has negative values", "severity": "High", "count": int(bad.sum())})

    summary = pd.DataFrame([
        {
            "rows": n,
            "completeness": round(1 - (df[required_columns()].isna().sum().sum() / (n*len(required_columns())) if n else 0), 3) if all(c in df.columns for c in required_columns()) else 0,
            "issues": len(issues),
        }
    ])

    return summary, pd.DataFrame(issues)
