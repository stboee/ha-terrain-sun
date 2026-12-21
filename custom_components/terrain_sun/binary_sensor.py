"""Current solar and lunar conditions for each terrain profile."""

from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN, TerrainConfigEntry, TerrainRuntime
from .schedule import AstronomyRuntime


@dataclass(frozen=True, kw_only=True)
class TerrainBinaryDescription(BinarySensorEntityDescription):
    data_key: str


BINARY_SENSORS = (
    TerrainBinaryDescription(
        key="direct_sun",
        translation_key="direct_sun",
        icon="mdi:white-balance-sunny",
        data_key="direct",
    ),
    TerrainBinaryDescription(
        key="terrain_shade_now",
        translation_key="terrain_shade_now",
        icon="mdi:terrain",
        data_key="terrain_shade_now",
    ),
    TerrainBinaryDescription(
        key="moon_above_terrain",
        translation_key="moon_above_terrain",
        icon="mdi:moon-waning-crescent",
        data_key="moon_above_terrain",
    ),
    TerrainBinaryDescription(
        key="sunless_today",
        translation_key="sunless_today",
        icon="mdi:weather-sunset-down",
        data_key="sunless_today",
    ),
)

SUPERMOON = TerrainBinaryDescription(
    key="supermoon_today",
    translation_key="supermoon_today",
    icon="mdi:moon-full",
    data_key="supermoon_today",
)


async def async_setup_entry(hass, entry: TerrainConfigEntry, async_add_entities) -> None:
    async_add_entities([TerrainBinarySensor(entry, entry.runtime_data.astronomy, SUPERMOON)])
    async_add_entities(
        TerrainBinarySensor(entry, runtime, description)
        for runtime in entry.runtime_data.values()
        for description in BINARY_SENSORS
    )


class TerrainBinarySensor(CoordinatorEntity, BinarySensorEntity):
    """Expose a calculated on/off state for a profile."""

    _attr_has_entity_name = True

    def __init__(
        self,
        entry: TerrainConfigEntry,
        runtime: TerrainRuntime | AstronomyRuntime,
        description: TerrainBinaryDescription,
    ):
        super().__init__(runtime)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{runtime.profile_id}_{description.key}"
        self._attr_device_info = runtime.device_info
        self.entity_id = f"binary_sensor.{DOMAIN}_{runtime.profile_id}_{description.key}"
        if runtime.profile_id is None:
            self._attr_unique_id = f"{entry.entry_id}:astronomy:{description.key}"
            self.entity_id = f"binary_sensor.{DOMAIN}_{description.key}"

    @property
    def is_on(self) -> bool:
        return self.coordinator.data[self.entity_description.data_key]
