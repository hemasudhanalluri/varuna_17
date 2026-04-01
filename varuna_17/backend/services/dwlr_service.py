from __future__ import annotations

import math
from datetime import timedelta

import pandas as pd

try:
    from config import DATA_DIR, DATA_FILE, DEFAULT_SENSOR_ID, SAMPLE_POINTS, SIMULATION_STEP_MINUTES
except ImportError:
    from backend.config import DATA_DIR, DATA_FILE, DEFAULT_SENSOR_ID, SAMPLE_POINTS, SIMULATION_STEP_MINUTES


class DWLRService:
    def __init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.data_file = DATA_FILE
        if not self.data_file.exists():
            dataset = self._generate_seed_dataset()
            dataset.to_csv(self.data_file, index=False)

    def _generate_seed_dataset(self) -> pd.DataFrame:
        end_time = pd.Timestamp.now().floor("15min")
        start_time = end_time - timedelta(minutes=SIMULATION_STEP_MINUTES * (SAMPLE_POINTS - 1))
        timestamps = pd.date_range(start=start_time, periods=SAMPLE_POINTS, freq=f"{SIMULATION_STEP_MINUTES}min")

        rows: list[dict[str, float | str]] = []
        for index, timestamp in enumerate(timestamps):
            seasonal_wave = math.sin(index / 11) * 1.1
            recharge_pulse = max(0.0, math.sin(index / 8.5) * 6.5 + 4.5)
            extraction_cycle = 7.8 + math.cos(index / 6.2) * 2.7
            water_level = 11.8 + seasonal_wave + (recharge_pulse * 0.08) - (extraction_cycle * 0.07)
            battery_v = 12.2 - ((index % 30) * 0.015)
            temperature_c = 24.0 + math.sin(index / 14) * 3.4

            rows.append(
                {
                    "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                    "sensor_id": DEFAULT_SENSOR_ID,
                    "water_level_m": round(water_level, 2),
                    "recharge_mm": round(recharge_pulse, 2),
                    "extraction_mm": round(extraction_cycle, 2),
                    "temperature_c": round(temperature_c, 2),
                    "battery_v": round(battery_v, 2),
                }
            )

        return pd.DataFrame(rows)

    def get_dataset(self) -> pd.DataFrame:
        frame = pd.read_csv(self.data_file)
        frame["timestamp"] = pd.to_datetime(frame["timestamp"])
        return frame.sort_values("timestamp").reset_index(drop=True)

    def simulate_new_reading(self) -> dict[str, float | str]:
        frame = self.get_dataset()
        latest = frame.iloc[-1]
        next_timestamp = latest["timestamp"] + timedelta(minutes=SIMULATION_STEP_MINUTES)
        next_index = len(frame)

        recharge = max(0.0, float(latest["recharge_mm"]) + math.sin(next_index / 4.8) * 1.4 - 0.3)
        extraction = max(1.5, float(latest["extraction_mm"]) + math.cos(next_index / 5.7) * 1.1)
        drift = math.sin(next_index / 9.5) * 0.18
        new_level = float(latest["water_level_m"]) + (recharge * 0.045) - (extraction * 0.05) + drift
        new_level = max(7.6, min(14.8, new_level))
        temperature = 24.5 + math.sin(next_index / 10.5) * 3.1
        battery_v = max(10.8, float(latest["battery_v"]) - 0.01 + math.cos(next_index / 12) * 0.015)

        new_row = {
            "timestamp": next_timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "sensor_id": DEFAULT_SENSOR_ID,
            "water_level_m": round(new_level, 2),
            "recharge_mm": round(recharge, 2),
            "extraction_mm": round(extraction, 2),
            "temperature_c": round(temperature, 2),
            "battery_v": round(battery_v, 2),
        }

        pd.concat([frame, pd.DataFrame([new_row])], ignore_index=True).to_csv(self.data_file, index=False)
        return new_row
