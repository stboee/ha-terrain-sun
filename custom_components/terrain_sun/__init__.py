"""Home Assistant integration for the local terrain horizon."""

from __future__ import annotations

import asyncio
import logging
from collections import OrderedDict
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from unicodedata import combining, normalize
from zoneinfo import ZoneInfo

import probatio as vol
from aiohttp import web
from aiohttp.helpers import content_disposition_header
from homeassistant.auth.permissions.const import CAT_CONFIG_ENTRIES
from homeassistant.components import lovelace, websocket_api
from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import (
    KEY_HASS,
    HomeAssistantView,
    StaticPathConfig,
    require_admin,
)
from homeassistant.components.lovelace.resources import ResourceStorageCollection
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_CORE_CONFIG_UPDATE, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.loader import async_get_integration

from .engine import (
    PHASE_LIMITS,
    Horizon,
    SolarModel,
    moon_observation_periods,
    next_matching_day,
    next_transitions,
)
from .events import last_solstice, solstice_delta
from .profile_data import export_horizon, export_profile
from .schedule import AnnualSchedule, AstronomyRuntime, TimedCoordinator, remove_years

DOMAIN = "terrain_sun"
PLATFORMS = (Platform.BINARY_SENSOR, Platform.SENSOR, Platform.SELECT)
RESOURCE = "/terrain_sun/terrain-sun.js"
DEFAULT_PROFILE = "default_profile"
_LOGGER = logging.getLogger(__name__)


class TerrainRuntime(TimedCoordinator):
    """Cache chart data and update the current conditions on the server."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, profile_id: str, profile: dict):
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{profile_id}",
            config_entry=entry,
            update_interval=timedelta(minutes=1),
        )
        self.profile_id = profile_id
        self.profile_name = profile["name"]
        self.peaks = profile.get("peaks", [])
        self.panorama_id = profile.get("panorama_id")
        self.device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{entry.entry_id}_{profile_id}")},
            name=f"Terrain Sun – {self.profile_name}",
        )
        horizon = Horizon(tuple(profile["bearings"]), tuple(profile["elevations"]))
        lat, lon = profile["coordinates"] or (hass.config.latitude, hass.config.longitude)
        self.model = SolarModel(lat, lon, horizon, ZoneInfo(hass.config.time_zone))
        self._days: OrderedDict[date, dict] = OrderedDict()
        self._moon_paths: OrderedDict[tuple[int, ...], list[list]] = OrderedDict()
        self._moon_days: OrderedDict[int, dict] = OrderedDict()
        worker = hass.data.setdefault(DOMAIN, {}).setdefault("annual_worker", asyncio.Lock())
        self.schedule = AnnualSchedule(hass, entry.entry_id, profile_id, self.model, worker)
        self._day_lock = asyncio.Lock()
        self._daily = OrderedDict()
        self._extended = {}
        self._jobs = set()
        self._events_date = None
        self._events = {}

    async def _async_day(self, today: date) -> dict:
        """Return cached day data. Copy any nested values before changing them."""
        async with self._day_lock:
            if today not in self._days:
                day = await self.hass.async_add_executor_job(self.model.day, today)
                path = await self.hass.async_add_executor_job(self.model.path, day)
                self._days[today] = {**day, "path": path}
                if len(self._days) > 12:
                    self._days.popitem(last=False)
            self._days.move_to_end(today)
            return self._days[today]

    async def async_moon_path(self, day: dict, *, round_window: bool = False) -> list[list]:
        """Cache lunar samples, with room for both north crossings when requested."""
        start, end = day["start"], day["end"]
        window = 30 * 3600
        bounds = (start - window, end + window, start, end) if round_window else (start, end)
        async with self._day_lock:
            if bounds not in self._moon_paths:
                self._moon_paths[bounds] = await self.hass.async_add_executor_job(
                    self.model.moon_path, *bounds
                )
                if len(self._moon_paths) > 12:
                    self._moon_paths.popitem(last=False)
            self._moon_paths.move_to_end(bounds)
            return self._moon_paths[bounds]

    async def async_moon_details(self, day: dict, now: datetime | None) -> dict:
        """Return lunar data with optional live values. Treat nested values as read-only."""
        start = day["start"]
        async with self._day_lock:
            if start not in self._moon_days:
                self._moon_days[start] = await self.hass.async_add_executor_job(
                    self.model.moon_day, day
                )
                if len(self._moon_days) > 12:
                    self._moon_days.popitem(last=False)
            self._moon_days.move_to_end(start)
            details = self._moon_days[start]
        if now is None:
            return details
        live = await self.hass.async_add_executor_job(self.model.moon_current, now)
        return {**details, "current": live}

    async def async_supermoon_night(self, day: dict, events: dict | None) -> dict | None:
        """Find local observing periods the evening before and on a supermoon date."""
        if events is None:
            events = await self.hass.async_add_executor_job(self.model.moon_events, day)
        full_moon = events["event"]
        if not full_moon or full_moon["kind"] != "full_moon":
            full_moon = events["next_full_moon"]
        if not full_moon["supermoon"]:
            return None

        selected = date.fromisoformat(day["date"])
        next_date = selected + timedelta(days=1)
        zone = self.model.zone
        event_date = datetime.fromtimestamp(full_moon["time"], zone).date()
        if event_date not in (selected, next_date):
            return None

        following_day = await self._async_day(next_date)
        first, second = await asyncio.gather(
            self.async_moon_details(day, None),
            self.async_moon_details(following_day, None),
        )
        start = datetime.combine(selected, time(12), zone).timestamp()
        end = datetime.combine(next_date, time(12), zone).timestamp()
        return {
            "time": full_moon["time"],
            "periods": moon_observation_periods(
                start, end, (day, following_day), first["periods"] + second["periods"]
            ),
        }

    async def async_year(self, year: int) -> dict:
        return await self.schedule.async_year(year)

    def _start_job(self, key, compute):
        if key in self._jobs:
            return
        self._jobs.add(key)

        async def run():
            try:
                await compute()
                await self.async_refresh()
            except Exception:
                _LOGGER.exception("Background calculation failed for %s", self.profile_id)
            finally:
                self._jobs.discard(key)

        self.config_entry.async_create_background_task(
            self.hass, run(), f"terrain_sun_{self.profile_id}_{key}", eager_start=False
        )

    def _transitions(self, today, lunar, periods, following, stamp, end):
        near = next_transitions(periods, following, stamp, end)
        if None not in near:
            return near
        key = (today, lunar)
        far = self._extended.get(key, {})
        needed = {rising for rising, value in zip((True, False), near)
                  if value is None and rising not in far}
        if needed:
            async def search():
                visible = bool(following and following[-1][1] == end)
                found = await self.schedule.async_extended(today, lunar, visible, needed)
                self._extended[key] = {**far, **{side: found.get(side) for side in needed}}

            self._start_job(key, search)
        return tuple(value if value is not None else far.get(rising)
                     for rising, value in zip((True, False), near))

    async def _async_update_data(self) -> dict:
        now = datetime.now(UTC)
        today = now.astimezone(self.model.zone).date()
        current = await self.async_current(now, include_moon=True)
        if self._events_date != today:
            async def load_summary():
                self._events = await self.schedule.async_summary(today)
                self._events_date = today

            self._start_job(("events", today), load_summary)
        else:
            current.update(self._events)
        self._extended = {key: data for key, data in self._extended.items() if key[0] == today}
        # Midnight updates the daily values. A change in free-horizon visibility
        # may also change the shade sensor without a terrain crossing.
        boundaries = [current["day"]["end"], current["next"],
                      current["next_moon_above_terrain"], current["next_moon_below_terrain"]]
        boundaries.extend(band[1] for band in current["day"]["bands"])
        self.schedule_boundary(min(value for value in boundaries if value and value > now.timestamp()))
        return current

    async def async_matching_day(self, reference_date: date) -> dict | None:
        year = await self.async_year(reference_date.year)
        days = year["days"]
        reference = days[(reference_date - date(reference_date.year, 1, 1)).days]
        following_year = reference_date.year + 1
        upcoming_seasons = await self.hass.async_add_executor_job(
            self.model.season_events, following_year
        )
        solstices = year["solstices"] + upcoming_seasons[1::2]
        turn, following_turn, *_ = (
            event["date"] for event in solstices if event["date"] > reference["date"]
        )
        turns = turn, following_turn
        no_sun = reference["totals"]["direct"] == 0
        if not no_sun and date.fromisoformat(following_turn).year == following_year:
            upcoming = await self.async_year(following_year)
            days = days + upcoming["days"]
        match = next_matching_day(days, reference, turns)
        if match is None and no_sun:
            upcoming = await self.async_year(following_year)
            match = next_matching_day(days + upcoming["days"], reference, turns)
        if match is None:
            return None
        return {"date": match["date"], "duration": match["totals"]["direct"]}

    async def async_daily(self, selected: date) -> tuple[dict, dict]:
        """Get the selected day, its comparisons and tomorrow's transition data."""
        if selected in self._daily:
            self._daily.move_to_end(selected)
            return self._daily[selected]
        last_week, yesterday, day, tomorrow, next_week = await asyncio.gather(
            *(
                self._async_day(selected + timedelta(days=offset))
                for offset in (-7, -1, 0, 1, 7)
            )
        )
        turn = await self.hass.async_add_executor_job(last_solstice, self.model, selected)
        reference = await self._async_day(turn)
        direct_seconds = day["totals"]["direct"]
        result = {
            "zone": self.model.zone.key,
            "day": day,
            "since_solstice": solstice_delta(day, reference, self.model.zone),
            "yesterday_delta": direct_seconds - yesterday["totals"]["direct"],
            "tomorrow_delta": tomorrow["totals"]["direct"] - direct_seconds,
            "last_week_delta": direct_seconds - last_week["totals"]["direct"],
            "next_week_delta": next_week["totals"]["direct"] - direct_seconds,
        }, tomorrow
        self._daily[selected] = result
        if len(self._daily) > 6:
            self._daily.popitem(last=False)
        return result

    async def async_current(self, now: datetime | None = None, *, include_moon: bool = False) -> dict:
        now = now or datetime.now(UTC)
        today = now.astimezone(self.model.zone).date()
        daily, tomorrow = await self.async_daily(today)
        day = daily["day"]
        stamp = now.timestamp()
        pos = self.model.position(stamp)
        terrain = self.model.horizon.at(pos.azimuth)
        direct = pos.upper_limb >= terrain
        sun_start, sun_end = self._transitions(
            today, False, day["direct"], tomorrow["direct"], stamp, tomorrow["end"]
        )
        current = {
            **daily,
            "time": int(stamp),
            "azimuth": pos.azimuth,
            "elevation": pos.elevation,
            "upper_limb": pos.upper_limb,
            "sunless_today": not day["direct"],
            "first_direct_sun": day["direct"][0][0] if day["direct"] else None,
            "last_direct_sun": day["direct"][-1][1] if day["direct"] else None,
            "solar_clearance": pos.upper_limb - terrain,
            "remaining": sum(max(0, last - max(first, stamp)) for first, last in day["direct"]),
            "terrain": terrain,
            "direct": direct,
            "next": min((event for event in (sun_start, sun_end) if event is not None), default=None),
            "search_pending": (today, False) in self._jobs,
            "next_direct_sun_start": sun_start,
            "next_direct_sun_end": sun_end,
            "terrain_shade_now": pos.upper_limb >= 0 and not direct,
        }
        if not include_moon:
            return current

        moon_today, moon_tomorrow, moon = await asyncio.gather(
            self.async_moon_details(day, None),
            self.async_moon_details(tomorrow, None),
            self.hass.async_add_executor_job(self.model.moon_position, now),
        )
        moon_start, moon_end = self._transitions(
            today, True, moon_today["periods"], moon_tomorrow["periods"], stamp, tomorrow["end"]
        )
        return {
            **current,
            "moon_above_terrain": moon["above_terrain"],
            "moon_clearance": moon["upper_limb"] - moon["terrain"],
            "moon_duration": sum(end - start for start, end in moon_today["periods"]),
            "next_moon_above_terrain": moon_start,
            "next_moon_below_terrain": moon_end,
        }


class ProfileRuntimes(dict[str, TerrainRuntime]):
    """Iterate only over real profiles, keeping the shared device separate."""

    astronomy: AstronomyRuntime


type TerrainConfigEntry = ConfigEntry[ProfileRuntimes]


def default_profile_id(entry: TerrainConfigEntry) -> str:
    profiles = entry.data["profiles"]
    selected = entry.options.get(DEFAULT_PROFILE)
    return selected if selected in profiles else next(iter(profiles))


def sorted_profiles(profiles: dict, language: str) -> list[tuple[str, dict]]:
    """Sort displayed names without changing the stored order or profile IDs."""
    norwegian = language.lower().split("-")[0] in ("nb", "nn", "no")
    # Keep Æ, Ø and Å after Z before stripping combining marks from other letters.
    alphabet = str.maketrans(
        {"æ": "\ufff0", "ø": "\ufff1", "å": "\ufff2"} if norwegian else {"æ": "ae", "ø": "o"}
    )

    def sort_key(item):
        name = normalize("NFC", item[1]["name"].casefold())
        base = normalize("NFD", name.translate(alphabet))
        return "".join(letter for letter in base if not combining(letter)), name

    return sorted(profiles.items(), key=sort_key)


@callback
def async_set_default_profile(
    hass: HomeAssistant, entry: TerrainConfigEntry, profile_id: str
) -> None:
    """Save the dashboard default and notify its select entity."""
    if hass.config_entries.async_update_entry(
        entry, options={**entry.options, DEFAULT_PROFILE: profile_id}
    ):
        async_dispatcher_send(hass, f"{DOMAIN}_{entry.entry_id}_{DEFAULT_PROFILE}")


def profile_lock(hass: HomeAssistant) -> asyncio.Lock:
    """Serialize profile and panorama changes, including during first setup."""
    return hass.data.setdefault(DOMAIN, {}).setdefault("profile_lock", asyncio.Lock())


def panorama_store(hass: HomeAssistant, panorama_id: str) -> Store:
    """Store images separately so profile configuration stays small."""
    return Store(hass, 1, f"{DOMAIN}.panorama.{panorama_id}", private=True)


async def async_remove_unused_panorama(hass: HomeAssistant, panorama_id: str | None) -> None:
    if panorama_id is None or any(
        profile.get("panorama_id") == panorama_id
        for entry in hass.config_entries.async_entries(DOMAIN)
        for profile in entry.data.get("profiles", {}).values()
    ):
        return
    await panorama_store(hass, panorama_id).async_remove()


class TerrainDownloadView(HomeAssistantView):
    """Download a profile or its active horizon file."""

    url = "/api/terrain_sun/{kind:horizon|profile}/{entry_id}/{profile_id}"
    name = "api:terrain_sun:download"

    @require_admin(perm_category=CAT_CONFIG_ENTRIES, permission="add")
    async def get(self, request, kind, entry_id, profile_id):
        hass = request.app[KEY_HASS]
        async with profile_lock(hass):
            entry = hass.config_entries.async_get_entry(entry_id)
            if entry is None or entry.domain != DOMAIN:
                raise web.HTTPNotFound()
            profile = entry.data.get("profiles", {}).get(profile_id)
            if profile is None:
                raise web.HTTPNotFound()
            runtime_entry = hass.data[DOMAIN]["entries"].get(entry_id)
            runtime = runtime_entry.runtime_data.get(profile_id) if runtime_entry else None
            lat, lon = profile["coordinates"] or (hass.config.latitude, hass.config.longitude)
            horizon = Horizon(tuple(profile["bearings"]), tuple(profile["elevations"]))
            if runtime and kind == "horizon":
                lat, lon, horizon = runtime.model.latitude, runtime.model.longitude, runtime.model.horizon
            elif runtime and not profile["coordinates"]:
                lat, lon = runtime.model.latitude, runtime.model.longitude

            panorama = None
            if kind == "profile" and (panorama_id := profile.get("panorama_id")):
                panorama = await panorama_store(hass, panorama_id).async_load()
                if panorama is None:
                    raise web.HTTPServiceUnavailable(text="The saved panorama could not be loaded")

        headers = {"Cache-Control": "no-store"}
        if kind == "horizon":
            headers["Content-Disposition"] = 'attachment; filename="horizon.txt"'
            return web.Response(
                text=export_horizon(horizon, lat, lon, profile.get("viewpoint_altitude")),
                content_type="text/plain",
                headers=headers,
            )

        headers["Content-Disposition"] = content_disposition_header(
            "attachment", filename=f"terrain-sun-{profile_id}.zip"
        )
        data = await hass.async_add_executor_job(
            export_profile, profile, horizon, lat, lon, panorama
        )
        return web.Response(body=data, content_type="application/zip", headers=headers)


@websocket_api.websocket_command(
    {
        vol.Required("type"): "terrain_sun/data",
        vol.Required("view"): vol.In(("profiles", "now", "horizon", "day", "year", "similar_sun", "panorama")),
        vol.Optional("profile_id"): str,
        vol.Optional("date"): str,
        vol.Optional("year"): int,
        vol.Optional("moon"): bool,
        vol.Optional("moon_path"): bool,
        vol.Optional("moon_round"): bool,
        vol.Optional("moon_details"): bool,
        vol.Optional("panorama_id"): str,
    }
)
@websocket_api.async_response
async def _async_get_data(hass, connection, message):
    entries = hass.data[DOMAIN]["entries"]
    if not entries:
        connection.send_error(
            message["id"], "not_configured", "Set up Terrain Sun first"
        )
        return
    entry = next(iter(entries.values()))
    default_id = default_profile_id(entry)
    view = message["view"]
    if view == "profiles":
        selector = er.async_get(hass).async_get_entity_id(
            Platform.SELECT, DOMAIN, f"{entry.entry_id}_{DEFAULT_PROFILE}"
        )
        connection.send_result(message["id"], {
            "default_profile": default_id,
            "selector": selector,
            "today": datetime.now(UTC).astimezone(ZoneInfo(hass.config.time_zone)).date().isoformat(),
            "profiles": [
                {"id": runtime.profile_id, "name": runtime.profile_name}
                for runtime in entry.runtime_data.values()
            ],
        })
        return
    runtime = entry.runtime_data.get(message.get("profile_id", default_id))
    if runtime is None:
        connection.send_error(message["id"], "profile_not_found", "Terrain Sun profile is unavailable")
        return
    if view == "panorama":
        panorama = (
            await panorama_store(hass, runtime.panorama_id).async_load()
            if runtime.panorama_id and message.get("panorama_id") == runtime.panorama_id else None
        )
        connection.send_result(message["id"], panorama)
        return
    now = datetime.now(UTC)
    today = now.astimezone(runtime.model.zone).date()
    try:
        if view == "year":
            year = message.get("year", today.year)
            if abs(year - today.year) > 5:
                raise ValueError("Year is outside the allowed range")
            annual = await runtime.async_year(year)
            next_seasons = await hass.async_add_executor_job(runtime.model.next_season_events, today)
            overview = await runtime.schedule.async_summary(today)
            result = {**annual, "today": today.isoformat(), "next_seasons": next_seasons,
                      "events": {key: overview[key] for key in
                                 ("today_events", "next_events", "next_event_date", "days_to_next_event")}}
        else:
            day = date.fromisoformat(message.get("date", today.isoformat()))
            if abs(day.year - today.year) > 5:
                raise ValueError("Date is outside the allowed range")
            if view == "day":
                result = await runtime._async_day(day)
            elif view == "similar_sun":
                result = await runtime.async_matching_day(day)
            elif view == "now":
                if day == today:
                    result = await runtime.async_current(now)
                    if message.get("moon_details"):
                        events, metrics = await asyncio.gather(
                            hass.async_add_executor_job(runtime.model.moon_events, result["day"]),
                            hass.async_add_executor_job(runtime.model.moon_metrics, now),
                        )
                        result["moon_details"] = {**events, "metrics": metrics}
                else:
                    daily, _ = await runtime.async_daily(day)
                    result = dict(daily)
                    if message.get("moon_details"):
                        result["moon_details"] = await runtime.async_moon_details(result["day"], None)
                result["today"] = today.isoformat()
            else:
                result = (
                    await runtime.async_current(now)
                    if day == today
                    else {
                        "day": await runtime._async_day(day),
                        "zone": runtime.model.zone.key,
                    }
                )
                result["today"] = today.isoformat()
                result["phase_limits"] = PHASE_LIMITS
                if runtime.peaks:
                    result["peaks"] = runtime.peaks
                if runtime.panorama_id:
                    result["panorama_id"] = runtime.panorama_id
                live_moon = day == today and message.get("moon")
                if message.get("moon_details"):
                    moon_details = await runtime.async_moon_details(
                        result["day"], now if day == today else None
                    )
                    result["moon_details"] = moon_details
                    if live_moon:
                        result["moon"] = moon_details["current"]
                elif live_moon:
                    result["moon"] = await hass.async_add_executor_job(
                        runtime.model.moon_position, now
                    )
                supermoon_night = await runtime.async_supermoon_night(
                    result["day"], result.get("moon_details")
                )
                if supermoon_night is not None:
                    result["supermoon_night"] = supermoon_night
                if message.get("moon_path"):
                    result["moon_path"] = await runtime.async_moon_path(
                        result["day"], round_window=message.get("moon_round", False)
                    )
                profile = runtime.model.horizon
                result["profile"] = [
                    [0, profile.at(0)],
                    *zip(profile.bearings, profile.elevations),
                    [360, profile.at(0)],
                ]
    except ValueError as err:
        connection.send_error(message["id"], "invalid_request", str(err))
        return
    connection.send_result(message["id"], result)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Serve the versioned card module and register the chart API."""
    hass.data.setdefault(DOMAIN, {})["entries"] = {}
    cards = Path(__file__).parent / "frontend" / "terrain-sun.js"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(RESOURCE, str(cards), False)]
    )
    hass.http.register_view(TerrainDownloadView)
    websocket_api.async_register_command(hass, _async_get_data)
    return True


async def _async_register_resource(hass: HomeAssistant, version: str) -> None:
    """Register once, updating only our own resource when the version changes."""
    resources = hass.data[lovelace.LOVELACE_DATA].resources
    url = f"{RESOURCE}?v={version}"
    if not isinstance(resources, ResourceStorageCollection):
        # YAML resources are read-only. Use the frontend's module hook unless
        # the user already listed our module in configuration.yaml.
        configured_module = any(
            _is_card_resource(item) and item["type"] == "module"
            for item in resources.async_items()
        )
        if not configured_module and "extra_module_url" not in hass.data[DOMAIN]:
            add_extra_js_url(hass, url)
            hass.data[DOMAIN]["extra_module_url"] = url
        return
    if not resources.loaded:
        await resources.async_load()
        resources.loaded = True
    for item in resources.async_items():
        if _is_card_resource(item):
            if item["url"] != url or item["type"] != "module":
                await resources.async_update_item(
                    item["id"], {"url": url, "res_type": "module"}
                )
            return
    await resources.async_create_item({"url": url, "res_type": "module"})


def _is_card_resource(item: dict) -> bool:
    return item["url"].partition("?")[0] == RESOURCE


async def async_setup_entry(hass: HomeAssistant, entry: TerrainConfigEntry) -> bool:
    """Set up entities and the shared calculation service."""
    runtimes = ProfileRuntimes({
        profile_id: TerrainRuntime(hass, entry, profile_id, profile)
        for profile_id, profile in entry.data["profiles"].items()
    })
    runtimes.astronomy = AstronomyRuntime(hass, entry)
    await asyncio.gather(*(runtime.async_config_entry_first_refresh()
                           for runtime in (*runtimes.values(), runtimes.astronomy)))
    integration = await async_get_integration(hass, DOMAIN)
    await _async_register_resource(hass, str(integration.version))
    entry.runtime_data = runtimes
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    hass.data[DOMAIN]["entries"][entry.entry_id] = entry
    location = (hass.config.latitude, hass.config.longitude, hass.config.time_zone)

    @callback
    def core_settings_updated(_event):
        if location != (hass.config.latitude, hass.config.longitude, hass.config.time_zone):
            hass.config_entries.async_schedule_reload(entry.entry_id)

    entry.async_on_unload(hass.bus.async_listen(EVENT_CORE_CONFIG_UPDATE, core_settings_updated))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: TerrainConfigEntry) -> bool:
    """Unload entities without disturbing resources during a config reload."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    hass.data[DOMAIN]["entries"].pop(entry.entry_id, None)
    return True


async def async_migrate_entry(hass: HomeAssistant, entry: TerrainConfigEntry) -> bool:
    """Keep the imported horizon and give its entities profile-specific IDs."""
    if entry.version != 1:
        return entry.version == 2
    norwegian = hass.config.language.split("-")[0] in ("nb", "nn", "no")
    profile_id, name = ("hjemme", "Hjemme") if norwegian else ("home", "Home")
    registry = er.async_get(hass)
    prefix = f"{entry.entry_id}_"
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if not entity.unique_id.startswith(prefix):
            continue
        key = entity.unique_id.removeprefix(prefix)
        if key.startswith(f"{profile_id}_") or entity.domain not in (Platform.SENSOR, Platform.BINARY_SENSOR):
            continue
        new_id = registry.async_get_available_entity_id(
            entity.domain, f"{DOMAIN}_{profile_id}_{key}", current_entity_id=entity.entity_id
        )
        registry.async_update_entity(
            entity.entity_id, new_entity_id=new_id, new_unique_id=f"{prefix}{profile_id}_{key}"
        )
    hass.config_entries.async_update_entry(
        entry, data={"profiles": {profile_id: {**entry.data, "name": name}}}, version=2
    )
    return True


async def async_remove_entry(hass: HomeAssistant, entry: TerrainConfigEntry) -> None:
    """Clean up only our dashboard resource when the integration is removed."""
    async with profile_lock(hass):
        for profile_id in entry.data.get("profiles", {}):
            await remove_years(hass, entry.entry_id, profile_id)
        panoramas = {profile.get("panorama_id") for profile in entry.data.get("profiles", {}).values()}
        for panorama_id in panoramas:
            await async_remove_unused_panorama(hass, panorama_id)
    if any(
        other.entry_id != entry.entry_id
        for other in hass.config_entries.async_entries(DOMAIN)
    ):
        return
    if url := hass.data[DOMAIN].pop("extra_module_url", None):
        remove_extra_js_url(hass, url)
    resources = hass.data[lovelace.LOVELACE_DATA].resources
    if not isinstance(resources, ResourceStorageCollection):
        return
    if not resources.loaded:
        await resources.async_load()
        resources.loaded = True
    for item in resources.async_items():
        if _is_card_resource(item):
            await resources.async_delete_item(item["id"])
