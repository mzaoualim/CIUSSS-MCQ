# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Dict
import pandas as pd


def required_columns():
    return [
        "timestamp",
        "arrivals_total",
        "staff_on_duty",
        "avg_service_time_min",
        "occupancy_pct",
        "avg_wait_min",
        "lwbs_count",
    ]


def field_specs() -> Dict[str, str]:
    return {
        "timestamp": "Heure (ISO)",
        "arrivals_total": "Arrivées (total)",
        "staff_on_duty": "Personnel en poste",
        "avg_service_time_min": "Temps service moyen (min)",
        "occupancy_pct": "Occupation (%)",
        "avg_wait_min": "Attente moyenne (min, simulée)",
        "lwbs_count": "Partis sans être vus (simulé)",
    }


def standardize_columns(df: pd.DataFrame):
    if df is None:
        return pd.DataFrame(), {}
    out = df.copy()
    out.columns = [str(c).strip() for c in out.columns]
    return out, {}
