"""Calculated durations, transitions and positions for each terrain profile."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.const import UnitOfTime
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN, TerrainConfigEntry, TerrainRuntime


@dataclass(frozen=True, kw_only=True)
class TerrainDescription(SensorEntityDescription):
    value: Callable


def _timestamp_sensor(key: str, data_key: str | None = None) -> TerrainDescription:
    def as_timestamp(data: dict) -> datetime | None:
        stamp = data[data_key or key]
        return datetime.fromtimestamp(stamp, UTC) if stamp is not None else None

    return TerrainDescription(
        key=key,
        translation_key=key,
        device_class=SensorDeviceClass.TIMESTAMP,
        value=as_timestamp,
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
)


async def async_setup_entry(
    hass, entry: TerrainConfigEntry, async_add_entities
) -> None:
    async_add_entities(
        TerrainSensor(entry, runtime, description)
        for runtime in entry.runtime_data.values()
        for description in SENSORS
    )


class TerrainSensor(CoordinatorEntity, SensorEntity):
    """Expose a calculated value without recording chart arrays as attributes."""

    _attr_has_entity_name = True

    def __init__(self, entry: TerrainConfigEntry, runtime: TerrainRuntime, description: TerrainDescription):
        super().__init__(runtime)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{runtime.profile_id}_{description.key}"
        self._attr_device_info = runtime.device_info
        self.entity_id = f"sensor.{DOMAIN}_{runtime.profile_id}_{description.key}"

    @property
    def native_value(self):
        return self.entity_description.value(self.coordinator.data)
