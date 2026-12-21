"""Regression tests for the solar model and local-day partition."""

import unittest
from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

from custom_components.terrain_sun.engine import (
    ConflictingCoordinatesError,
    Horizon,
    SolarModel,
    moon_observation_periods,
    next_matching_day,
    next_transitions,
    parse_horizon,
)

OSLO = ZoneInfo("Europe/Oslo")
FLAT = Horizon((0, 90, 180, 270), (0, 0, 0, 0))


class SolarTest(unittest.TestCase):
    def test_season_events_use_local_dates_and_hemisphere(self):
        north = SolarModel(61.115, 10.466, FLAT, OSLO)
        self.assertEqual(
            [(event["kind"], event["date"]) for event in north.season_events(2026)],
            [
                ("spring_equinox", "2026-03-20"),
                ("summer_solstice", "2026-06-21"),
                ("autumn_equinox", "2026-09-23"),
                ("winter_solstice", "2026-12-21"),
            ],
        )
        west = SolarModel(39.7, -105, FLAT, ZoneInfo("America/Denver"))
        self.assertEqual(west.season_events(2026)[2]["date"], "2026-09-22")
        south = SolarModel(-33.4, -70.7, FLAT, ZoneInfo("America/Santiago"))
        self.assertEqual(south.season_events(2026)[0]["kind"], "autumn_equinox")
        self.assertEqual(south.season_events(2026)[1]["kind"], "winter_solstice")

    def test_season_countdown_includes_today_and_rolls_into_next_year(self):
        model = SolarModel(61.115, 10.466, FLAT, OSLO)
        today = date(2026, 12, 21)
        upcoming = model.next_season_events(today)
        self.assertEqual(len(upcoming), 4)
        first = upcoming[0]
        self.assertEqual(first["kind"], "winter_solstice")
        self.assertEqual(first["date"], today.isoformat())
        self.assertEqual(first["days"], 0)
        self.assertEqual(datetime.fromtimestamp(first["time"], OSLO).strftime("%Y-%m-%d %H:%M"),
                         "2026-12-21 21:50")
        self.assertTrue(all(event["date"].startswith("2027-") for event in upcoming[1:]))
        self.assertEqual(
            [event["days"] for event in upcoming],
            [(date.fromisoformat(event["date"]) - today).days for event in upcoming],
        )

    def test_matching_day_uses_first_crossing_after_solstice(self):
        reference = {"date": "2026-11-19", "totals": {"direct": 500}}
        days = [
            {"date": day, "totals": {"direct": seconds}}
            for day, seconds in (
                ("2026-11-20", 500),
                ("2026-12-21", 100),
                ("2027-01-21", 470),
                ("2027-01-22", 510),
                ("2027-01-23", 500),
            )
        ]
        turns = ("2026-12-21", "2027-06-21")
        self.assertEqual(next_matching_day(days, reference, turns), days[3])

    def test_matching_day_handles_no_sun_and_near_extremum(self):
        reference = {"date": "2026-12-20", "totals": {"direct": 0}}
        solstice = {"date": "2026-12-21", "totals": {"direct": 0}}
        first_sun = {"date": "2027-01-02", "totals": {"direct": 125}}
        turns = ("2026-12-21", "2027-06-21")
        self.assertEqual(
            next_matching_day([solstice, first_sun], reference, turns), first_sun
        )
        self.assertIsNone(next_matching_day([solstice], reference, turns))

        reference["totals"]["direct"] = 110
        solstice["totals"]["direct"] = 112
        self.assertEqual(
            next_matching_day([solstice, first_sun], reference, turns), first_sun
        )
        self.assertIsNone(next_matching_day([solstice], reference, turns))

    def test_wrap_and_coordinates(self):
        horizon, coordinates = parse_horizon(
            "# 33.1°S, 18.4°E\n350 3\n170 7\n10 5\n260 0\n90 5"
        )
        self.assertEqual(coordinates, (-33.1, 18.4))
        self.assertAlmostEqual(horizon.at(0), 4)
        self.assertAlmostEqual(horizon.at(360), 4)
        self.assertAlmostEqual(horizon.at(-5), 3.5)

    def test_coordinate_headers_ignore_comments_and_reject_conflicts(self):
        header = "# 61.12345°N, 10.54321°E 0m +2m"
        points = "0 2\n90 3\n180 3\n270 2"
        _, coordinates = parse_horizon(f"{header}\n# 5 N, 3 E sensor\n{points}")
        self.assertEqual(coordinates, (61.12345, 10.54321))
        with self.assertRaises(ConflictingCoordinatesError):
            parse_horizon(f"{header}\n# 5 N, 3 E\n{points}")

    def test_flat_and_depressed_horizons_never_count_terrain_shade(self):
        for altitude in (0, -2):
            horizon = Horizon(FLAT.bearings, (altitude,) * 4)
            model = SolarModel(61.115, 10.466, horizon, OSLO)
            for selected in (date(2026, 3, 20), date(2026, 6, 21), date(2026, 12, 21)):
                with self.subTest(altitude=altitude, selected=selected):
                    day = model.day(selected, details=False)
                    self.assertEqual(day["totals"]["terrain_shade"], 0)
                    self.assertFalse(any(band[6] for band in day["bands"]))
                    self.assertGreaterEqual(day["totals"]["direct"], day["totals"]["clear_horizon"])

    def test_invalid_profiles(self):
        for raw in ("45 4\n60 2", "0 2\n90 3\n180 91\n270 2", "0 1\n360 2"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_horizon(raw)

    def test_standard_sunrise_and_sunset_for_lillehammer(self):
        model = SolarModel(61.115, 10.466, FLAT, OSLO)
        result = model.day(date(2026, 11, 19))
        phases = [band for band in result["bands"] if band[2] == "daylight"]
        rise = datetime.fromtimestamp(phases[0][0], OSLO)
        setting = datetime.fromtimestamp(phases[-1][1], OSLO)
        self.assertLess(abs((rise.hour * 60 + rise.minute) - (8 * 60 + 33)), 3)
        self.assertLess(abs((setting.hour * 60 + setting.minute) - (15 * 60 + 32)), 3)

    def test_path_includes_both_altitudes_for_horizon_and_twilight(self):
        model = SolarModel(61.115, 10.466, FLAT, OSLO)
        day = model.day(date(2026, 11, 20))
        stamp, azimuth, upper_limb, elevation = max(
            model.path(day), key=lambda point: point[3]
        )
        position = model.position(stamp)
        self.assertEqual(
            (azimuth, upper_limb, elevation),
            (position.azimuth, position.upper_limb, position.elevation),
        )
        self.assertGreater(upper_limb, elevation)

    def test_moon_path_includes_both_local_midnights_on_clock_changes(self):
        model = SolarModel(61.115, 10.466, FLAT, OSLO)
        for selected, hours in ((date(2026, 3, 29), 23), (date(2026, 10, 25), 25)):
            with self.subTest(day=selected):
                day = model.day(selected)
                start, end = day["start"], day["end"]
                path = model.moon_path(start, end)
                self.assertEqual([point[0] for point in path], list(range(start, end + 1, 300)))
                self.assertEqual(len(path), hours * 12 + 1)
                stamp, azimuth, elevation = path[len(path) // 2]
                position = model.moon_position(datetime.fromtimestamp(stamp, OSLO))
                self.assertEqual(
                    (azimuth, elevation), (position["azimuth"], position["elevation"])
                )
                self.assertTrue(all(0 <= point[1] < 360 and abs(point[2]) <= 90 for point in path))

    def test_ridge_splits_moon_periods_at_upper_limb_crossings(self):
        ridge = Horizon((0, 130, 160, 175, 185, 200, 230, 315), (0, 0, 0, 50, 50, 0, 0, 0))
        model = SolarModel(61.115, 10.466, ridge, OSLO)
        selected = date(2026, 11, 9)
        day = model.day(selected)
        periods = model.moon_day(day)["periods"]
        self.assertEqual(len(periods), 2)
        self.assertLess(periods[0][1], periods[1][0])
        for start, end in periods:
            start_pos = model.moon_position(datetime.fromtimestamp(start, OSLO))
            self.assertTrue(start_pos["above_terrain"])
            self.assertEqual(start_pos["terrain"], ridge.at(start_pos["azimuth"]))
            self.assertGreater(start_pos["upper_limb"], start_pos["elevation"])
            for stamp in (start - 1, end):
                self.assertFalse(model.moon_position(datetime.fromtimestamp(stamp, OSLO))["above_terrain"])
        for hour, rising in ((10, True), (14, False)):
            position = model.moon_current(datetime(2026, 11, 9, hour, tzinfo=OSLO))
            self.assertEqual(position["rising"], rising)

    def test_moon_periods_respect_local_midnights_when_visible_all_day(self):
        low = Horizon(FLAT.bearings, (-90,) * 4)
        model = SolarModel(61.115, 10.466, low, OSLO)
        for selected, hours in ((date(2026, 3, 29), 23), (date(2026, 10, 25), 25)):
            with self.subTest(day=selected):
                day = model.day(selected)
                start, end = day["start"], day["end"]
                self.assertEqual(end - start, hours * 3600)
                self.assertEqual(model.moon_day(day)["periods"], [(start, end)])

    def test_new_and_full_moon_use_local_day_of_phase_event(self):
        # US Naval Observatory primary phases for 2026, in UTC.
        west = SolarModel(61.115, 10.466, FLAT, ZoneInfo("America/Los_Angeles"))
        north = SolarModel(61.115, 10.466, FLAT, OSLO)
        cases = (
            (west, date(2026, 11, 8), "new_moon", datetime(2026, 11, 9, 7, 2, tzinfo=UTC)),
            (north, date(2026, 11, 24), "full_moon", datetime(2026, 11, 24, 14, 53, tzinfo=UTC)),
        )
        for model, selected, kind, reference in cases:
            with self.subTest(day=selected):
                event = model.moon_day(model.day(selected))["event"]
                self.assertEqual(event["kind"], kind)
                self.assertLess(abs(event["time"] - reference.timestamp()), 120)
        next_day = west.moon_day(west.day(date(2026, 11, 9)))
        self.assertIsNone(next_day["event"])
        self.assertTrue(next_day["noon"]["waxing"])
        self.assertLess(next_day["noon"]["illuminated"], 0.01)

    def test_upcoming_moon_events_are_first_of_each_kind_after_selected_day(self):
        model = SolarModel(61.115, 10.466, FLAT, OSLO)
        before = model.moon_events(model.day(date(2026, 11, 23)))
        full_day = model.day(date(2026, 11, 24))
        on_full = model.moon_events(full_day)
        self.assertIsNone(before["event"])
        self.assertEqual(on_full["event"]["kind"], "full_moon")
        self.assertLess(abs(before["upcoming"]["full_moon"] - on_full["event"]["time"]), 2)

        # US Naval Observatory primary phases for 2026, in UTC.
        references = {
            "new_moon": datetime(2026, 12, 9, 0, 52, tzinfo=UTC),
            "full_moon": datetime(2026, 12, 24, 1, 28, tzinfo=UTC),
        }
        self.assertEqual(on_full["upcoming"].keys(), references.keys())
        for kind, reference in references.items():
            with self.subTest(kind=kind):
                stamp = on_full["upcoming"][kind]
                self.assertGreaterEqual(stamp, full_day["end"])
                self.assertLess(abs(stamp - reference.timestamp()), 120)

        new_day = model.day(date(2026, 12, 9))
        on_new = model.moon_events(new_day)
        self.assertEqual(on_new["event"]["kind"], "new_moon")
        self.assertGreaterEqual(on_new["upcoming"]["new_moon"], new_day["end"])
        self.assertEqual(datetime.fromtimestamp(on_new["upcoming"]["new_moon"], OSLO).year, 2027)

    def test_moon_distance_and_brightness_on_an_ordinary_selected_date(self):
        model = SolarModel(61.115, 10.466, FLAT, OSLO)
        selected = date(2026, 12, 11)
        metrics = model.moon_day(model.day(selected))["metrics"]
        self.assertEqual(datetime.fromtimestamp(metrics["time"], OSLO), datetime(2026, 12, 11, 12, tzinfo=OSLO))
        self.assertGreater(metrics["distance_km"], 384_400)
        self.assertLess(metrics["diameter_delta"], 0)
        self.assertLess(metrics["brightness_delta"], metrics["diameter_delta"])

    def test_full_moon_uses_its_own_orbital_distance_range(self):
        model = SolarModel(61.115, 10.466, FLAT, OSLO)
        november = model.moon_events(model.day(date(2026, 11, 23)))["next_full_moon"]
        self.assertGreater(november["distance_km"], 360_000)
        self.assertTrue(november["supermoon"])

        before = model.moon_events(model.day(date(2026, 12, 23)))["next_full_moon"]
        full = model.moon_events(model.day(date(2026, 12, 24)))["event"]
        self.assertAlmostEqual(before["time"], full["time"], delta=1)
        self.assertTrue(full["supermoon"])
        self.assertAlmostEqual(full["distance_km"], 356_740, delta=40)
        self.assertAlmostEqual(full["diameter_arcmin"], 33.5, delta=0.1)
        self.assertAlmostEqual(full["diameter_delta"], 0.078, delta=0.001)
        self.assertAlmostEqual(full["brightness_delta"], 0.16, delta=0.003)
        self.assertAlmostEqual(
            full["perigee_time"], datetime(2026, 12, 24, 9, 30, tzinfo=OSLO).timestamp(), delta=180
        )

        march = model.moon_events(model.day(date(2027, 3, 21)))["next_full_moon"]
        self.assertFalse(march["supermoon"])

    def test_observation_periods_join_across_midnight_and_exclude_daylight(self):
        first = {"bands": [(0, 60, "daylight"), (60, 72, "civil"), (72, 100, "night")]}
        second = {"bands": [(100, 135, "night"), (135, 142, "civil"), (142, 200, "daylight")]}
        periods = moon_observation_periods(
            50, 150, (first, second), [(45, 71), (90, 100), (100, 122), (135, 160)]
        )
        self.assertEqual(periods, [(60, 71), (90, 122), (135, 142)])
        self.assertEqual(moon_observation_periods(50, 150, (first, second), []), [])

    def test_ridge_splits_direct_sun(self):
        horizon = Horizon(
            (0, 130, 155, 175, 185, 205, 230, 315), (1, 1, 1, 60, 60, 1, 1, 1)
        )
        model = SolarModel(61.2, 10.4, horizon, OSLO)
        day = model.day(date(2026, 6, 21))
        periods = day["direct"]
        self.assertEqual(len(periods), 2)
        self.assertLess(periods[0][1], periods[1][0])
        self.assertEqual(
            day["totals"]["direct"], sum(end - start for start, end in periods)
        )
        self.assertEqual(
            day["totals"]["clear_horizon"],
            day["totals"]["direct"] + day["totals"]["terrain_shade"],
        )
        tomorrow = model.day(date(2026, 6, 22))
        self.assertEqual(
            next_transitions(periods, tomorrow["direct"], periods[0][0], tomorrow["end"]),
            (periods[1][0], periods[0][1]),
        )
        self.assertTrue(
            {value for pair in periods for value in pair}.issubset(
                point[0] for point in model.path(day)
            )
        )

    def test_never_clears_terrain(self):
        model = SolarModel(61.2, 10.4, Horizon(FLAT.bearings, (80,) * 4), OSLO)
        day = model.day(date(2026, 12, 21))
        self.assertEqual(day["direct"], [])
        self.assertEqual(day["totals"]["terrain_shade"], day["totals"]["clear_horizon"])
        tomorrow = model.day(date(2026, 12, 22))
        self.assertEqual(
            next_transitions(day["direct"], tomorrow["direct"], day["start"], tomorrow["end"]),
            (None, None),
        )

    def test_next_transitions_join_continuous_visibility_at_midnight(self):
        today = [(10, 20), (35, 100)]
        tomorrow = [(100, 120), (150, 200)]
        self.assertEqual(next_transitions(today, tomorrow, 90, 200), (150, 120))
        self.assertEqual(next_transitions(today, tomorrow, 121, 200), (150, None))
        self.assertEqual(next_transitions([(0, 100)], [(100, 200)], 90, 200), (None, None))

    def test_a_real_transition_at_midnight_is_reported(self):
        self.assertEqual(next_transitions([(20, 100)], [(110, 190)], 90, 200), (110, 100))
        self.assertEqual(next_transitions([], [(100, 190)], 90, 200), (100, 190))

    def test_dst_duration_and_clock_bands(self):
        model = SolarModel(61.2, 10.4, FLAT, OSLO)
        for day, hours in ((date(2026, 3, 29), 23), (date(2026, 10, 25), 25)):
            with self.subTest(day=day):
                data = model.day(day)
                self.assertEqual(data["end"] - data["start"], hours * 3600)
                self.assertEqual(sum(b[1] - b[0] for b in data["bands"]), hours * 3600)
                self.assertEqual(data["bands"][0][4], 0)
                self.assertEqual(data["bands"][-1][5], 86400)
                self.assertTrue(
                    all(a[1] == b[0] for a, b in zip(data["bands"], data["bands"][1:]))
                )


if __name__ == "__main__":
    unittest.main()
