# F1 Circle of Doom
 
A pit wall strategy display for Formula 1: one circle shows the whole field and where each car would rejoin after a pit stop, and an advisor lists only the calls that matter right now.
 
> Unofficial fan and portfolio project. Not affiliated with Formula 1, the FIA or any team.
 
![Circle of Doom screenshot](docs/screenshot.png)
 
## Why I built it
 
The idea comes from a strategy screen briefly shown on the Haas pit wall in *Drive to Survive* (S1E7). The circle is one lap of the track, measured in time. Each car is a dot, and a marker shows where a car would rejoin if it pitted *now*. That's the "doom": you see exactly who you'd come out behind. A [Motorsport Manager mod on Reddit](https://www.reddit.com/r/MotorsportManagerPC/comments/1yal71b/added_the_circle_of_doom_to_the_game/) gave me the base layout.
 
I designed it around one rule: **a strategist reads this in a second, so anything that doesn't help a decision goes.**
 
- **Removed:** the track map (it's already on other garage screens) and the top/bottom info bars.
- **Kept:** the circle with a marked pit lane, the pit rejoin ghost, standings, and the centre block with reference lap, pit loss and gaps.
- **Added:** track status and SC pit loss, gap behind, tyre age, toggleable ghosts, and click-any-driver pit simulation.
- **New:** **race plans (A/B/C)** and a **rule-based advisor** that shows at most 3 messages, each with one number as its reason. For example: `BOX ANT in 2 laps · rejoins P4`, `SC: cheap stop · 11.2 s`, `PIA 30 laps on M · expect a stop`.
 
## How it works
 
```
progress        = completed laps + fraction of current lap (by time)
gap (s)         = (leader progress − car progress) × reference lap
ghost progress  = progress − pit loss / reference lap
rejoin position = 1 + cars with progress > ghost progress
```
 
Pit loss = pit lane time + stationary time, multiplied by ~0.55 under SC/VSC. The reference lap is the leader's average over their last 3 clean laps. Advisor rules read the race state every tick and the top 3 by priority are shown.
 
## Structure
 
```
web/template.html        page (HTML/CSS/JS, inline SVG), __RACE__ placeholder
web/circle-of-doom.html  built page with demo data, opens in a browser
data/export_race.py      real race from FastF1 → race.json
data/make_demo.py        demo data + builds web/circle-of-doom.html
data/race_demo.json      demo data
```
 
## Run
 
Open `web/circle-of-doom.html` in a browser.
 
To use real data:
 
```bash
pip install fastf1
python data/export_race.py 2026 "Las Vegas" race.json
```
 
Then drag `race.json` onto the page.
 
## Limitations
 
- The demo data is **simulated** after the Las Vegas GP 2026 storyline (SC laps 19–26, late SC). The order, gaps and strategies are invented.
- Positions are interpolated from lap times, not GPS.
- Rain is a simulated forecast in replay mode.
 
## Roadmap
 
- [x] Circle, pit ghost, standings, plans, advisor
- [ ] More advisor rules: free stop, traffic on rejoin, tyre cliff
- [ ] Alert log as a post-race debrief
- [ ] Monte Carlo race simulator to back the advisor with odds
 
Credits: [FastF1](https://github.com/theOehrly/Fast-F1) for timing data, and the Motorsport Manager mod author for the original layout. Built by [Sofija Matović](https://github.com/sofijamatovic).
 