# NINETY·THREE: Marc Márquez career dashboard

A Streamlit dashboard of Marc Márquez's whole Grand Prix career, from his 125cc debut in 2008
to his last MotoGP season. Same design language as the F1 dashboard, without the AI analyst.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

The data ships in `data/career.json`. To rebuild it from the public MotoGP results service:

```bash
python build_data.py          # uses the disk cache in .cache/api/
python build_data.py --fresh  # re-downloads the newest season
```

## Layout

The app opens on **The story**: a long-form page that starts with the latest headlines, then tells his career in
six chapters (The Ant of Cervera, The rookie who beat everyone, The dynasty, The fall, Reborn in red, The last lap).
Each chapter has its own photo, a short narrative with numbers filled in from the data, a race-by-race strip of every
Grand Prix in that period, and the key moments of those years. The sidebar groups the pages into **Read** (the story,
news) and **Explore the data** (everything below).

## Views

| View | What's in it |
|---|---|
| The story | Masthead, latest news, six illustrated chapters, closing career totals, links to every page |
| Career stats | Hero, title chips, official career totals, every GP season by season, championship finishes, finishing-position spread, points per season, season table, records & milestones (streaks, ages, firsts), team eras |
| Season | Pick any of his 19 seasons: top-3 cards, standings, race explorer (podium, classification, places gained, sprint toggle), points progression, head to head vs any rival, calendar with his result each round |
| Circuits | World map by win rate, record per circuit, year-by-year results at one track |
| Crashes & injuries | Retirements and missed races by season, longest absence, finish rate, every retirement with the lap he went out, and a timeline of the big crashes, injuries and comebacks linked to each weekend's result |
| Facts | Numbers counted from the results (longest wait between wins, age at his first title, win rate, laps raced…) plus the stories fans know |
| News | Live headlines (Google News search, cached 30 min) by topic: latest, retirement, crashes & injuries, interviews, motogp.com |
| Rivals | Career head to head against anyone he raced 15+ times: who finished ahead, wins, podiums, poles, the running score, shared podiums |
| Every race | All Grands Prix and sprints, filterable, downloadable as CSV |

## Files

| File | Purpose |
|---|---|
| `app.py` | The dashboard |
| `career.py` | Loads `data/career.json` and builds the tables (results, races, seasons, streaks, head to head) |
| `build_data.py` | Downloads the career: every race and sprint classification, grid from qualifying, standings, official stats, rider photos |
| `motogp_api.py` | Client for the MotoGP results API, cached on disk, with retries |
| `circuits.py` | Circuit coordinates, outlines from [f1-circuits](https://github.com/bacinger/f1-circuits) (MIT) for shared tracks, flags otherwise |
| `portraits.py` | Crops every official photo into a matching head-and-shoulders thumbnail and upper-body portrait (`static/thumbs`, `static/bust`) |
| `stories.py` | The hand-written crash/injury timeline and facts |
| `news.py` | Headlines from the Google News RSS search feed |
| `design.py` | Colours, the app mark, designed rider avatars and manufacturer badges |

## Notes

- The tiles use the official career statistics. Charts count race by race from the classifications, so a pole
  or fastest-lap count can be off by one where the record was changed after the session.
- The results service has no classification for the 2010 Portuguese GP (125cc). Only his win there is filled
  in, and the race links to the official PDF.
- Photos and flags come from motogp.com and belong to their owners. Unofficial fan project for personal,
  non-commercial use. Not affiliated with MotoGP or Dorna.

## Track layouts

Outlines for 11 circuits come from the f1-circuits dataset (MIT). The other 18 MotoGP tracks are built by `python build_tracks.py` from OpenStreetMap race-track lines (© OpenStreetMap contributors, ODbL): it keeps the closed loop closest to the official lap length and starts it by the pit lane. The result is saved in `data/tracks.geojson`, so the app never needs the map server at runtime.
