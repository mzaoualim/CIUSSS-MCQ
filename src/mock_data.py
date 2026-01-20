# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import datetime, timedelta
import numpy as np
import pandas as pd


def generate_mock_ops(hours: int = 24*28, seed: int = 7) -> pd.DataFrame:
    """Generate synthetic hourly operations data (no patient info)."""
    rng = np.random.default_rng(seed)
    start = datetime.now().replace(minute=0, second=0, microsecond=0) - timedelta(hours=hours)

    ts = [start + timedelta(hours=i) for i in range(hours)]
    # Arrival pattern: daytime higher
    base = np.array([8 + 6*np.sin((t.hour-8)/24*2*np.pi) for t in ts])
    base = np.clip(base, 2, None)
    noise = rng.normal(0, 2.0, size=hours)
    arrivals = np.round(np.clip(base + noise, 0, None)).astype(int)

    staff = np.round(np.clip(4 + 0.25*base + rng.normal(0, 0.7, size=hours), 2, None)).astype(int)
    svc = np.clip(35 + rng.normal(0, 8, size=hours), 15, 80)
    occupancy = np.clip(70 + 10*np.sin((np.arange(hours))/48*2*np.pi) + rng.normal(0, 6, size=hours), 30, 100)

    # Simulated wait: increases with load (arrivals/staff) and occupancy
    load = arrivals / np.maximum(staff, 1)
    wait = np.clip(25 + load*18 + (occupancy-70)*0.6 + rng.normal(0, 6, size=hours), 5, 240)
    lwbs = np.round(np.clip((wait-60)/60, 0, 3) + rng.normal(0, 0.3, size=hours)).astype(int)

    df = pd.DataFrame({
        "timestamp": [t.isoformat(timespec='minutes') for t in ts],
        "arrivals_total": arrivals,
        "staff_on_duty": staff,
        "avg_service_time_min": wait*0 + svc,
        "occupancy_pct": occupancy,
        "avg_wait_min": wait,
        "lwbs_count": lwbs,
    })
    return df
