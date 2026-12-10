"""Map the microinverter's live points (pNN) to the history columns. Run in DAYLIGHT:

    uv run python scripts/map_points.py            # 3 polls, 60 s apart

Prints every non-null point with its values and a guess (voltage / current / power / energy / temperature)
based on value ranges seen in the 2026 history (PV voltage 17-36 V, current 0-15 A, power per input 0-453 W,
total 0-903 W). Put the chosen ids in .env as SUNGROW_POINT_IDS and record the mapping in docs/data-dictionary.md.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from solarskies.stream.sungrow import SungrowClient  # noqa: E402

PS_KEY = "1730443_55_1_1"


def guess(values: list[float]) -> str:
    v = max(abs(x) for x in values)
    if 15 <= v <= 60:
        return "voltage V (PV1/PV2) or temperature °C"
    if 0 < v < 16:
        return "current A (PV1/PV2)"
    if 50 <= v <= 1100:
        return "power W (PV1/PV2/total)"
    if v > 1100:
        return "energy (Wh/kWh counter) or grid value"
    return "?"


def main() -> None:
    client = SungrowClient()
    seen: dict[str, list[float]] = {}
    for i in range(3):
        point = client.realtime(PS_KEY, ["13003", "13119"])[0]
        print(f"poll {i + 1}: device_time={point.get('device_time')} fault_status={point.get('dev_fault_status')}")
        for k, v in point.items():
            if k.startswith("p") and k[1:].isdigit() and v not in (None, ""):
                try:
                    seen.setdefault(k, []).append(float(v))
                except (TypeError, ValueError):
                    seen.setdefault(k, [])
        if i < 2:
            time.sleep(60)
    if not seen:
        print("all points are null: the inverter is offline (night). Run again in daylight.")
        return
    for k in sorted(seen, key=lambda x: int(x[1:])):
        vals = seen[k]
        print(f"  {k:<6} {vals!s:<40} {guess(vals) if vals else 'non-numeric'}")


if __name__ == "__main__":
    main()
