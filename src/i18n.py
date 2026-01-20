# -*- coding: utf-8 -*-
from __future__ import annotations

DEFAULT_LOCALE = "fr_qc"

LOCALE_LABELS = {"fr_qc": "FR‑QC", "fr": "FR", "en": "EN"}

STRINGS = {
    "fr_qc": {
        "app_title": "CIUSSS MCQ — Opérations & KPI (MVP, données synthétiques)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données (synthétiques)",
            "2) Qualité & définitions",
            "3) Tableau de bord",
            "4) Anomalies & prévision",
            "5) Scénarios (capacité)",
        ],
        "kpi_title": "Aperçu exécutif",
        "download_briefing": "Télécharger — Note de service (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "data_generate": "Régénérer données synthétiques",
        "dq_title": "Contrôles de qualité",
        "dash_arrivals": "Arrivées (horaire)",
        "dash_wait": "Attente moyenne (simulée)",
        "anomaly_title": "Détection d'anomalies (simulée)",
        "forecast_title": "Prévision simple (arrivées)",
        "scenario_title": "Scénario — impact capacité",
        "disclaimer": "IMPORTANT : Ce MVP utilise uniquement des données synthétiques (aucune donnée patient). Les KPI et la simulation servent à illustrer la méthode et doivent être validés sur vos définitions et systèmes.",
        "talk_track": "Ce que tu peux dire",
    },
    "fr": {
        "app_title": "CIUSSS MCQ — Opérations et KPI (MVP, données synthétiques)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données (synthétiques)",
            "2) Qualité et définitions",
            "3) Tableau de bord",
            "4) Anomalies et prévision",
            "5) Scénarios (capacité)",
        ],
        "kpi_title": "Aperçu exécutif",
        "download_briefing": "Télécharger — Note de service (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "data_generate": "Régénérer des données synthétiques",
        "dq_title": "Contrôles de qualité",
        "dash_arrivals": "Arrivées (horaire)",
        "dash_wait": "Attente moyenne (simulée)",
        "anomaly_title": "Détection d'anomalies (simulée)",
        "forecast_title": "Prévision simple (arrivées)",
        "scenario_title": "Scénario — impact capacité",
        "disclaimer": "IMPORTANT : ce MVP utilise uniquement des données synthétiques (aucune donnée patient). Les KPI et la simulation illustrent la méthode et doivent être validés sur vos définitions et systèmes.",
        "talk_track": "Ce que vous pouvez dire",
    },
    "en": {
        "app_title": "CIUSSS MCQ — Operations & KPIs (MVP, synthetic data)",
        "sidebar_language": "Language",
        "sidebar_mode": "Presenter mode (interview)",
        "tabs": [
            "0) Home — interview demo",
            "1) Data (synthetic)",
            "2) Data quality & definitions",
            "3) Dashboard",
            "4) Anomalies & forecast",
            "5) Scenarios (capacity)",
        ],
        "kpi_title": "Executive snapshot",
        "download_briefing": "Download — Briefing note (PDF)",
        "download_pack": "Download — Pack (ZIP)",
        "data_generate": "Regenerate synthetic data",
        "dq_title": "Data quality checks",
        "dash_arrivals": "Arrivals (hourly)",
        "dash_wait": "Average wait (simulated)",
        "anomaly_title": "Anomaly detection (simulated)",
        "forecast_title": "Simple forecast (arrivals)",
        "scenario_title": "Scenario — capacity impact",
        "disclaimer": "IMPORTANT: this MVP uses synthetic data only (no patient data). KPIs and simulation illustrate the approach and must be validated with your definitions and systems.",
        "talk_track": "Talk track",
    },
}


def t(locale: str, key: str):
    loc = locale if locale in STRINGS else DEFAULT_LOCALE
    return STRINGS.get(loc, {}).get(key) or STRINGS["en"].get(key) or key
