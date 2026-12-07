"""
Circle of Doom — export a race from FastF1 to race.json

Usage (on your own machine):
    pip install fastf1
    python export_race.py 2026 "Las Vegas" race.json

Then drag & drop the resulting race.json onto the circle of doom page.
"""
import json
import math
import sys

import fastf1

YEAR = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
GP = sys.argv[2] if len(sys.argv) > 2 else "Las Vegas"
OUT = sys.argv[3] if len(sys.argv) > 3 else "race.json"

# FastF1 track status codes -> our names
STATUS = {"1": "GREEN", "2": "YELLOW", "4": "SC", "5": "RED", "6": "VSC", "7": "VSC"}


def secs(td):
    """pandas Timedelta -> seconds (float) or None."""
    if td is None or (isinstance(td, float) and math.isnan(td)):
        return None
    try:
        v = td.total_seconds()
    except AttributeError:
        return None
    return None if math.isnan(v) else round(v, 3)


fastf1.Cache.enable_cache(".fastf1_cache")
session = fastf1.get_session(YEAR, GP, "R")
session.load(laps=True, telemetry=False, weather=True, messages=True)

laps = session.laps
t0 = laps["LapStartTime"].min()  # race start = time zero

drivers = []
for _, r in session.results.iterrows():
    color = str(r.get("TeamColor") or "888888")
    drivers.append({
        "code": r["Abbreviation"],
        "name": r["FullName"],
        "team": r["TeamName"],
        "color": "#" + color.lstrip("#"),
        "status": r.get("Status", ""),
    })

out_laps = {}
dnf = {}
for d in drivers:
    code = d["code"]
    dl = laps.pick_drivers(code).sort_values("LapNumber")
    rows = []
    for _, l in dl.iterrows():
        start = secs(l["LapStartTime"] - t0)
        end = secs(l["Time"] - t0)
        if start is None or end is None:
            continue
        rows.append({
            "lap": int(l["LapNumber"]),
            "start": start,
            "time": round(end - start, 3),
            "compound": (str(l["Compound"])[:1] if isinstance(l["Compound"], str) else "?"),
            "tyreAge": int(l["TyreLife"]) if not math.isnan(l["TyreLife"]) else None,
            "pitIn": secs(l["PitInTime"]) is not None,
            "pitOut": secs(l["PitOutTime"]) is not None,
        })
    out_laps[code] = rows
    finished = str(d["status"]).startswith(("Finished", "+"))
    if rows and not finished and int(rows[-1]["lap"]) < int(laps["LapNumber"].max()):
        dnf[code] = rows[-1]["start"] + rows[-1]["time"]

track_status = []
for _, s in session.track_status.iterrows():
    track_status.append({"t": secs(s["Time"] - t0), "status": STATUS.get(str(s["Status"]), "GREEN")})

weather = []
for _, w in session.weather_data.iterrows():
    weather.append({"t": secs(w["Time"] - t0), "rain": bool(w["Rainfall"]), "trackTemp": float(w["TrackTemp"])})

race = {
    "meta": {
        "name": f"{session.event['EventName']} {YEAR}",
        "totalLaps": int(laps["LapNumber"].max()),
        "pitLane": 17.3,   # adjust per circuit
        "pitStop": 3.0,
        "pitLossSCFactor": 0.55,
        "demo": False,
    },
    "drivers": drivers,
    "laps": out_laps,
    "trackStatus": track_status,
    "weather": weather,
    "dnf": dnf,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(race, f, ensure_ascii=False)
print(f"Saved: {OUT}  ({len(drivers)} drivers, {race['meta']['totalLaps']} laps)")
