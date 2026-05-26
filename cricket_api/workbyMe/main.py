"""
Khel AI — Student 4 Analytics APIs
=====================================
Five POST endpoints that accept innings/ball-event data (mirroring the
Django BallEvent model shape) and return computed analytics.

Run:
    uvicorn main:app --reload --port 8001

Docs (auto-generated Swagger UI):
    http://localhost:8001/docs
"""

from fastapi import FastAPI

from schemas import (
    ScoreboardRequest,
    InningsSummaryRequest,
    BallEventsOnlyRequest,
    ScoreboardResponse,
    InningsSummaryResponse,
    ExtrasSummaryResponse,
    WicketLogResponse,
    DisciplineReportResponse,
)
from services import (
    scoreboard_service,
    innings_summary_service,
    extras_summary_service,
    wicket_log_service,
    discipline_report_service,
)

app = FastAPI(
    title="Khel AI — Student 4 APIs",
    description="Cricket analytics endpoints for Match Scoreboard, Innings Summary, Extras, Wicket Log, and Discipline Report.",
    version="1.0.0",
)


# A1: Match Scoreboard API


@app.post(
    "/api/matches/scoreboard",
    response_model=ScoreboardResponse,
    summary="Match Scoreboard API",
    description=(
        "Returns a live-ready scoreboard for a match innings. "
        "Accepts match metadata, innings info, and all ball events. "
        "Computes score, overs, run rate, top performers, and recent balls."
    ),
)
def match_scoreboard(request: ScoreboardRequest) -> ScoreboardResponse:
    return scoreboard_service(request.match, request.innings, request.ball_events)


# ---------------------------------------------------------------------------
# A2: Innings Summary API
# ---------------------------------------------------------------------------

@app.post(
    "/api/innings/summary",
    response_model=InningsSummaryResponse,
    summary="Innings Summary API",
    description=(
        "Returns a full statistical summary for an innings computed from raw ball events. "
        "Includes per-batter and per-bowler breakdowns, top performers, and recent balls."
    ),
)
def innings_summary(request: InningsSummaryRequest) -> InningsSummaryResponse:
    return innings_summary_service(request.innings, request.ball_events)


# ---------------------------------------------------------------------------
# A3: Extras Summary API
# ---------------------------------------------------------------------------

@app.post(
    "/api/innings/extras",
    response_model=ExtrasSummaryResponse,
    summary="Extras Summary API",
    description=(
        "Breaks down all extras from the innings ball events. "
        "Returns counts for wides, no-balls, byes, leg-byes, penalties, and total extras."
    ),
)
def extras_summary(request: BallEventsOnlyRequest) -> ExtrasSummaryResponse:
    return extras_summary_service(request.ball_events)


# ---------------------------------------------------------------------------
# A4: Wicket Log API
# ---------------------------------------------------------------------------

@app.post(
    "/api/innings/wickets",
    response_model=WicketLogResponse,
    summary="Wicket Log API",
    description=(
        "Returns the full wicket timeline for the innings in over-ball order. "
        "Each entry includes the dismissed player, wicket type, bowler, fielder, and notes. "
        "Returns an empty list for wicketless innings."
    ),
)
def wicket_log(request: BallEventsOnlyRequest) -> WicketLogResponse:
    return wicket_log_service(request.ball_events)


# ---------------------------------------------------------------------------
# A5: Discipline Report API
# ---------------------------------------------------------------------------

@app.post(
    "/api/innings/discipline",
    response_model=DisciplineReportResponse,
    summary="Discipline Report API",
    description=(
        "Measures bowling discipline from illegal deliveries (wides and no-balls). "
        "Returns counts, a discipline score (0-100, where 100 = perfect), "
        "and the worst offending bowler if any."
    ),
)
def discipline_report(request: BallEventsOnlyRequest) -> DisciplineReportResponse:
    return discipline_report_service(request.ball_events)
