"""
Pure service functions — no I/O, no FastAPI dependency.
All functions accept lists of BallEventInput (or dicts) and plain config objects.
"""

from typing import List, Optional
from collections import defaultdict

from schemas import (
    BallEventInput,
    InningsInput,
    MatchInput,
    BatterStats,
    BowlerStats,
    ScoreboardResponse,
    InningsSummaryResponse,
    ExtrasSummaryResponse,
    WicketEntry,
    WicketLogResponse,
    WorstOffender,
    DisciplineReportResponse,
)


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _overs_string(legal_balls: int) -> str:
    """Convert a count of legal balls into 'overs.balls' string, e.g. 13 → '2.1'."""
    return f"{legal_balls // 6}.{legal_balls % 6}"


def _run_rate(total_runs: int, legal_balls: int) -> float:
    if legal_balls == 0:
        return 0.0
    return round((total_runs / legal_balls) * 6, 2)


def _economy(runs_conceded: int, legal_balls: int) -> float:
    if legal_balls == 0:
        return 0.0
    return round((runs_conceded / legal_balls) * 6, 2)


def _strike_rate(runs: int, balls: int) -> float:
    if balls == 0:
        return 0.0
    return round((runs / balls) * 100, 2)


def _ball_label(event: BallEventInput) -> str:
    """Human-friendly label for a single ball event."""
    parts = []
    if event.wicket_fell:
        parts.append("W")
    elif not event.is_legal_delivery:
        parts.append(event.extra_type.upper() if event.extra_type else "EXTRA")
    total = event.runs_off_bat + event.extras
    parts.append(str(total))
    return "+".join(parts) if len(parts) > 1 else parts[0]


def _compute_batter_stats(events: List[BallEventInput]) -> List[BatterStats]:
    stats: dict = defaultdict(lambda: {"runs": 0, "balls": 0, "fours": 0, "sixes": 0})
    for e in events:
        p = stats[e.striker]
        if e.is_legal_delivery:
            p["balls"] += 1
        p["runs"] += e.runs_off_bat
        if e.runs_off_bat == 4:
            p["fours"] += 1
        elif e.runs_off_bat == 6:
            p["sixes"] += 1
    return [
        BatterStats(
            name=name,
            runs=s["runs"],
            balls=s["balls"],
            fours=s["fours"],
            sixes=s["sixes"],
            strike_rate=_strike_rate(s["runs"], s["balls"]),
        )
        for name, s in stats.items()
    ]


def _compute_bowler_stats(events: List[BallEventInput]) -> List[BowlerStats]:
    stats: dict = defaultdict(lambda: {"balls": 0, "runs": 0, "wickets": 0})
    for e in events:
        p = stats[e.bowler]
        if e.is_legal_delivery:
            p["balls"] += 1
        p["runs"] += e.runs_off_bat + e.extras
        # run_out wickets are not credited to bowler
        if e.wicket_fell and e.wicket_type not in ("run_out", "retired_out"):
            p["wickets"] += 1
    return [
        BowlerStats(
            name=name,
            balls=s["balls"],
            overs=_overs_string(s["balls"]),
            runs_conceded=s["runs"],
            wickets=s["wickets"],
            economy=_economy(s["runs"], s["balls"]),
        )
        for name, s in stats.items()
    ]


def _recent_balls(events: List[BallEventInput], n: int = 6) -> List[str]:
    sorted_events = sorted(events, key=lambda e: (e.over_number, e.ball_number))
    return [_ball_label(e) for e in sorted_events[-n:]]


# ---------------------------------------------------------------------------
# A1: Match Scoreboard
# ---------------------------------------------------------------------------

def scoreboard_service(
    match: MatchInput,
    innings: InningsInput,
    ball_events: List[BallEventInput],
) -> ScoreboardResponse:
    total_runs = sum(e.runs_off_bat + e.extras for e in ball_events)
    wickets = sum(1 for e in ball_events if e.wicket_fell)
    legal_balls = sum(1 for e in ball_events if e.is_legal_delivery)

    batters = _compute_batter_stats(ball_events)
    bowlers = _compute_bowler_stats(ball_events)

    top_batter = max(batters, key=lambda b: b.runs, default=None)
    top_bowler = max(bowlers, key=lambda b: (b.wickets, -b.economy if b.economy else 0), default=None)

    return ScoreboardResponse(
        match=match.title,
        venue=match.venue,
        innings_number=innings.innings_number,
        batting_team=innings.batting_team,
        bowling_team=innings.bowling_team,
        score=f"{total_runs}/{wickets}",
        overs=_overs_string(legal_balls),
        run_rate=_run_rate(total_runs, legal_balls),
        top_batter=top_batter,
        top_bowler=top_bowler,
        recent_balls=_recent_balls(ball_events),
    )


# ---------------------------------------------------------------------------
# A2: Innings Summary
# ---------------------------------------------------------------------------

def innings_summary_service(
    innings: InningsInput,
    ball_events: List[BallEventInput],
) -> InningsSummaryResponse:
    total_runs = sum(e.runs_off_bat + e.extras for e in ball_events)
    wickets = sum(1 for e in ball_events if e.wicket_fell)
    legal_balls = sum(1 for e in ball_events if e.is_legal_delivery)

    batters = _compute_batter_stats(ball_events)
    bowlers = _compute_bowler_stats(ball_events)

    top_batter = max(batters, key=lambda b: b.runs, default=None)
    top_bowler = max(bowlers, key=lambda b: (b.wickets, -b.economy if b.economy else 0), default=None)

    return InningsSummaryResponse(
        total_runs=total_runs,
        wickets=wickets,
        legal_balls=legal_balls,
        overs=_overs_string(legal_balls),
        run_rate=_run_rate(total_runs, legal_balls),
        batters=sorted(batters, key=lambda b: b.runs, reverse=True),
        bowlers=sorted(bowlers, key=lambda b: b.wickets, reverse=True),
        top_batter=top_batter,
        top_bowler=top_bowler,
        recent_balls=_recent_balls(ball_events),
    )


# ---------------------------------------------------------------------------
# A3: Extras Summary
# ---------------------------------------------------------------------------

def extras_summary_service(ball_events: List[BallEventInput]) -> ExtrasSummaryResponse:
    counts: dict = defaultdict(int)
    for e in ball_events:
        if e.extra_type and e.extras > 0:
            counts[e.extra_type] += e.extras

    wides = counts.get("wide", 0)
    no_balls = counts.get("no_ball", 0)
    byes = counts.get("bye", 0)
    leg_byes = counts.get("leg_bye", 0)
    penalties = counts.get("penalty", 0)

    return ExtrasSummaryResponse(
        total_extras=wides + no_balls + byes + leg_byes + penalties,
        wides=wides,
        no_balls=no_balls,
        byes=byes,
        leg_byes=leg_byes,
        penalties=penalties,
    )


# ---------------------------------------------------------------------------
# A4: Wicket Log
# ---------------------------------------------------------------------------

def wicket_log_service(ball_events: List[BallEventInput]) -> WicketLogResponse:
    wicket_events = sorted(
        [e for e in ball_events if e.wicket_fell],
        key=lambda e: (e.over_number, e.ball_number),
    )
    entries = [
        WicketEntry(
            over_ball=f"{e.over_number}.{e.ball_number}",
            dismissed_player=e.dismissed_player,
            wicket_type=e.wicket_type,
            bowler=e.bowler,
            fielder_name=e.fielder_name,
            notes=e.notes,
        )
        for e in wicket_events
    ]
    return WicketLogResponse(wickets=entries, total_wickets=len(entries))


# ---------------------------------------------------------------------------
# A5: Discipline Report
# ---------------------------------------------------------------------------

def discipline_report_service(ball_events: List[BallEventInput]) -> DisciplineReportResponse:
    total_balls = len(ball_events)
    legal_balls = sum(1 for e in ball_events if e.is_legal_delivery)

    wides = sum(1 for e in ball_events if e.extra_type == "wide")
    no_balls = sum(1 for e in ball_events if e.extra_type == "no_ball")
    illegal_deliveries = wides + no_balls

    # discipline_score: percentage of legal deliveries (100 = perfect)
    discipline_score = round((legal_balls / total_balls) * 100, 1) if total_balls > 0 else 100.0

    # worst offender: bowler with most illegal deliveries
    offender_counts: dict = defaultdict(int)
    for e in ball_events:
        if e.extra_type in ("wide", "no_ball"):
            offender_counts[e.bowler] += 1

    worst_offender: Optional[WorstOffender] = None
    if offender_counts:
        worst_name = max(offender_counts, key=lambda k: offender_counts[k])
        worst_offender = WorstOffender(name=worst_name, illegal_count=offender_counts[worst_name])

    return DisciplineReportResponse(
        illegal_deliveries=illegal_deliveries,
        wides=wides,
        no_balls=no_balls,
        discipline_score=discipline_score,
        worst_offender=worst_offender,
    )

# NOTE: TO WORK => ((legal_balls / total_balls) * 100) * w1 + economy * w2 + wickets * w3 - boundries * w4) 

