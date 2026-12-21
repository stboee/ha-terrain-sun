"""Astronomical instants, annual records and Home Assistant-facing values."""

import asyncio
import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import AsyncMock, Mock, patch
from zoneinfo import ZoneInfo

from custom_components.terrain_sun import TerrainRuntime
from custom_components.terrain_sun.binary_sensor import BINARY_SENSORS, SUPERMOON
from custom_components.terrain_sun.engine import Horizon, SolarModel, astronomy_values
from custom_components.terrain_sun.events import (
    LOCAL_EVENTS,
    annual_records,
    crossed_periods,
    event_summary,
    last_solstice,
    local_bounds,
    solstice_delta,
)
from custom_components.terrain_sun.schedule import AnnualSchedule
from custom_components.terrain_sun.sensor import (
    ASTRONOMY_SENSORS,
    SENSORS,
    TerrainSensor,
)

OSLO = ZoneInfo("Europe/Oslo")
FLAT = Horizon((0, 120, 240), (0, 0, 0))
DAY = date(2026, 1, 1)


def sample(i, *periods):
    selected = DAY + timedelta(days=i)
    start, end = local_bounds(selected, OSLO)
    return {
        "date": selected.isoformat(),
        "start": start,
        "end": end,
        "direct": [(start + a * 3600, start + b * 3600) for a, b in periods],
        "totals": {"direct": sum((b - a) * 3600 for a, b in periods), "daylight": 21600},
    }


class EventTests(TestCase):
    def test_solstice_rollover_and_shared_instants(self):
        model = SolarModel(61, 10, FLAT, OSLO)
        self.assertEqual(last_solstice(model, date(2026, 1, 1)), date(2025, 12, 21))
        self.assertEqual(last_solstice(model, date(2026, 6, 21)), date(2026, 6, 21))
        now = datetime(2026, 12, 21, 20, 49, tzinfo=UTC)
        current = astronomy_values(now, OSLO, False, {})
        south = astronomy_values(now, OSLO, True, {})
        self.assertEqual(current["next_winter_solstice"], south["next_summer_solstice"])
        after = astronomy_values(now + timedelta(minutes=2), OSLO, False, current)
        self.assertEqual(datetime.fromtimestamp(after["next_winter_solstice"], OSLO).year, 2027)
        self.assertEqual(model.next_season_events(now.date())[0]["days"], 0)

    def test_supermoon_flag_lasts_all_day_but_next_timestamp_advances(self):
        before = datetime(2026, 12, 24, 0, tzinfo=OSLO)
        a = astronomy_values(before, OSLO, False, {})
        self.assertTrue(a["supermoon_today"])
        self.assertAlmostEqual(a["next_full_moon"], a["next_supermoon"], delta=1)
        self.assertGreater(a["moon_brightness"], 15)
        self.assertGreater(a["moon_illumination"], 99)
        self.assertGreater(a["next_perigee"], a["next_full_moon"])
        b = astronomy_values(before + timedelta(hours=4), OSLO, False, a)
        self.assertTrue(b["supermoon_today"])
        self.assertGreater(b["next_full_moon"], a["next_full_moon"])
        self.assertGreater(b["next_supermoon"], a["next_supermoon"])
        c = astronomy_values(before + timedelta(days=1), OSLO, False, b)
        self.assertFalse(c["supermoon_today"])
        self.assertGreater(c["next_perigee"], b["next_perigee"])
        self.assertEqual(c["next_supermoon"], b["next_supermoon"])

    def test_records_split_intervals_zero_run_and_january_change(self):
        days = [
            sample(0, (9, 11), (13, 15)),
            sample(1),
            sample(2),
            sample(3, (10, 12)),
            sample(4, (7, 14)),
        ]
        result = annual_records(days, sample(-1, (10, 11)), sample(5, (9, 12)), OSLO)
        records = result["records"]
        self.assertEqual(set(records), set(LOCAL_EVENTS))
        self.assertEqual(result["sunless_days"], 2)
        self.assertEqual(records["last_before_winter"]["date"], days[0]["date"])
        self.assertEqual(records["first_after_winter"]["date"], days[3]["date"])
        self.assertEqual(records["shortest_sun"]["date"], days[1]["date"])
        self.assertEqual(records["longest_sun"]["value"], 7 * 3600)
        self.assertEqual(records["largest_loss"]["value"], -4 * 3600)
        self.assertEqual(records["largest_gain"]["value"], 5 * 3600)
        self.assertEqual(records["latest_last_sun"]["value"], 15 * 3600)
        self.assertEqual(records["earliest_first_sun"]["value"], 7 * 3600)
        self.assertIsNone(solstice_delta(days[1], days[0], OSLO)["first"])
        self.assertEqual(solstice_delta(days[3], days[0], OSLO)["last"], -3 * 3600)

    def test_polar_midnight_is_not_an_extra_sunrise(self):
        result = annual_records(
            [sample(0, (0, 24)), sample(1, (0, 24))], sample(-1, (10, 24)), sample(2, (0, 12)), OSLO
        )
        self.assertEqual(set(result["records"]), {"longest_sun", "shortest_sun", "largest_gain"})
        dark = annual_records([sample(0), sample(1)], sample(-1), sample(2), OSLO)
        self.assertEqual(dark, {"records": {}, "sunless_days": 2})
        self.assertEqual(list(crossed_periods([(10, 20)], 10, 20, True)), [])
        self.assertEqual(list(crossed_periods([(12, 20)], 10, 20, True)), [(10, False), (12, True)])

    def test_event_collisions_across_new_year(self):
        first = {
            "seasons": [],
            "records": {"shortest_sun": {"kind": "shortest_sun", "date": "2026-12-31"}},
        }
        second = {
            "seasons": [],
            "records": {
                name: {"kind": name, "date": "2027-01-02"}
                for name in ("latest_first_sun", "largest_gain")
            },
        }
        data = event_summary(date(2026, 12, 31), first, second)
        self.assertEqual(data["days_to_next_event"], 2)
        self.assertEqual(len(data["today_events"]), 1)
        runtime = SimpleNamespace(
            data=data,
            profile_id="home",
            device_info={},
            hass=SimpleNamespace(config=SimpleNamespace(language="nb")),
        )
        desc = next(item for item in SENSORS if item.key == "next_events")
        entity = TerrainSensor(SimpleNamespace(entry_id="abc"), runtime, desc)
        self.assertIn("Seneste morgensol", entity.native_value)
        self.assertEqual(entity.extra_state_attributes["event_types"], list(second["records"]))
        runtime.hass.config.language = "en"
        self.assertIn("Latest first sun", entity.native_value)

    def test_descriptions_and_translations(self):
        for lang in ("nb", "en"):
            path = (
                Path(__file__).resolve().parents[1]
                / "custom_components"
                / "terrain_sun"
                / "translations"
                / f"{lang}.json"
            )
            translations = json.loads(path.read_text())["entity"]
            for platform, descriptions in (
                ("sensor", SENSORS + ASTRONOMY_SENSORS),
                ("binary_sensor", (*BINARY_SENSORS, SUPERMOON)),
            ):
                self.assertEqual(len(descriptions), len({d.key for d in descriptions}))
                self.assertTrue(all(translations[platform][d.key]["name"] for d in descriptions))
        self.assertEqual(
            set(LOCAL_EVENTS), {d.key for d in SENSORS if not d.entity_registry_enabled_default}
        )
        self.assertEqual(len(ASTRONOMY_SENSORS), 13)


class ScheduleTests(IsolatedAsyncioTestCase):
    def schedule(self, horizon=FLAT):
        hass = SimpleNamespace(async_add_executor_job=asyncio.to_thread)
        return AnnualSchedule(
            hass, "entry", "home", SolarModel(61, 10, horizon, OSLO), asyncio.Lock()
        )

    async def test_persistent_cache_and_invalidations(self):
        cache = SimpleNamespace(async_load=AsyncMock(return_value=None), async_save=AsyncMock())
        with patch("custom_components.terrain_sun.schedule.year_store", return_value=cache):
            a = self.schedule()
            a._calculate_year = Mock(return_value={"year": 2026})
            await asyncio.gather(a.async_year(2026), a.async_year(2026))
            a._calculate_year.assert_called_once()
            cache.async_load.return_value = json.loads(
                json.dumps(cache.async_save.call_args.args[0])
            )
            b = self.schedule()
            b._calculate_year = Mock(side_effect=AssertionError("cache miss"))
            self.assertEqual(await b.async_year(2026), {"year": 2026})
            c = self.schedule(Horizon((0, 120, 240), (1, 0, 0)))
            c._calculate_year = Mock(return_value={"year": 2026})
            await c.async_year(2026)
            c._calculate_year.assert_called_once()
            with patch("custom_components.terrain_sun.schedule.MODEL_VERSION", 3):
                self.assertNotEqual(self.schedule()._key, a._key)

    async def test_long_solar_gap_and_cached_moon_search(self):
        a = self.schedule()
        a.async_year = AsyncMock(
            return_value={"days": [sample(i) for i in range(51)] + [sample(51, (10, 13))]}
        )
        found = await a.async_extended(DAY, False, False, {True, False})
        self.assertEqual((found[True], found[False]), sample(51, (10, 13))["direct"][0])
        a.model.moon_periods = Mock(side_effect=[[], [(sample(3)["start"], sample(3)["end"])], []])
        moon = await a.async_extended(DAY, True, False, {True, False})
        self.assertEqual(moon, {True: sample(3)["start"], False: sample(3)["end"]})
        self.assertEqual(await a.async_extended(DAY, True, False, {True, False}), moon)
        self.assertEqual(a.model.moon_periods.call_count, 3)

    async def test_remaining_sun_only_counts_future_visible_seconds(self):
        now = datetime(2026, 1, 1, 10, tzinfo=OSLO)
        day = sample(0, (9, 11), (13, 15))
        runtime = SimpleNamespace(
            model=SolarModel(61, 10, FLAT, OSLO),
            _jobs=set(),
            async_daily=AsyncMock(return_value=({"day": day}, sample(1))),
            _transitions=Mock(return_value=(None, None)),
        )
        values = await TerrainRuntime.async_current(runtime, now)
        self.assertEqual(values["remaining"], 3 * 3600)
        self.assertEqual(values["solar_clearance"] >= 0, values["direct"])
        self.assertEqual(values["first_direct_sun"], day["direct"][0][0])
        self.assertEqual(values["last_direct_sun"], day["direct"][-1][1])
