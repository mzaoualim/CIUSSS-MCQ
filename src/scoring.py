# -*- coding: utf-8 -*-
from __future__ import annotations

import numpy as np
import pandas as pd


def score_pressure(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    arrivals = pd.to_numeric(out.get("arrivals_total"), errors="coerce").fillna(0)
    staff = pd.to_numeric(out.get("staff_on_duty"), errors="coerce").fillna(1)
    svc = pd.to_numeric(out.get("avg_service_time_min"), errors="coerce").fillna(35)
    occ = pd.to_numeric(out.get("occupancy_pct"), errors="coerce").fillna(70)

    load = arrivals / np.maximum(staff, 1)
    raw = 20 + load*18 + (svc-35)*0.4 + (occ-70)*0.6
    score = np.clip(raw, 0, 100)

    out["pressure_score"] = score.round(1)
    out["pressure_tier"] = pd.cut(score, bins=[-1, 30, 55, 75, 200], labels=["Faible", "Moyen", "Élevé", "Critique"]).astype(str)
    return out


def detect_anomalies(df: pd.DataFrame, z: float = 2.5) -> pd.DataFrame:
    out = df.copy()
    a = pd.to_numeric(out.get("arrivals_total"), errors="coerce")
    w = pd.to_numeric(out.get("avg_wait_min"), errors="coerce")
    out["arrivals_z"] = (a - a.mean()) / (a.std() if a.std() else 1)
    out["wait_z"] = (w - w.mean()) / (w.std() if w.std() else 1)
    out["anomaly_flag"] = (out["arrivals_z"].abs() > z) | (out["wait_z"].abs() > z)
    return out


def simple_forecast_next_hours(df: pd.DataFrame, horizon: int = 24) -> pd.DataFrame:
    # naive forecast: last 7 days same hour average
    out = df.copy()
    out["timestamp_dt"] = pd.to_datetime(out["timestamp"], errors="coerce")
    out = out.dropna(subset=["timestamp_dt"]).sort_values("timestamp_dt")
    out["hour"] = out["timestamp_dt"].dt.hour

    hist = out.tail(24*7)
    by_hour = hist.groupby("hour")["arrivals_total"].mean().to_dict()
    last = out["timestamp_dt"].max()
    future = []
    for i in range(1, horizon+1):
        t = last + pd.Timedelta(hours=i)
        future.append({"timestamp": t.isoformat(timespec='minutes'), "arrivals_forecast": float(by_hour.get(t.hour, hist["arrivals_total"].mean()))})
    return pd.DataFrame(future)
