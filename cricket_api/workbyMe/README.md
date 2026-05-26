# Khel AI — Student 4 Analytics APIs

**Assignment:** Student 4 | Sprint 2  
**Framework:** FastAPI  
**Author:** Student 4

---

## What this is

A standalone FastAPI app that provides 5 cricket analytics endpoints. The APIs accept match and innings data as JSON request bodies (mirroring the shape of the Django `BallEvent`, `Innings`, and `Match` models) and return computed analytics — no database connection required.

---

## Project structure

```
workbyMe/
├── main.py          # FastAPI app — defines 5 POST routes
├── schemas.py       # Pydantic models for inputs and responses
├── services.py      # Pure business logic functions (no I/O)
├── requirements.txt # Dependencies: fastapi, uvicorn
└── README.md        # This file
```

---

## How to run

```bash
cd workbyMe
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Swagger UI (auto-generated, try all endpoints interactively):
```
http://localhost:8001/docs
```

---

## Input data shape

Every endpoint accepts a JSON body containing ball events. Each ball event mirrors the Django `BallEvent` model:

```json
{
  "over_number": 1,
  "ball_number": 3,
  "is_legal_delivery": true,
  "striker": "Rohit Sharma",
  "non_striker": "Virat Kohli",
  "bowler": "Pat Cummins",
  "runs_off_bat": 4,
  "extras": 0,
  "extra_type": null,
  "wicket_fell": false,
  "wicket_type": null,
  "dismissed_player": null,
  "fielder_name": "",
  "notes": ""
}
```

**`extra_type` allowed values:** `"wide"`, `"no_ball"`, `"bye"`, `"leg_bye"`, `"penalty"`, `null`  
**`wicket_type` allowed values:** `"bowled"`, `"caught"`, `"lbw"`, `"run_out"`, `"stumped"`, `"hit_wicket"`, `"retired_out"`, `null`

---

## The 5 APIs

---

### A1 — Match Scoreboard API

**Route:** `POST /api/matches/scoreboard`

**Objective:** Return a live-ready scoreboard for a match innings. Computes the current score, overs, run rate, top batter, top bowler, and the last 6 ball labels from raw ball event data.

**Request body:**
```json
{
  "match": { "title": "India vs Australia", "venue": "MCG" },
  "innings": {
    "innings_number": 1,
    "batting_team": "India",
    "bowling_team": "Australia",
    "total_overs_limit": 20
  },
  "ball_events": [ ...BallEvent objects... ]
}
```

**Response fields:**

| Field | Type | Description |
|---|---|---|
| `match` | string | Match title |
| `venue` | string | Venue name |
| `innings_number` | int | 1 or 2 |
| `batting_team` | string | Team currently batting |
| `bowling_team` | string | Team currently bowling |
| `score` | string | e.g. `"145/3"` |
| `overs` | string | e.g. `"12.3"` |
| `run_rate` | float | Runs per over |
| `top_batter` | object | Batter with most runs (name, runs, balls, fours, sixes, strike_rate) |
| `top_bowler` | object | Bowler ranked by wickets then economy (name, balls, overs, runs_conceded, wickets, economy) |
| `recent_balls` | list[string] | Last 6 ball labels e.g. `["4", "W+1", "WIDE+1", "0", "6", "2"]` |

---

### A2 — Innings Summary API

**Route:** `POST /api/innings/summary`

**Objective:** Return a complete statistical summary for an innings derived from raw ball events. Provides per-batter and per-bowler breakdowns, overall totals, and top performers.

**Request body:**
```json
{
  "innings": {
    "innings_number": 1,
    "batting_team": "India",
    "bowling_team": "Australia"
  },
  "ball_events": [ ...BallEvent objects... ]
}
```

**Response fields:**

| Field | Type | Description |
|---|---|---|
| `total_runs` | int | Total runs in innings |
| `wickets` | int | Total wickets fallen |
| `legal_balls` | int | Count of legal deliveries only |
| `overs` | string | e.g. `"15.2"` |
| `run_rate` | float | Runs per over |
| `batters` | list | All batters sorted by runs (name, runs, balls, fours, sixes, strike_rate) |
| `bowlers` | list | All bowlers sorted by wickets (name, balls, overs, runs_conceded, wickets, economy) |
| `top_batter` | object | Batter with most runs |
| `top_bowler` | object | Bowler with most wickets (economy as tiebreaker) |
| `recent_balls` | list[string] | Last 6 ball labels |

---

### A3 — Extras Summary API

**Route:** `POST /api/innings/extras`

**Objective:** Break down all extras from the innings by type. Returns counts for each category and the total, ready for display in scorecards or dashboards.

**Request body:**
```json
{
  "ball_events": [ ...BallEvent objects... ]
}
```

**Response fields:**

| Field | Type | Description |
|---|---|---|
| `total_extras` | int | Sum of all extras |
| `wides` | int | Runs from wides |
| `no_balls` | int | Runs from no-balls |
| `byes` | int | Runs from byes |
| `leg_byes` | int | Runs from leg byes |
| `penalties` | int | Penalty runs |

**Note:** Counts are based on the `extras` field (runs value), not just the occurrence count. A wide that conceded 2 runs contributes 2 to `wides`.

---

### A4 — Wicket Log API

**Route:** `POST /api/innings/wickets`

**Objective:** Return the complete wicket timeline for the innings in chronological order. Each entry captures the dismissed player, method of dismissal, bowler, and fielder. Returns an empty list for wicketless innings.

**Request body:**
```json
{
  "ball_events": [ ...BallEvent objects... ]
}
```

**Response fields:**

| Field | Type | Description |
|---|---|---|
| `wickets` | list | Ordered list of wicket entries (see below) |
| `total_wickets` | int | Total wickets in the innings |

Each entry in `wickets`:

| Field | Type | Description |
|---|---|---|
| `over_ball` | string | e.g. `"3.2"` (over 3, ball 2) |
| `dismissed_player` | string or null | Name of the dismissed batter |
| `wicket_type` | string or null | e.g. `"bowled"`, `"caught"` |
| `bowler` | string | Bowler who delivered the ball |
| `fielder_name` | string | Fielder involved (empty if not applicable) |
| `notes` | string | Any match notes for that ball |

---

### A5 — Discipline Report API

**Route:** `POST /api/innings/discipline`

**Objective:** Measure bowling discipline by counting illegal deliveries (wides and no-balls). Returns a discipline score (0–100) and identifies the worst offending bowler. A score of 100 means every delivery was legal.

**Request body:**
```json
{
  "ball_events": [ ...BallEvent objects... ]
}
```

**Response fields:**

| Field | Type | Description |
|---|---|---|
| `illegal_deliveries` | int | Total wides + no-balls |
| `wides` | int | Wide count |
| `no_balls` | int | No-ball count |
| `discipline_score` | float | `(legal_balls / total_balls) * 100`, rounded to 1 decimal |
| `worst_offender` | object or null | `{ name, illegal_count }` for the bowler with most illegal deliveries |

**Discipline score guide:**
- `100.0` — perfect, no illegal deliveries
- `80.0` — 1 in 5 deliveries illegal
- `50.0` — half of all deliveries were illegal

---

## Code architecture

### `schemas.py`
Defines all Pydantic models used for request validation and response serialization. Split into three groups:
- **Input models** — `BallEventInput`, `InningsInput`, `MatchInput`
- **Request bodies** — `ScoreboardRequest`, `InningsSummaryRequest`, `BallEventsOnlyRequest`
- **Response models** — one per endpoint, plus shared `BatterStats`, `BowlerStats`

### `services.py`
Contains 5 pure functions with no side effects. Each takes only Pydantic objects / lists and returns a response model. Key shared helpers:
- `_overs_string(legal_balls)` — converts ball count to `"overs.balls"` string
- `_run_rate(runs, legal_balls)` — runs per over
- `_economy(runs, legal_balls)` — runs per over for bowlers
- `_compute_batter_stats(events)` — builds per-batter stats from all events
- `_compute_bowler_stats(events)` — builds per-bowler stats; run-outs/retired-outs not credited to bowler
- `_recent_balls(events, n)` — returns last `n` ball labels in delivery order
- `_ball_label(event)` — formats a single ball as a human-readable string

### `main.py`
Thin FastAPI app. Each route handler calls exactly one service function and returns its result. No business logic in the route layer.

---

## Example curl requests

**A3 — Extras Summary:**
```bash
curl -X POST http://localhost:8001/api/innings/extras \
  -H "Content-Type: application/json" \
  -d '{
    "ball_events": [
      {"over_number":1,"ball_number":1,"is_legal_delivery":false,"striker":"Rohit","non_striker":"Virat","bowler":"Cummins","runs_off_bat":0,"extras":1,"extra_type":"wide","wicket_fell":false},
      {"over_number":1,"ball_number":2,"is_legal_delivery":true,"striker":"Rohit","non_striker":"Virat","bowler":"Cummins","runs_off_bat":4,"extras":0,"wicket_fell":false}
    ]
  }'
```

Expected response:
```json
{ "total_extras": 1, "wides": 1, "no_balls": 0, "byes": 0, "leg_byes": 0, "penalties": 0 }
```

---

## Validation errors

FastAPI returns a `422 Unprocessable Entity` with field-level detail if required fields are missing or have wrong types. Common mistakes:

| Error | Fix |
|---|---|
| Missing `striker` / `bowler` / `non_striker` | These are required string fields on every ball event |
| `extra_type` not in allowed values | Use one of: `wide`, `no_ball`, `bye`, `leg_bye`, `penalty`, or `null` |
| `wicket_type` not in allowed values | Use one of the 7 allowed types or `null` |
| Empty request body | Send `{ "ball_events": [] }` for empty innings |
