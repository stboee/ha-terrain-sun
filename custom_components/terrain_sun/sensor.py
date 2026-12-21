"""Calculated durations, transitions and positions for each terrain profile."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.const import UnitOfLength, UnitOfTime
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN, TerrainConfigEntry, TerrainRuntime
from .events import LOCAL_EVENTS
from .schedule import AstronomyRuntime

EVENT_NAMES = {
    "spring_equinox": ["Vårjevndøgn", "Spring equinox"],
    "summer_solstice": ["Sommersolverv", "Summer solstice"],
    "autumn_equinox": ["Høstjevndøgn", "Autumn equinox"],
    "winter_solstice": ["Vintersolverv", "Winter solstice"],
    "shortest_sun": ["Korteste direkte soltid", "Least direct sun"],
    "longest_sun": ["Lengste direkte soltid", "Most direct sun"],
    "earliest_first_sun": ["Tidligste morgensol", "Earliest first sun"],
    "latest_first_sun": ["Seneste morgensol", "Latest first sun"],
    "earliest_last_sun": ["Tidligste slutt på kveldssol", "Earliest last sun"],
    "latest_last_sun": ["Seneste slutt på kveldssol", "Latest last sun"],
    "largest_gain": ["Største økning i soltid", "Largest gain in direct sun"],
    "largest_loss": ["Største reduksjon i soltid", "Largest loss of direct sun"],
    "last_before_winter": ["Siste soldag før solfri periode", "Last day before a sunless period"],
    "first_after_winter": [
        "Første soldag etter solfri periode",
        "First day after a sunless period",
    ],
}


@dataclass(frozen=True, kw_only=True)
class TerrainDescription(SensorEntityDescription):
    value: Callable


def _timestamp_sensor(key: str, data_key: str | None = None) -> TerrainDescription:
    def as_timestamp(data: dict) -> datetime | None:
        stamp = data.get(data_key or key)
        return datetime.fromtimestamp(stamp, UTC) if stamp is not None else None

    return TerrainDescription(
        key=key,
        translation_key=key,
        device_class=SensorDeviceClass.TIMESTAMP,
        value=as_timestamp,
    )


def _measurement(key, unit=None, value=None, device_class=None):
    return TerrainDescription(
        key=key,
        translation_key=key,
        native_unit_of_measurement=unit,
        device_class=device_class,
        value=value or (lambda data: data.get(key)),
    )


def _minutes(key, seconds):
    return _measurement(
        key,
        UnitOfTime.MINUTES,
        lambda data: round(seconds(data) / 60, 2),
        SensorDeviceClass.DURATION,
    )


def _record_date(key):
    def get_date(data):
        record = data.get("records", {}).get(key)
        return date.fromisoformat(record["date"]) if record else None

    return TerrainDescription(
        key=key,
        translation_key=key,
        device_class=SensorDeviceClass.DATE,
        entity_registry_enabled_default=False,
        value=get_date,
    )


def _shade_fraction(data):
    totals = data["day"]["totals"]
    if not totals["clear_horizon"]:
        return None
    return round(100 * totals["terrain_shade"] / totals["clear_horizon"], 1)


ASTRONOMY_SENSORS = (
    *(
        _timestamp_sensor("next_" + kind)
        for kind in (
            "spring_equinox",
            "summer_solstice",
            "autumn_equinox",
            "winter_solstice",
            "full_moon",
            "new_moon",
            "supermoon",
            "perigee",
            "apogee",
        )
    ),
    _measurement("moon_distance", UnitOfLength.KILOMETERS, device_class=SensorDeviceClass.DISTANCE),
    _measurement("moon_diameter", "′"),
    _measurement("moon_brightness", "%"),
    _measurement("moon_illumination", "%"),
)


SENSORS = (
    _timestamp_sensor("next_transition", "next"),
    TerrainDescription(
        key="direct_duration",
        translation_key="direct_duration",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        value=lambda data: round(data["day"]["totals"]["direct"] / 60, 1),
    ),
    TerrainDescription(
        key="daylight_duration",
        translation_key="daylight_duration",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        value=lambda data: round(data["day"]["totals"]["daylight"] / 60, 1),
    ),
    TerrainDescription(
        key="solar_elevation",
        translation_key="solar_elevation",
        native_unit_of_measurement="°",
        value=lambda data: round(data["elevation"], 2),
    ),
    TerrainDescription(
        key="solar_azimuth",
        translation_key="solar_azimuth",
        native_unit_of_measurement="°",
        value=lambda data: round(data["azimuth"], 2),
    ),
    TerrainDescription(
        key="terrain_elevation",
        translation_key="terrain_elevation",
        native_unit_of_measurement="°",
        value=lambda data: round(data["terrain"], 2),
    ),
    _timestamp_sensor("next_direct_sun_start"),
    _timestamp_sensor("next_direct_sun_end"),
    _timestamp_sensor("next_moon_above_terrain"),
    _timestamp_sensor("next_moon_below_terrain"),
    TerrainDescription(
        key="terrain_shade_duration",
        translation_key="terrain_shade_duration",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        value=lambda data: round(data["day"]["totals"]["terrain_shade"] / 60, 1),
    ),
    TerrainDescription(
        key="moon_above_terrain_duration",
        translation_key="moon_above_terrain_duration",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        value=lambda data: round(data["moon_duration"] / 60, 1),
    ),
    _measurement("solar_clearance", "°", lambda data: round(data["solar_clearance"], 2)),
    _measurement("moon_clearance", "°", lambda data: round(data["moon_clearance"], 2)),
    _timestamp_sensor("first_direct_sun"),
    _timestamp_sensor("last_direct_sun"),
    _measurement("sun_period_count", value=lambda data: len(data["day"]["direct"])),
    _minutes("remaining_direct_duration", lambda data: data["remaining"]),
    _measurement("terrain_shade_percent", "%", _shade_fraction),
    _minutes("direct_change", lambda data: data["yesterday_delta"]),
    _minutes("direct_since_solstice", lambda data: data["since_solstice"]["direct"]),
    _minutes("daylight_since_solstice", lambda data: data["since_solstice"]["daylight"]),
    _measurement("today_events"),
    _measurement("next_events"),
    _measurement(
        "next_event_date",
        device_class=SensorDeviceClass.DATE,
        value=lambda data: (
            date.fromisoformat(data["next_event_date"]) if data.get("next_event_date") else None
        ),
    ),
    _measurement("days_to_next_event", UnitOfTime.DAYS),
    _measurement("sunless_days", UnitOfTime.DAYS),
    *(_record_date(key) for key in LOCAL_EVENTS),
)


async def async_setup_entry(hass, entry: TerrainConfigEntry, async_add_entities) -> None:
    async_add_entities(
        TerrainSensor(entry, entry.runtime_data.astronomy, description)
        for description in ASTRONOMY_SENSORS
    )
    async_add_entities(
        TerrainSensor(entry, runtime, description)
        for runtime in entry.runtime_data.values()
        for description in SENSORS
    )


class TerrainSensor(CoordinatorEntity, SensorEntity):
    """Expose a calculated value without recording chart arrays as attributes."""

    _attr_has_entity_name = True

    def __init__(
        self,
        entry: TerrainConfigEntry,
        runtime: TerrainRuntime | AstronomyRuntime,
        description: TerrainDescription,
    ):
        super().__init__(runtime)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{runtime.profile_id}_{description.key}"
        self._attr_device_info = runtime.device_info
        self.entity_id = f"sensor.{DOMAIN}_{runtime.profile_id}_{description.key}"
        if runtime.profile_id is None:
            self._attr_unique_id = f"{entry.entry_id}:astronomy:{description.key}"
            self.entity_id = f"sensor.{DOMAIN}_{description.key}"

    @property
    def native_value(self):
        value = self.entity_description.value(self.coordinator.data)
        if self.entity_description.key not in ("today_events", "next_events") or value is None:
            return value
        language = self.coordinator.hass.config.language.split("-")[0]
        index = 0 if language in ("nb", "nn", "no") else 1
        if not value:
            return ("Ingen", "None")[index]
        labels = [EVENT_NAMES[event["kind"]][index] for event in value]
        summary = " · ".join(labels)
        return summary if len(summary) <= 255 else f"{labels[0]} (+{len(labels) - 1})"

    @property
    def extra_state_attributes(self):
        key = self.entity_description.key
        if key in ("today_events", "next_events"):
            events = self.coordinator.data.get(key, [])
            return {"event_types": [event["kind"] for event in events], "events": events}
        return None
