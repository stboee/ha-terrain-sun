"""Bounded year storage, shared ephemerides and scheduled transitions."""

import asyncio
import logging
from collections import OrderedDict
from datetime import UTC, date, datetime, timedelta
from hashlib import sha256
from zoneinfo import ZoneInfo

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .engine import astronomy_values
from .events import annual_records, crossed_periods, event_summary, local_bounds

_LOGGER = logging.getLogger(__name__)
MODEL_VERSION = 1
CACHE_SLOTS = 3
LOOKAHEAD = 366


class TimedCoordinator(DataUpdateCoordinator[dict]):
    """Supplement regular polling with one cancellable wake-up at a known boundary."""

    _cancel_wakeup = None
    _wakeup_time = None

    def schedule_boundary(self, stamp):
        if self.config_entry.pref_disable_polling or stamp == self._wakeup_time:
            return
        if self._cancel_wakeup:
            self._cancel_wakeup()
        self._wakeup_time = stamp

        async def wake_up(_now):
            self._wakeup_time = self._cancel_wakeup = None
            await self.async_refresh()

        self._cancel_wakeup = async_track_point_in_utc_time(
            self.hass, wake_up, datetime.fromtimestamp(stamp + 0.05, UTC)
        )

    async def async_shutdown(self):
        if self._cancel_wakeup:
            self._cancel_wakeup()
            self._cancel_wakeup = None
        await super().async_shutdown()


class AstronomyRuntime(TimedCoordinator):
    """Only one instance per installation, independent of the card's primary profile."""

    profile_id = None

    def __init__(self, hass, entry):
        super().__init__(
            hass,
            _LOGGER,
            name="terrain_sun_astronomy",
            config_entry=entry,
            update_interval=timedelta(minutes=15),
        )
        norwegian = hass.config.language.split("-")[0] in ("nb", "nn", "no")
        self.device_info = DeviceInfo(
            identifiers={("terrain_sun", f"{entry.entry_id}:astronomy")},
            name="Terrain Sun – Astronomi" if norwegian else "Terrain Sun – Astronomy",
        )

    async def _async_update_data(self):
        values = await self.hass.async_add_executor_job(
            astronomy_values,
            datetime.now(UTC),
            ZoneInfo(self.hass.config.time_zone),
            self.hass.config.latitude < 0,
            self.data or {},
        )
        self.schedule_boundary(
            min(
                value
                for key, value in values.items()
                if key == "midnight" or key.startswith("next_")
            )
        )
        return values


def year_store(hass, entry_id, profile_id, year):
    slot = year % CACHE_SLOTS
    return Store(
        hass,
        1,
        f"terrain_sun.year.{entry_id}.{profile_id}.{slot}",
        private=True,
        serialize_in_event_loop=False,
    )


async def remove_years(hass, entry_id, profile_id):
    for slot in range(CACHE_SLOTS):
        await year_store(hass, entry_id, profile_id, slot).async_remove()


class AnnualSchedule:
    """Keep at most three years per profile in memory and on disk."""

    def __init__(self, hass, entry_id, profile_id, model, worker):
        self.hass = hass
        self.entry_id = entry_id
        self.profile_id = profile_id
        self.model = model
        self.worker = worker
        self._years = OrderedDict()
        self._lock = asyncio.Lock()
        self._summary_day = None
        self._summary = None
        identity = (MODEL_VERSION, model.zone.key, model.latitude, model.longitude, model.horizon)
        self._key = sha256(repr(identity).encode()).hexdigest()
        self._moon_intervals = OrderedDict()

    def _calculate_year(self, year):
        current = date(year, 1, 1)
        stop = date(year + 1, 1, 1)
        before = self.model.day(current - timedelta(days=1), details=False)
        days = []
        while current < stop:
            days.append(self.model.day(current, details=False))
            current += timedelta(days=1)
        after = self.model.day(stop, details=False)
        seasons = self.model.season_events(year)
        return {
            "year": year,
            "zone": self.model.zone.key,
            "days": days,
            "seasons": seasons,
            "solstices": [
                {"month": item["date"][5:7].lstrip("0"), "date": item["date"]}
                for item in seasons[1::2]
            ],
            **annual_records(days, before, after, self.model.zone),
            "totals": {
                key: sum(day["totals"][key] for day in days)
                for key in ("direct", "daylight", "terrain_shade", "clear_horizon")
            },
        }

    async def async_year(self, year):
        async with self._lock:
            if year not in self._years:
                store = year_store(self.hass, self.entry_id, self.profile_id, year)
                try:
                    saved = await store.async_load()
                except (OSError, HomeAssistantError, ValueError):
                    _LOGGER.warning("Unable to load cached year for %s", self.profile_id)
                    saved = None
                if (
                    isinstance(saved, dict)
                    and saved.get("key") == self._key
                    and saved.get("annual", {}).get("year") == year
                ):
                    result = saved["annual"]
                else:
                    # Serialize expensive computations across all configured sites.
                    async with self.worker:
                        result = await self.hass.async_add_executor_job(self._calculate_year, year)
                    try:
                        await store.async_save({"key": self._key, "annual": result})
                    except (OSError, HomeAssistantError, ValueError):
                        _LOGGER.warning("Unable to persist cached year for %s", self.profile_id)
                self._years[year] = result
                if len(self._years) > CACHE_SLOTS:
                    self._years.popitem(last=False)
            self._years.move_to_end(year)
            return self._years[year]

    async def async_summary(self, today):
        if today != self._summary_day:
            year = await self.async_year(today.year)
            summary = event_summary(today, year)
            if not summary["next_events"]:
                following = await self.async_year(today.year + 1)
                summary = event_summary(today, year, following)
            self._summary = {
                **summary,
                "records": year["records"],
                "sunless_days": year["sunless_days"],
            }
            self._summary_day = today
        return self._summary

    async def async_extended(self, today, lunar, was_visible, needed):
        """Continue a two-day search without inventing crossings at midnight."""
        found = {}
        for offset in range(2, LOOKAHEAD + 1):
            selected = today + timedelta(days=offset)
            if lunar:
                start, end = local_bounds(selected, self.model.zone)
                if selected not in self._moon_intervals:
                    async with self.worker:
                        periods = await self.hass.async_add_executor_job(
                            self.model.moon_periods, start, end
                        )
                    self._moon_intervals[selected] = periods
                    if len(self._moon_intervals) > LOOKAHEAD:
                        self._moon_intervals.popitem(last=False)
                    # Yield between days even in long polar gaps.
                    await asyncio.sleep(0.05)
                periods = self._moon_intervals[selected]
            else:
                year = await self.async_year(selected.year)
                day = year["days"][(selected - date(selected.year, 1, 1)).days]
                start, end, periods = day["start"], day["end"], day["direct"]
            for stamp, rising in crossed_periods(periods, start, end, was_visible):
                if rising in needed:
                    found.setdefault(rising, stamp)
                if needed <= found.keys():
                    return found
            was_visible = bool(periods and periods[-1][1] == end)
        return found
