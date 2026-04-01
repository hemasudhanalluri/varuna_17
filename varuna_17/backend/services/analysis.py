from __future__ import annotations

from typing import Any

import pandas as pd

try:
    from config import CRITICAL_THRESHOLD_M, SAFE_THRESHOLD_M, WARNING_THRESHOLD_M
except ImportError:
    from backend.config import CRITICAL_THRESHOLD_M, SAFE_THRESHOLD_M, WARNING_THRESHOLD_M


def _classify_status(level: float) -> str:
    if level <= CRITICAL_THRESHOLD_M:
        return "Critical"
    if level <= WARNING_THRESHOLD_M:
        return "Warning"
    return "Safe"


def _trend_direction(change_value: float) -> str:
    if change_value > 0.08:
        return "Rising"
    if change_value < -0.08:
        return "Declining"
    return "Stable"


def _build_alerts(latest: pd.Series, trend_direction: str) -> list[dict[str, str]]:
    alerts: list[dict[str, str]] = []
    level = float(latest["water_level_m"])
    recharge = float(latest["recharge_mm"])
    extraction = float(latest["extraction_mm"])

    if level <= CRITICAL_THRESHOLD_M:
        alerts.append(
            {
                "severity": "critical",
                "title": "Groundwater at critical depth",
                "message": "Immediate recharge intervention is recommended for this monitoring point.",
            }
        )
    elif level <= WARNING_THRESHOLD_M:
        alerts.append(
            {
                "severity": "warning",
                "title": "Groundwater nearing warning threshold",
                "message": "Track pumping rates closely and review recharge opportunities.",
            }
        )

    if extraction - recharge > 6:
        alerts.append(
            {
                "severity": "warning",
                "title": "Extraction exceeds recharge",
                "message": "Withdrawal pressure is higher than the latest recharge estimate.",
            }
        )

    if trend_direction == "Declining":
        alerts.append(
            {
                "severity": "info",
                "title": "Downward level trend detected",
                "message": "Recent readings show a persistent decline in groundwater level.",
            }
        )

    return alerts


def build_dashboard_payload(frame: pd.DataFrame, limit: int = 48) -> dict[str, Any]:
    working = frame.copy()
    working["timestamp"] = pd.to_datetime(working["timestamp"])
    working = working.sort_values("timestamp").reset_index(drop=True)

    latest = working.iloc[-1]
    history = working.tail(limit).copy()
    rolling_window = min(8, len(working))

    rolling_mean = working["water_level_m"].rolling(window=rolling_window).mean().iloc[-1]
    day_reference = working["water_level_m"].iloc[-min(96, len(working))]
    current_level = float(latest["water_level_m"])
    level_change = round(current_level - float(day_reference), 3)
    trend_direction = _trend_direction(level_change)
    status = _classify_status(current_level)
    aquifer_health = max(0.0, min(100.0, ((current_level - CRITICAL_THRESHOLD_M) / (SAFE_THRESHOLD_M - CRITICAL_THRESHOLD_M)) * 100))

    alerts = _build_alerts(latest, trend_direction)

    return {
        "summary": {
            "sensor_id": latest["sensor_id"],
            "latest_timestamp": latest["timestamp"].strftime("%Y-%m-%d %H:%M:%S"),
            "water_level_m": round(current_level, 2),
            "smoothed_level_m": round(float(rolling_mean), 2),
            "status": status,
            "trend": trend_direction,
            "change_last_day_m": level_change,
            "recharge_mm": round(float(latest["recharge_mm"]), 2),
            "extraction_mm": round(float(latest["extraction_mm"]), 2),
            "battery_v": round(float(latest["battery_v"]), 2),
            "temperature_c": round(float(latest["temperature_c"]), 2),
            "aquifer_health_index": round(aquifer_health, 1),
        },
        "thresholds": {
            "safe_m": SAFE_THRESHOLD_M,
            "warning_m": WARNING_THRESHOLD_M,
            "critical_m": CRITICAL_THRESHOLD_M,
        },
        "alerts": alerts,
        "stats": {
            "minimum_level_m": round(float(working["water_level_m"].min()), 2),
            "maximum_level_m": round(float(working["water_level_m"].max()), 2),
            "average_level_m": round(float(working["water_level_m"].mean()), 2),
            "average_recharge_mm": round(float(working["recharge_mm"].mean()), 2),
            "average_extraction_mm": round(float(working["extraction_mm"].mean()), 2),
            "records": int(len(working)),
        },
        "timeseries": {
            "timestamps": history["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S").tolist(),
            "water_level_m": history["water_level_m"].round(2).tolist(),
            "smoothed_level_m": history["water_level_m"].rolling(window=min(6, len(history))).mean().round(2).bfill().tolist(),
            "recharge_mm": history["recharge_mm"].round(2).tolist(),
            "extraction_mm": history["extraction_mm"].round(2).tolist(),
        },
        "latest_readings": working.tail(10).assign(
            timestamp=lambda df: df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
        ).to_dict(orient="records"),
    }
