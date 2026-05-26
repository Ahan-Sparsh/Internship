from typing import List, Optional
from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Input schemas (mirror the Django BallEvent / Innings / Match model fields)
# ---------------------------------------------------------------------------

class BallEventInput(BaseModel):
    over_number: int
    ball_number: int
    is_legal_delivery: bool = True
    striker: str
    non_striker: str
    bowler: str
    runs_off_bat: int = 0
    extras: int = 0
    # "wide" | "no_ball" | "bye" | "leg_bye" | "penalty" | null
    extra_type: Optional[str] = None
    wicket_fell: bool = False
    # "bowled" | "caught" | "lbw" | "run_out" | "stumped" | "hit_wicket" | "retired_out" | null
    wicket_type: Optional[str] = None
    dismissed_player: Optional[str] = None
    fielder_name: str = ""
    notes: str = ""


class InningsInput(BaseModel):
    innings_number: int
    batting_team: str
    bowling_team: str
    total_overs_limit: int = 20


class MatchInput(BaseModel):
    title: str
    venue: str


# ---------------------------------------------------------------------------
# Request body schemas (grouping inputs per endpoint)
# ---------------------------------------------------------------------------

class ScoreboardRequest(BaseModel):
    match: MatchInput
    innings: InningsInput
    ball_events: List[BallEventInput] = []


class InningsSummaryRequest(BaseModel):
    innings: InningsInput
    ball_events: List[BallEventInput] = []


class BallEventsOnlyRequest(BaseModel):
    ball_events: List[BallEventInput] = []


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------

class BatterStats(BaseModel):
    name: str
    runs: int
    balls: int
    fours: int
    sixes: int
    strike_rate: float


class BowlerStats(BaseModel):
    name: str
    balls: int
    overs: str
    runs_conceded: int
    wickets: int
    economy: float


class ScoreboardResponse(BaseModel):
    match: str
    venue: str
    innings_number: int
    batting_team: str
    bowling_team: str
    score: str          # e.g. "145/3"
    overs: str          # e.g. "12.3"
    run_rate: float
    top_batter: Optional[BatterStats]
    top_bowler: Optional[BowlerStats]
    recent_balls: List[str]


class InningsSummaryResponse(BaseModel):
    total_runs: int
    wickets: int
    legal_balls: int
    overs: str
    run_rate: float
    batters: List[BatterStats]
    bowlers: List[BowlerStats]
    top_batter: Optional[BatterStats]
    top_bowler: Optional[BowlerStats]
    recent_balls: List[str]


class ExtrasSummaryResponse(BaseModel):
    total_extras: int
    wides: int
    no_balls: int
    byes: int
    leg_byes: int
    penalties: int


class WicketEntry(BaseModel):
    over_ball: str
    dismissed_player: Optional[str]
    wicket_type: Optional[str]
    bowler: str
    fielder_name: str
    notes: str


class WicketLogResponse(BaseModel):
    wickets: List[WicketEntry]
    total_wickets: int


class WorstOffender(BaseModel):
    name: str
    illegal_count: int


class DisciplineReportResponse(BaseModel):
    illegal_deliveries: int
    wides: int
    no_balls: int
    discipline_score: float     # 0-100; 100 = perfect discipline
    worst_offender: Optional[WorstOffender]
