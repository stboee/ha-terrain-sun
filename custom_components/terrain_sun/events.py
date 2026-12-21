"""Annual terrain records, local event lists and daily changes."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

LOCAL_EVENTS = (
    "shortest_sun",
    "longest_sun",
    "earliest_first_sun",
    "latest_first_sun",
    "earliest_last_sun",
    "latest_last_sun",
    "largest_gain",
    "largest_loss",
    "last_before_winter",
    "first_after_winter",
)


def _clock(stamp: int, zone: ZoneInfo) -> int:
    local = datetime.fromtimestamp(stamp, zone)
    return local.hour * 3600 + local.minute * 60 + local.second


def solstice_delta(day: dict, reference: dict, zone: ZoneInfo) -> dict:
    """Duration changes use elapsed time. Morning/evening changes use wall time."""
    result = {
        "date": reference["date"],
        "direct": day["totals"]["direct"] - reference["totals"]["direct"],
        "daylight": day["totals"]["daylight"] - reference["totals"]["daylight"],
        "first": None,
        "last": None,
    }
    if day["direct"] and reference["direct"]:
        for key, index, side in (("first", 0, 0), ("last", -1, 1)):
            current = day["direct"][index][side]
            baseline = reference["direct"][index][side]
            edge = "start" if side == 0 else "end"
            if current != day[edge] and baseline != reference[edge]:
                result[key] = _clock(current, zone) - _clock(baseline, zone)
    return result


def annual_records(days: list[dict], before: dict, after: dict, zone: ZoneInfo) -> dict:
    """Reduce daily intervals once. Include neighbours to distinguish real midnight crossings."""
    records = {}
    series = [before, *days, after]

    def record(kind, day, value, *, maximum=False, clock=None):
        # First occurrence wins for exact ties.
        old = records.get(kind)
        if old and not (value > old["value"] if maximum else value < old["value"]):
            return
        records[kind] = {"kind": kind, "date": day["date"], "value": value}
        if clock is not None:
            records[kind]["time"] = clock

    dark = 0
    for i, day in enumerate(days, 1):
        previous, following = series[i - 1], series[i + 1]
        total = day["totals"]["direct"]
        change = total - previous["totals"]["direct"]
        if change > 0:
            record("largest_gain", day, change, maximum=True)
        if change < 0:
            record("largest_loss", day, change)
        if not total:
            dark += 1
            if previous["direct"]:
                record("shortest_sun", day, 0)
            continue
        if not dark:
            record("shortest_sun", day, total)
        record("longest_sun", day, total, maximum=True)
        first, last = day["direct"][0][0], day["direct"][-1][1]
        if not previous["direct"] or first != previous["direct"][-1][1]:
            record("earliest_first_sun", day, _clock(first, zone), clock=first)
            record("latest_first_sun", day, _clock(first, zone), maximum=True, clock=first)
        if not following["direct"] or last != following["direct"][0][0]:
            seconds = 86400 if last == day["end"] else _clock(last, zone)
            record("earliest_last_sun", day, seconds, clock=last)
            record("latest_last_sun", day, seconds, maximum=True, clock=last)

    # Inspect complete runs, including fragments on either side of New Year.
    # Prefer the longest dark spell on each side, independently for clipped years.
    start = None
    gaps = []
    for index, day in enumerate(series):
        if not day["direct"]:
            if start is None:
                start = index
        elif start is not None:
            gaps.append((start, index))
            start = None
    if start is not None:
        gaps.append((start, len(series)))
    for left, right in sorted(gaps, key=lambda gap: gap[0] - gap[1]):
        for kind, index, side in (
            ("last_before_winter", left - 1, -1),
            ("first_after_winter", right, 0),
        ):
            if 1 <= index <= len(days) and kind not in records:
                neighbour = series[index]
                stamp = neighbour["direct"][side][side]
                record(kind, neighbour, _clock(stamp, zone), clock=stamp)
    return {"records": records, "sunless_days": dark}


def event_summary(today: date, *years: dict) -> dict:
    """Keep today's events all day. Next means the next distinct local day."""
    current = today.isoformat()
    by_date = {}
    for year in years:
        for event in (*year["seasons"], *year["records"].values()):
            if event["date"] >= current:
                by_date.setdefault(event["date"], []).append(event)
    following = min((key for key in by_date if key > current), default=None)
    return {
        "today_events": by_date.get(current, []),
        "next_events": by_date.get(following, []),
        "next_event_date": following,
        "days_to_next_event": (date.fromisoformat(following) - today).days if following else None,
    }


def last_solstice(model, selected: date) -> date:
    """Use the local calendar day of the most recent solstice, including that day."""
    dates = [date.fromisoformat(item["date"]) for item in model.season_events(selected.year)[1::2]]
    return max((day for day in dates if day <= selected), default=None) or date.fromisoformat(
        model.season_events(selected.year - 1)[-1]["date"]
    )


def crossed_periods(periods, start: int, end: int, was_visible: bool):
    """Yield true transitions; a day boundary by itself is not a transition."""
    if was_visible and (not periods or periods[0][0] != start):
        yield start, False
    for first, last in periods:
        if first > start or not was_visible:
            yield first, True
        if last < end:
            yield last, False


def local_bounds(day: date, zone: ZoneInfo) -> tuple[int, int]:
    """Elapsed limits include short and long local days."""
    return tuple(
        int(datetime.combine(day + timedelta(days=i), datetime.min.time(), zone).timestamp())
        for i in (0, 1)
    )
