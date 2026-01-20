# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date
import pandas as pd
import altair as alt
import streamlit as st

from src.i18n import DEFAULT_LOCALE, LOCALE_LABELS, t
from src.mock_data import generate_mock_ops
from src.schema import field_specs, standardize_columns
from src.quality import run_quality_checks
from src.scoring import score_pressure, detect_anomalies, simple_forecast_next_hours
from src.reporting import build_audit_trail, audit_trail_to_bytes, dataframe_to_csv_bytes, make_zip_bytes, make_pdf_briefing_note


APP_ID = "ciusss"
SCORING_VERSION = "v0.1"


def k(page: str, name: str) -> str:
    return f"{APP_ID}__{page}__{name}"


def main():
    st.set_page_config(page_title="CIUSSS Ops MVP", layout="wide")

    locale = st.sidebar.selectbox(
        t(DEFAULT_LOCALE, "sidebar_language"),
        options=list(LOCALE_LABELS.keys()),
        format_func=lambda x: LOCALE_LABELS.get(x, x),
        index=list(LOCALE_LABELS.keys()).index(DEFAULT_LOCALE),
        key=k("sidebar", "locale"),
    )
    presenter = st.sidebar.toggle(t(locale, "sidebar_mode"), value=True, key=k("sidebar", "presenter"))

    st.title(t(locale, "app_title"))
    st.info(t(locale, "disclaimer"))

    tabs = st.tabs(t(locale, "tabs"))

    if "df_raw" not in st.session_state:
        st.session_state["df_raw"] = generate_mock_ops(hours=24*28, seed=7)
        st.session_state["data_source"] = "synthetic"

    df_raw = st.session_state["df_raw"]
    df, _ = standardize_columns(df_raw)
    df_scored = score_pressure(df)

    # Home
    with tabs[0]:
        st.subheader(t(locale, "kpi_title"))
        arrivals = pd.to_numeric(df_scored["arrivals_total"], errors="coerce").fillna(0)
        wait = pd.to_numeric(df_scored["avg_wait_min"], errors="coerce").fillna(0)
        lwbs = pd.to_numeric(df_scored["lwbs_count"], errors="coerce").fillna(0)
        pressure = pd.to_numeric(df_scored["pressure_score"], errors="coerce").fillna(0)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Arrivées (moy/h)", f"{arrivals.mean():.1f}")
        c2.metric("Attente (moy)", f"{wait.mean():.0f} min")
        c3.metric("LWBS (moy)", f"{lwbs.mean():.2f}")
        c4.metric("Score pression (moy)", f"{pressure.mean():.1f}")

        note_title = "Note de service — KPI & opérations" if locale != "en" else "Briefing note — KPIs & operations"
        note_sub = "Démo MVP (données synthétiques) — fiabilité KPI, anomalies et scénarios." if locale != "en" else "MVP demo (synthetic data) — KPI reliability, anomalies and scenarios."
        kpis = {
            "Arrivées moy/h": f"{arrivals.mean():.1f}",
            "Attente moyenne": f"{wait.mean():.0f} min",
            "LWBS moyen": f"{lwbs.mean():.2f}",
            "Score pression": f"{pressure.mean():.1f}",
        }
        pdf = make_pdf_briefing_note(
            locale=locale,
            title=note_title,
            subtitle=note_sub,
            as_of=f"Date: {date.today().isoformat()}",
            kpis=kpis,
            top_actions=[("Valider définitions KPI", 1), ("Automatiser exports (audit-ready)", 1)],
            plan_30_60_90=[
                ("30 jours" if locale != "en" else "30 days", ["Dictionnaire de données", "Contrôles qualité", "KPI stables"]),
                ("60 jours" if locale != "en" else "60 days", ["Alertes anomalies", "Tableaux de bord récurrents"]),
                ("90 jours" if locale != "en" else "90 days", ["Prévision + scénarios", "Amélioration continue"]),
            ],
            disclaimer=t(locale, "disclaimer"),
        )

        cA, cB = st.columns([1, 1])
        with cA:
            st.download_button(t(locale, "download_briefing"), data=pdf, file_name=("ciusss_note.pdf" if locale != "en" else "ciusss_briefing.pdf"), mime="application/pdf", key=k("home", "brief"))

        audit = build_audit_trail(
            dataset_source=st.session_state.get("data_source", "unknown"),
            n_rows=len(df_scored),
            columns=list(df_scored.columns),
            scoring_version=SCORING_VERSION,
            params={"hours": len(df_scored)},
        )
        pack = make_zip_bytes({
            "ops_scored.csv": dataframe_to_csv_bytes(df_scored),
            "audit_trail.json": audit_trail_to_bytes(audit),
        })
        with cB:
            st.download_button(t(locale, "download_pack"), data=pack, file_name="ciusss_pack.zip", mime="application/zip", key=k("home", "pack"))

        if presenter:
            st.info(f"**{t(locale,'talk_track')}**: Je mets l'accent sur la gouvernance (définitions, contrôles, traçabilité) avant d'ajouter des modèles de prévision.")

    # Data
    with tabs[1]:
        st.subheader("Data")
        if st.button(t(locale, "data_generate"), key=k("data", "regen")):
            st.session_state["df_raw"] = generate_mock_ops(hours=24*28, seed=7)
            st.session_state["data_source"] = "synthetic"
            st.rerun()
        st.dataframe(df_scored.head(50), use_container_width=True)

    # Quality
    with tabs[2]:
        st.subheader(t(locale, "dq_title"))
        summary, issues = run_quality_checks(df_scored)
        st.dataframe(summary, use_container_width=True)
        st.dataframe(issues if not issues.empty else pd.DataFrame([{ "issue": "—", "severity": "—", "count": 0 }]), use_container_width=True)

        specs = field_specs()
        st.markdown("### Dictionnaire")
        st.dataframe(pd.DataFrame([{ "field": k, "desc": v } for k, v in specs.items()]), use_container_width=True)

    # Dashboard
    with tabs[3]:
        st.subheader(t(locale, "dash_arrivals"))
        df_plot = df_scored.copy()
        df_plot["timestamp_dt"] = pd.to_datetime(df_plot["timestamp"], errors="coerce")
        df_plot = df_plot.dropna(subset=["timestamp_dt"]).sort_values("timestamp_dt")

        chart1 = alt.Chart(df_plot).mark_line().encode(
            x=alt.X("timestamp_dt:T", title=""),
            y=alt.Y("arrivals_total:Q", title="arrivals"),
            tooltip=["timestamp_dt:T", "arrivals_total:Q", "staff_on_duty:Q"]
        ).properties(height=260)
        st.altair_chart(chart1, use_container_width=True)

        st.subheader(t(locale, "dash_wait"))
        chart2 = alt.Chart(df_plot).mark_line().encode(
            x=alt.X("timestamp_dt:T", title=""),
            y=alt.Y("avg_wait_min:Q", title="wait (min)"),
            tooltip=["timestamp_dt:T", "avg_wait_min:Q", "occupancy_pct:Q"]
        ).properties(height=260)
        st.altair_chart(chart2, use_container_width=True)

    # Anomalies & forecast
    with tabs[4]:
        st.subheader(t(locale, "anomaly_title"))
        z = st.slider("Z threshold", min_value=1.5, max_value=4.0, value=2.5, step=0.1, key=k("anom", "z"))
        df_anom = detect_anomalies(df_scored, z=z)
        st.dataframe(df_anom[df_anom["anomaly_flag"]].tail(50), use_container_width=True, height=260)

        st.subheader(t(locale, "forecast_title"))
        h = st.slider("Horizon (hours)", min_value=12, max_value=96, value=24, step=12, key=k("forecast", "h"))
        fc = simple_forecast_next_hours(df_scored, horizon=h)
        st.dataframe(fc.head(30), use_container_width=True)

    # Scenario
    with tabs[5]:
        st.subheader(t(locale, "scenario_title"))
        base_staff = float(pd.to_numeric(df_scored["staff_on_duty"], errors="coerce").mean())
        base_arrivals = float(pd.to_numeric(df_scored["arrivals_total"], errors="coerce").mean())
        svc = float(pd.to_numeric(df_scored["avg_service_time_min"], errors="coerce").mean())

        staff_factor = st.slider("Staff factor", 0.6, 1.5, 1.0, 0.05, key=k("scenario", "stafff"))
        demand_factor = st.slider("Demand factor", 0.6, 1.5, 1.0, 0.05, key=k("scenario", "demf"))

        staff = max(1.0, base_staff*staff_factor)
        arrivals = max(0.0, base_arrivals*demand_factor)
        load = arrivals / staff
        predicted_wait = max(5.0, 20 + load*18 + (svc-35)*0.4)

        c1, c2, c3 = st.columns(3)
        c1.metric("Staff (avg)", f"{staff:.1f}")
        c2.metric("Arrivals (avg)", f"{arrivals:.1f}")
        c3.metric("Predicted wait", f"{predicted_wait:.0f} min")


if __name__ == "__main__":
    main()
