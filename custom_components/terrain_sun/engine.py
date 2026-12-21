"""Solar geometry and visibility against a local horizon profile."""

from __future__ import annotations

import math
import re
from bisect import bisect_right
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from functools import lru_cache
from itertools import pairwise
from zoneinfo import ZoneInfo

from astronomy import (
    KM_PER_AU,
    ApsisKind,
    Body,
    Equator,
    GeoMoon,
    Illumination,
    MoonPhase,
    NextLunarApsis,
    NextMoonQuarter,
    Observer,
    Refraction,
    SearchLunarApsis,
    SearchMoonQuarter,
    Seasons,
    Time,
)
from astronomy import Horizon as equatorial_to_horizontal

SUN_RADIUS = 0.26667
MOON_RADIUS_KM = 1737.4
MOON_REFERENCE_DISTANCE_KM = 384_400
MOON_EVENT_KINDS = {0: "new_moon", 2: "full_moon"}
SUNRISE = -0.833
PHASE_LIMITS = (-18.0, -12.0, -6.0, SUNRISE)
PHASES = ("night", "astronomical", "nautical", "civil", "daylight")
GOLDEN_LIMITS = (-4.0, 6.0)
SAMPLE_SECONDS = 60
PEAKFINDER_COORDS = re.compile(
    r"#\s*(?:Location:\s*)?(\d+(?:\.\d+)?)\s*°?\s*([NS])\s*,\s*"
    r"(\d+(?:\.\d+)?)\s*°?\s*([EW])(?:\s+[+-]?\d+(?:\.\d+)?\s*m){0,2}",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Horizon:
    """A clockwise profile, with north at 0° and linear interpolation."""

    bearings: tuple[float, ...]
    elevations: tuple[float, ...]

    def at(self, bearing: float) -> float:
        """Interpolate at a bearing, including across north."""
        bearing %= 360
        index = bisect_right(self.bearings, bearing)
        left = self.bearings[index - 1]
        right = self.bearings[index % len(self.bearings)]
        before = self.elevations[index - 1]
        after = self.elevations[index % len(self.elevations)]
        return before + (after - before) * ((bearing - left) % 360) / (
            (right - left) % 360
        )


class ConflictingCoordinatesError(ValueError):
    """The horizon names more than one viewpoint."""


def parse_horizon(text: str) -> tuple[Horizon, tuple[float, float] | None]:
    """Read a Stellarium horizon export with optional PeakFinder coordinates."""
    points: dict[float, float] = {}
    coordinates = None
    for line_number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if line.startswith("#"):
            if match := PEAKFINDER_COORDS.fullmatch(line):
                lat, north, lon, east = match.groups()
                parsed = (
                    float(lat) * (-1 if north.upper() == "S" else 1),
                    float(lon) * (-1 if east.upper() == "W" else 1),
                )
                if abs(parsed[0]) > 90 or abs(parsed[1]) > 180:
                    raise ValueError("Coordinates outside their valid range")
                if coordinates is not None and parsed != coordinates:
                    raise ConflictingCoordinatesError("Conflicting coordinates in horizon file")
                coordinates = parsed
        elif line:
            try:
                bearing, elevation = map(float, line.partition("#")[0].split())
            except ValueError as err:
                raise ValueError(f"Expected two angles on line {line_number}") from err
            if not (0 <= bearing <= 360 and -90 <= elevation <= 90):
                raise ValueError(f"Angle outside its valid range on line {line_number}")
            bearing %= 360
            if bearing in points and points[bearing] != elevation:
                raise ValueError(f"Conflicting elevations on line {line_number}")
            points[bearing] = elevation
    bearings = tuple(sorted(points))
    if len(bearings) < 3 or any(
        (right - left) % 360 >= 180
        for left, right in zip(bearings, (*bearings[1:], bearings[0]))
    ):
        raise ValueError("The profile must cover all compass directions")
    return Horizon(
        bearings, tuple(points[azimuth] for azimuth in bearings)
    ), coordinates


@dataclass(frozen=True)
class Position:
    """Azimuth clockwise from north, geometric elevation, and apparent upper limb."""

    azimuth: float
    elevation: float
    upper_limb: float


@dataclass(frozen=True)
class Interval:
    start: int
    end: int
    phase: str
    direct: bool
    above_clear_horizon: bool


def _refraction(elevation: float) -> float:
    """Approximate standard atmospheric refraction in degrees (NOAA)."""
    if elevation > 85:
        return 0
    tangent = math.tan(math.radians(elevation))
    if elevation > 5:
        return (58.1 / tangent - 0.07 / tangent**3 + 0.000086 / tangent**5) / 3600
    if elevation > -0.575:
        return (
            1735
            + elevation
            * (-518.2 + elevation * (103.4 + elevation * (-12.79 + 0.711 * elevation)))
        ) / 3600
    return -20.772 / tangent / 3600


def _solar_elements(timestamp: float) -> tuple[float, float, float, float, float]:
    """Return the orbital elements used for solar position."""
    t = (timestamp / 86400 + 2440587.5 - 2451545.0) / 36525
    mean_longitude = math.radians((280.46646 + t * (36000.76983 + t * 0.0003032)) % 360)
    anomaly = math.radians(357.52911 + t * (35999.05029 - 0.0001537 * t))
    eccentricity = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    center = math.radians(
        math.sin(anomaly) * (1.914602 - t * (0.004817 + 0.000014 * t))
        + math.sin(2 * anomaly) * (0.019993 - 0.000101 * t)
        + math.sin(3 * anomaly) * 0.000289
    )
    omega = math.radians(125.04 - 1934.136 * t)
    longitude = (
        mean_longitude + center - math.radians(0.00569 + 0.00478 * math.sin(omega))
    )
    obliquity = math.radians(
        23
        + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60
        + 0.00256 * math.cos(omega)
    )
    return mean_longitude, anomaly, eccentricity, longitude, obliquity


def _astronomy_time(instant: datetime) -> Time:
    utc = instant.astimezone(UTC)
    return Time.Make(
        utc.year,
        utc.month,
        utc.day,
        utc.hour,
        utc.minute,
        utc.second + utc.microsecond / 1_000_000,
    )


def _moon_metrics(at: Time) -> dict:
    """Measure lunar size and relative brightness from Earth's centre."""
    distance = GeoMoon(at).Length() * KM_PER_AU
    radius = math.asin(MOON_RADIUS_KM / distance)
    reference_radius = math.asin(MOON_RADIUS_KM / MOON_REFERENCE_DISTANCE_KM)
    return {
        "time": at.Utc().replace(tzinfo=UTC).timestamp(),
        "distance_km": distance,
        "diameter_arcmin": math.degrees(2 * radius) * 60,
        "diameter_delta": radius / reference_radius - 1,
        "brightness_delta": (MOON_REFERENCE_DISTANCE_KM / distance) ** 2 - 1,
    }


def _full_moon(at: Time) -> dict:
    """Apply the closest tenth of the range between the two surrounding apsides."""
    before = SearchLunarApsis(at.AddDays(-30))
    after = NextLunarApsis(before)
    while after.time.ut <= at.ut:
        before, after = after, NextLunarApsis(after)
    perigee, apogee = (before, after) if before.kind == ApsisKind.Pericenter else (after, before)
    limit = perigee.dist_km + 0.1 * (apogee.dist_km - perigee.dist_km)
    metrics = _moon_metrics(at)
    return {
        **metrics,
        "supermoon": metrics["distance_km"] <= limit,
        "perigee_time": perigee.time.Utc().replace(tzinfo=UTC).timestamp(),
    }


@lru_cache(maxsize=64)
def _moon_events(start: int, end: int) -> dict:
    """Find the selected day's phase event and the following full and new moons."""
    quarter = SearchMoonQuarter(_astronomy_time(datetime.fromtimestamp(start - 1, UTC)))
    event = None
    upcoming = {}
    next_full_moon = None
    while True:
        if kind := MOON_EVENT_KINDS.get(quarter.quarter):
            stamp = quarter.time.Utc().replace(tzinfo=UTC).timestamp()
            if stamp >= end:
                if kind not in upcoming:
                    upcoming[kind] = stamp
                    if kind == "full_moon":
                        next_full_moon = _full_moon(quarter.time)
                if len(upcoming) == len(MOON_EVENT_KINDS):
                    return {"event": event, "upcoming": upcoming, "next_full_moon": next_full_moon}
            elif stamp >= start:
                event = {"kind": kind, "time": stamp}
                if kind == "full_moon":
                    event.update(_full_moon(quarter.time))
        quarter = NextMoonQuarter(quarter)


@lru_cache(maxsize=32)
def season_events(year: int, zone: ZoneInfo, south: bool) -> list[dict]:
    """Shared read-only events. Derive local dates before formatting the clock."""
    events = Seasons(year)
    kinds = ("spring_equinox", "summer_solstice", "autumn_equinox", "winter_solstice")
    if south:
        kinds = kinds[2:] + kinds[:2]
    instants = (events.mar_equinox, events.jun_solstice, events.sep_equinox, events.dec_solstice)
    result = []
    for kind, instant in zip(kinds, instants, strict=True):
        local = instant.Utc().replace(tzinfo=UTC).astimezone(zone)
        result.append({"kind": kind, "date": local.date().isoformat(), "time": local.timestamp()})
    return result


def astronomy_values(now: datetime, zone: ZoneInfo, south: bool, previous: dict) -> dict:
    """Refresh shared metrics, carrying future events forward until they occur."""
    today = now.astimezone(zone).date()
    stamp = now.timestamp()
    start = int(datetime.combine(today, time.min, zone).timestamp())
    end = int(datetime.combine(today + timedelta(days=1), time.min, zone).timestamp())
    phases = _moon_events(start, end)
    event = phases["event"]
    result = {"supermoon_today": bool(event and event.get("supermoon")), "midnight": end}
    for year in (today.year, today.year + 1):
        for season in season_events(year, zone, south):
            if season["time"] > stamp:
                result.setdefault("next_" + season["kind"], season["time"])
    for kind, upcoming in phases["upcoming"].items():
        result["next_" + kind] = (
            event["time"] if event and event["kind"] == kind and event["time"] > stamp else upcoming
        )

    if previous.get("next_supermoon", 0) > stamp:
        result["next_supermoon"] = previous["next_supermoon"]
    else:
        # Use the same daily event and criterion as the two Moon cards.
        candidate = result["next_full_moon"]
        for _ in range(36):
            day = datetime.fromtimestamp(candidate, zone).date()
            bounds = [int(datetime.combine(day + timedelta(days=i), time.min, zone).timestamp()) for i in (0, 1)]
            cycle = _moon_events(*bounds)
            if cycle["event"] and cycle["event"].get("supermoon"):
                result["next_supermoon"] = cycle["event"]["time"]
                break
            candidate = cycle["upcoming"]["full_moon"]

    at = _astronomy_time(now)
    if min(previous.get("next_perigee", 0), previous.get("next_apogee", 0)) > stamp:
        for key in ("next_perigee", "next_apogee"):
            result[key] = previous[key]
    else:
        apsis = SearchLunarApsis(at)
        for _ in range(3):
            value = apsis.time.Utc().replace(tzinfo=UTC).timestamp()
            if value > stamp:
                key = "next_perigee" if apsis.kind == ApsisKind.Pericenter else "next_apogee"
                result.setdefault(key, value)
            if "next_perigee" in result and "next_apogee" in result:
                break
            apsis = NextLunarApsis(apsis)
    metrics = _moon_metrics(at)
    result.update(
        moon_distance=round(metrics["distance_km"]),
        moon_diameter=round(metrics["diameter_arcmin"], 2),
        moon_brightness=round(metrics["brightness_delta"] * 100, 2),
        moon_illumination=round(Illumination(Body.Moon, at).phase_fraction * 100, 2),
    )
    return result


def moon_observation_periods(
    start: float,
    end: float,
    solar_days: tuple[dict, dict],
    lunar_periods: list[tuple[int, int]],
) -> list[tuple[float, float]]:
    """Keep times above the local terrain during the night between two noons."""
    outside_daylight = [
        (first, last)
        for day in solar_days
        for first, last, phase, *_ in day["bands"]
        if phase != "daylight" and first < end and last > start
    ]
    periods = []
    for moon_start, moon_end in lunar_periods:
        for sun_start, sun_end in outside_daylight:
            first = max(start, moon_start, sun_start)
            last = min(end, moon_end, sun_end)
            if first < last:
                if periods and periods[-1][1] == first:
                    periods[-1] = (periods[-1][0], last)
                else:
                    periods.append((first, last))
    return periods


def _crossing(left: int, right: int, is_above: Callable[[int], bool], above: bool) -> int:
    """Locate a bracketed threshold crossing to one second."""
    while right - left > 1:
        middle = (left + right) // 2
        if is_above(middle) == above:
            left = middle
        else:
            right = middle
    return right


class SolarModel:
    """NOAA/Meeus solar position and daily crossings in elapsed UTC seconds."""

    def __init__(
        self, latitude: float, longitude: float, horizon: Horizon, zone: ZoneInfo
    ):
        self.latitude = latitude
        self.longitude = longitude
        self.horizon = horizon
        self.zone = zone
        self._observer = Observer(latitude, longitude)
        self._sin_latitude = math.sin(math.radians(latitude))
        self._cos_latitude = math.cos(math.radians(latitude))

    def position(self, timestamp: float) -> Position:
        """Calculate topocentric-style solar angles using the NOAA equations."""
        mean_longitude, anomaly, eccentricity, longitude, obliquity = _solar_elements(
            timestamp
        )
        declination = math.asin(math.sin(obliquity) * math.sin(longitude))
        y = math.tan(obliquity / 2) ** 2
        equation_of_time = 4 * math.degrees(
            y * math.sin(2 * mean_longitude)
            - 2 * eccentricity * math.sin(anomaly)
            + 4 * eccentricity * y * math.sin(anomaly) * math.cos(2 * mean_longitude)
            - 0.5 * y**2 * math.sin(4 * mean_longitude)
            - 1.25 * eccentricity**2 * math.sin(2 * anomaly)
        )
        hour_angle = math.radians(
            (timestamp / 60 + equation_of_time + 4 * self.longitude) % 1440 / 4 - 180
        )
        projection = self._sin_latitude * math.sin(
            declination
        ) + self._cos_latitude * math.cos(declination) * math.cos(hour_angle)
        elevation = math.degrees(math.asin(max(-1, min(1, projection))))
        azimuth = (
            math.degrees(
                math.atan2(
                    math.sin(hour_angle),
                    math.cos(hour_angle) * self._sin_latitude
                    - math.tan(declination) * self._cos_latitude,
                )
            )
            + 180
        ) % 360
        return Position(
            azimuth, elevation, elevation + _refraction(elevation) + SUN_RADIUS
        )

    def moon_position(self, now: datetime) -> dict:
        """Calculate the apparent position of the Moon for this horizon profile."""
        instant = _astronomy_time(now)
        equator = Equator(Body.Moon, instant, self._observer, ofdate=True, aberration=True)
        moon = equatorial_to_horizontal(
            instant, self._observer, equator.ra, equator.dec, Refraction.Normal
        )
        angular_radius = math.degrees(math.asin(MOON_RADIUS_KM / (equator.dist * KM_PER_AU)))
        upper_limb = min(90, moon.altitude + angular_radius)
        terrain = self.horizon.at(moon.azimuth)
        return {
            "azimuth": moon.azimuth,
            "elevation": moon.altitude,
            "upper_limb": upper_limb,
            "terrain": terrain,
            "above_terrain": upper_limb >= terrain,
        }

    @staticmethod
    def moon_phase(instant: datetime) -> dict:
        """Return the illuminated fraction and the waxing/waning phase."""
        at = _astronomy_time(instant)
        return {
            "illuminated": Illumination(Body.Moon, at).phase_fraction,
            "waxing": MoonPhase(at) < 180,
        }

    def moon_current(self, now: datetime) -> dict:
        """Combine current position, phase and direction of altitude change."""
        step = timedelta(seconds=30)
        before = self.moon_position(now - step)["elevation"]
        after = self.moon_position(now + step)["elevation"]
        return {
            **self.moon_position(now),
            **self.moon_phase(now),
            "rising": after > before,
        }

    @staticmethod
    def moon_metrics(instant: datetime) -> dict:
        """Return the size and distance metrics for the requested instant."""
        return _moon_metrics(_astronomy_time(instant))

    @staticmethod
    def moon_events(day: dict) -> dict:
        """Return read-only phase events shared by profiles in the same time zone."""
        return _moon_events(day["start"], day["end"])

    def moon_periods(self, start: int, end: int) -> list[tuple[int, int]]:
        """Scan only the upper limb for a bounded interval, without building a path."""

        def above_terrain(stamp: int) -> bool:
            return self.moon_position(datetime.fromtimestamp(stamp, UTC))["above_terrain"]

        periods = []
        left = start
        above = above_terrain(left)
        period_start = start
        for right in (*range(start + SAMPLE_SECONDS, end, SAMPLE_SECONDS), end):
            next_above = above_terrain(right)
            if next_above != above:
                crossing = _crossing(left, right, above_terrain, above)
                if above:
                    periods.append((period_start, crossing))
                else:
                    period_start = crossing
                above = next_above
            left = right
        if above and period_start < end:
            periods.append((period_start, end))

        return periods

    def moon_day(self, day: dict) -> dict:
        """Calculate lunar conditions for one local day."""
        periods = self.moon_periods(day["start"], day["end"])
        noon = datetime.combine(date.fromisoformat(day["date"]), time(12), self.zone)
        return {
            "noon": self.moon_phase(noon),
            "metrics": self.moon_metrics(noon),
            "periods": periods,
            **self.moon_events(day),
        }

    def moon_path(self, start: int, end: int, *boundaries: int) -> list[list]:
        """Sample the Moon every five minutes and at any exact day boundaries."""
        result = []
        stamps = {*range(start, end, 300), end, *boundaries}
        for stamp in sorted(stamps):
            position = self.moon_position(datetime.fromtimestamp(stamp, UTC))
            result.append([stamp, position["azimuth"], position["elevation"]])
        return result

    def season_events(self, year: int) -> list[dict]:
        """Name each instant for the profile's hemisphere."""
        return season_events(year, self.zone, self.latitude < 0)

    def next_season_events(self, today: date) -> list[dict]:
        """Find the next occurrence per event and count local calendar days."""
        events = self.season_events(today.year) + self.season_events(today.year + 1)
        upcoming = {}
        for event in events:
            days = (date.fromisoformat(event["date"]) - today).days
            if days >= 0 and event["kind"] not in upcoming:
                upcoming[event["kind"]] = {**event, "days": days}
        return list(upcoming.values())

    def _values(self, position: Position) -> tuple[float, float, float]:
        return (
            position.elevation,
            position.upper_limb - self.horizon.at(position.azimuth),
            position.upper_limb,
        )

    def day(self, day: date, *, details: bool = True) -> dict:
        """Calculate daylight, twilight and all direct-sun intervals for a local day."""
        start = int(datetime.combine(day, time.min, self.zone).timestamp())
        end = int(
            datetime.combine(day + timedelta(days=1), time.min, self.zone).timestamp()
        )
        thresholds = (*PHASE_LIMITS, *GOLDEN_LIMITS) if details else PHASE_LIMITS
        boundaries = {start, end}
        left = start
        before = self._values(self.position(left))
        for right in (*range(start + SAMPLE_SECONDS, end, SAMPLE_SECONDS), end):
            after = self._values(self.position(right))
            for axis, levels in enumerate((thresholds, (0.0,), (0.0,))):
                lower, upper = sorted((before[axis], after[axis]))
                for target in levels:
                    if lower < target <= upper:
                        boundaries.add(
                            _crossing(
                                left,
                                right,
                                lambda stamp, axis=axis, target=target: (
                                    self._values(self.position(stamp))[axis] >= target
                                ),
                                before[axis] >= target,
                            )
                        )
            left, before = right, after
        boundaries = sorted(boundaries)
        intervals: list[Interval] = []
        golden: list[tuple[int, int]] = []
        for left, right in pairwise(boundaries):
            elevation, clearance, upper_limb = self._values(self.position((left + right) / 2))
            phase = PHASES[bisect_right(PHASE_LIMITS, elevation)]
            direct = clearance >= 0
            above_clear_horizon = upper_limb >= 0
            if details and GOLDEN_LIMITS[0] <= elevation < GOLDEN_LIMITS[1]:
                if golden and golden[-1][1] == left:
                    golden[-1] = (golden[-1][0], right)
                else:
                    golden.append((left, right))
            if intervals:
                previous = intervals[-1]
                if (previous.phase, previous.direct, previous.above_clear_horizon) == (
                    phase, direct, above_clear_horizon
                ):
                    left = intervals.pop().start
            intervals.append(Interval(left, right, phase, direct, above_clear_horizon))

        totals = dict.fromkeys((*PHASES, "direct", "terrain_shade", "clear_horizon"), 0)
        direct_periods: list[tuple[int, int]] = []
        for item in intervals:
            seconds = item.end - item.start
            totals[item.phase] += seconds
            if item.direct:
                totals["direct"] += seconds
                if direct_periods and direct_periods[-1][1] == item.start:
                    direct_periods[-1] = (direct_periods[-1][0], item.end)
                else:
                    direct_periods.append((item.start, item.end))
            if item.above_clear_horizon:
                totals["clear_horizon"] += seconds
                if not item.direct:
                    totals["terrain_shade"] += seconds
        bands = []
        for item in intervals:
            for begin, finish, clock_begin, clock_finish in self._clock_segments(
                item.start, item.end
            ):
                bands.append(
                    [begin, finish, item.phase, item.direct, clock_begin, clock_finish,
                     item.above_clear_horizon and not item.direct]
                )
        return {
            "date": day.isoformat(),
            "start": start,
            "end": end,
            "bands": bands,
            "direct": direct_periods,
            "golden": golden,
            "totals": totals,
        }

    def _clock_segments(self, start: int, end: int):
        """Split at offset changes so the year graph uses real wall-clock labels."""
        first = datetime.fromtimestamp(start, self.zone)
        last = datetime.fromtimestamp(end - 1, self.zone)
        if first.utcoffset() == last.utcoffset():
            wall_start = first.hour * 3600 + first.minute * 60 + first.second
            yield start, end, wall_start, wall_start + end - start
            return
        left, right = start, end - 1
        while right - left > 1:
            middle = (left + right) // 2
            if (
                datetime.fromtimestamp(middle, self.zone).utcoffset()
                == first.utcoffset()
            ):
                left = middle
            else:
                right = middle
        yield from self._clock_segments(start, right)
        yield from self._clock_segments(right, end)

    def path(self, day: dict) -> list[list]:
        """Get sun positions at five-minute intervals and at all terrain crossings."""
        start, end = day["start"], day["end"]
        stamps = {start, end, *range(start, end, 300)}
        for first, last in day["direct"]:
            stamps.update((first, last))
        result = []
        for stamp in sorted(stamps):
            pos = self.position(stamp)
            result.append([stamp, pos.azimuth, pos.upper_limb, pos.elevation])
        return result


def next_transitions(
    today: list[tuple[int, int]], tomorrow: list[tuple[int, int]],
    timestamp: float, through: int,
) -> tuple[int | None, int | None]:
    """Find the next beginning and ending of visibility, joining at midnight."""
    periods = list(today)
    for start, end in tomorrow:
        if periods and periods[-1][1] == start:
            periods[-1] = (periods[-1][0], end)
        else:
            periods.append((start, end))
    return (
        next((start for start, _ in periods if timestamp < start < through), None),
        next((end for _, end in periods if timestamp < end < through), None),
    )


def next_matching_day(
    days: list[dict], reference: dict, turns: tuple[str, str]
) -> dict | None:
    """Find the first return to the reference sun duration after the next solstice."""
    target = reference["totals"]["direct"]
    if target == 0:
        limit = (
            date.fromisoformat(reference["date"]) + timedelta(days=366)
        ).isoformat()
        return next(
            (
                day
                for day in days
                if reference["date"] < day["date"] <= limit
                and day["totals"]["direct"] > 0
            ),
            None,
        )

    turn, following_turn = turns
    season = [day for day in days if turn <= day["date"] <= following_turn]
    for before, after in pairwise(season):
        before_delta = before["totals"]["direct"] - target
        after_delta = after["totals"]["direct"] - target
        if after_delta == 0:
            return after
        if before_delta * after_delta < 0:
            if before["date"] > turn and abs(before_delta) <= abs(after_delta):
                return before
            return after

    # Around a solstice, the modeled extremum may differ by a few seconds.
    nearest = min(
        season[1:],
        key=lambda day: abs(day["totals"]["direct"] - target),
        default=None,
    )
    if nearest and abs(nearest["totals"]["direct"] - target) <= 30:
        return nearest
    return None
