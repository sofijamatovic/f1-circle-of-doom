"""Generates a DEMO race.json following the rough LV 2026 storyline (simulated, not real timing)."""
import json, random
random.seed(7)

LAPS, BASE = 50, 95.6
PIT_LANE, PIT_STOP = 17.3, 3.0
SC1 = range(19, 27)          # SC laps 19-26
SC2 = range(48, 51)          # late SC
TEAMS = [  # team, colour, drivers (code, name, pace offset)
 ("Red Bull", "#3671C6", [("VER","Max Verstappen",0.00),("HAD","Isack Hadjar",0.55)]),
 ("Mercedes", "#00D7B6", [("RUS","George Russell",0.02),("ANT","Kimi Antonelli",0.06)]),
 ("McLaren", "#FF8000", [("NOR","Lando Norris",0.18),("PIA","Oscar Piastri",0.22)]),
 ("Ferrari", "#E8002D", [("LEC","Charles Leclerc",0.30),("HAM","Lewis Hamilton",0.34)]),
 ("Alpine", "#0093CC", [("GAS","Pierre Gasly",0.45),("COL","Franco Colapinto",0.52)]),
 ("Racing Bulls", "#6692FF", [("LIN","Arvid Lindblad",0.40),("LAW","Liam Lawson",0.60)]),
 ("Aston Martin", "#229971", [("ALO","Fernando Alonso",0.58),("STR","Lance Stroll",0.75)]),
 ("Williams", "#64C4FF", [("SAI","Carlos Sainz",0.50),("ALB","Alex Albon",0.55)]),
 ("Audi", "#BB0A30", [("HUL","Nico Hulkenberg",0.62),("BOR","Gabriel Bortoleto",0.66)]),
 ("Haas", "#B6BABD", [("OCO","Esteban Ocon",0.70),("CAM","Rafael Camara",0.80)]),
 ("Cadillac", "#C8A951", [("PER","Sergio Perez",0.78),("BOT","Valtteri Bottas",0.85)]),
]
DEG = {"S": 0.11, "M": 0.065, "H": 0.035}
OFF = {"S": -0.35, "M": 0.0, "H": 0.35}
# strategies: [(compound, lap at whose end the driver pits)] ; None = runs to the end
STRAT = {
 "VER":[("M",20),("H",None)], "RUS":[("M",20),("H",None)], "ANT":[("M",19),("H",None)],
 "NOR":[("H",20),("M",None)], "PIA":[("H",20),("M",None)], "LEC":[("M",21),("H",None)],
 "HAM":[("M",31),("H",None)],  # stayed out under SC (penalty)
 "HAD":[("M",20),("H",None)], "GAS":[("H",20),("M",None)], "COL":[("H",20),("M",None)],
 "LIN":[("M",20),("H",None)], "LAW":[("H",28),("M",None)],
}
GRID = ["VER","RUS","ANT","LIN","NOR","LEC","HAM","HAD","GAS","COL","SAI","ALO","HUL","BOR","OCO","STR","PIA","CAM","PER","BOT","LAW","ALB"]
DNS, DNF = {"ALB"}, {"PER": 19, "LIN": 21}
EXTRA = {("RUS",47): 9.0, ("ANT",49): 14.0, ("HAD",26): 22.0}

drivers, info = [], {}
for team, color, ds in TEAMS:
    for code, name, off in ds:
        drivers.append({"code": code, "name": name, "team": team, "color": color})
        info[code] = off
order = [c for c in GRID if c not in DNS]
cum = {c: 0.4 * i for i, c in enumerate(order)}   # grid spacing
stint = {c: 0 for c in order}; age = {c: 1 for c in order}; stops = {c: 0 for c in order}
laps = {d["code"]: [] for d in drivers}
alive = set(order)
for lap in range(1, LAPS + 1):
    sc = lap in SC1 or lap in SC2
    prev_end = None
    for c in sorted(alive, key=lambda x: cum[x]):
        st = STRAT.get(c, [("M", 21 + sum(map(ord, c)) % 4), ("H", None)])
        comp, pit_lap = st[min(stint[c], len(st) - 1)]
        pit_in = pit_lap == lap
        pit_out = bool(laps[c]) and laps[c][-1]["pitIn"]
        start = cum[c]
        if sc:
            t = 128.0 + random.gauss(0, 0.3) + (11.0 if pit_in else 0)
        else:
            t = BASE + info[c] + OFF[comp] + DEG[comp] * age[c] + random.gauss(0, 0.25)
            if lap == 1: t += 3.0
            if pit_in: t += (PIT_LANE + PIT_STOP) * 0.75
            if pit_out and laps[c][-1]["time"] < 120: t += (PIT_LANE + PIT_STOP) * 0.25
        t += EXTRA.get((c, lap), 0)
        end = start + t
        if sc and prev_end is not None and lap not in (19, 48):
            if pit_in: end = max(start + 111, prev_end + 0.9 + 11.0)
            else: end = max(start + 100, prev_end + 0.9)
        if sc and not pit_in:
            prev_end = end
        laps[c].append({"lap": lap, "start": round(start, 3), "time": round(end - start, 3),
                        "compound": comp, "tyreAge": age[c], "pitIn": pit_in, "pitOut": pit_out})
        if pit_in: stint[c] += 1; age[c] = 1; stops[c] += 1
        else: age[c] += 1
        cum[c] = end
        if DNF.get(c) == lap: alive.discard(c)

t_of = lambda lap: min(l["start"] for c in laps for l in laps[c] if l["lap"] == lap)
ts = [{"t": 0, "status": "GREEN"},
      {"t": t_of(19) + 40, "status": "YELLOW"}, {"t": t_of(19) + 55, "status": "SC"},
      {"t": t_of(27), "status": "GREEN"},
      {"t": t_of(48), "status": "SC"}]
dnf = {c: laps[c][-1]["start"] + laps[c][-1]["time"] for c in DNF}
race = {"meta": {"name": "Las Vegas GP 2026", "totalLaps": LAPS, "pitLane": PIT_LANE, "pitStop": PIT_STOP,
                 "pitLossSCFactor": 0.55, "demo": True},
        "drivers": [d for d in drivers if d["code"] not in DNS] + [d for d in drivers if d["code"] in DNS],
        "laps": {c: v for c, v in laps.items() if v}, "trackStatus": ts, "weather": [], "dnf": dnf,
        "dns": sorted(DNS)}
import os
HERE = os.path.dirname(os.path.abspath(__file__))
json.dump(race, open(os.path.join(HERE, "race_demo.json"), "w"))

# build: inject demo data into web/template.html -> web/circle-of-doom.html
tpl = os.path.join(HERE, "..", "web", "template.html")
if os.path.exists(tpl):
    html = open(tpl, encoding="utf-8").read().replace("__RACE__", json.dumps(race).replace("</", "<\\/"))
    open(os.path.join(HERE, "..", "web", "circle-of-doom.html"), "w", encoding="utf-8").write(html)
    print("Built web/circle-of-doom.html")
fin = sorted(order, key=lambda c: (c in DNF, cum[c]))
print([ (c, round(cum[c]-cum[fin[0]],1)) for c in fin[:8]])
