"""Import and manage named horizon profiles through the setup UI."""

from __future__ import annotations

import logging
from datetime import timedelta

import probatio as vol
from homeassistant import config_entries
from homeassistant.components.file_upload import process_uploaded_file
from homeassistant.components.http.auth import async_sign_path
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import (
    BooleanSelector,
    FileSelector,
    NumberSelector,
    SelectSelector,
    TextSelector,
)
from homeassistant.util import slugify

from . import (
    DEFAULT_PROFILE,
    DOMAIN,
    async_remove_unused_panorama,
    async_set_default_profile,
    default_profile_id,
    panorama_store,
    profile_lock,
    sorted_profiles,
)
from .binary_sensor import BINARY_SENSORS
from .engine import ConflictingCoordinatesError
from .profile_data import MAX_UPLOAD, parse_upload
from .schedule import remove_years
from .sensor import SENSORS

_LOGGER = logging.getLogger(__name__)
_PROFILE = "profile"
_UPLOAD = FileSelector({"accept": ".txt,.utf8,.zip"})


def _read_upload(hass: HomeAssistant, file_id: str) -> dict:
    with process_uploaded_file(hass, file_id) as path, path.open("rb") as file:
        content = file.read(MAX_UPLOAD + 1)
    return parse_upload(content, hass.config.language)


def _changed_observer(old: list[float], new: list[float]) -> bool:
    latitude = abs(old[0] - new[0])
    longitude = abs((old[1] - new[1] + 180) % 360 - 180)
    return max(latitude, longitude) > 0.0001


class TerrainSunConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Keep the profiles and their names in one integration entry."""

    VERSION = 2

    async def async_step_user(self, user_input=None):
        return await self._async_profile_form("user", user_input)

    async def async_step_reconfigure(self, user_input=None):
        profiles = self._get_reconfigure_entry().data["profiles"]
        actions = [
            "set_default_profile",
            "add_profile",
            "choose_profile",
            "export_profile",
            "export_profile_zip",
        ]
        if len(profiles) > 1:
            actions.append("remove_profile")
        return self.async_show_menu(step_id="reconfigure", menu_options=actions)

    async def async_step_set_default_profile(self, user_input=None):
        entry = self._get_reconfigure_entry()
        profiles = entry.data["profiles"]
        if user_input is not None:
            profile_id = user_input["profile_id"]
            if profile_id not in profiles:
                return self.async_abort(reason="unknown_profile")
            async_set_default_profile(self.hass, entry, profile_id)
            return self.async_abort(reason="default_profile_saved")
        return self.async_show_form(
            step_id="set_default_profile",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        "profile_id", default=default_profile_id(entry)
                    ): self._profile_selector(profiles),
                }
            ),
        )

    async def async_step_add_profile(self, user_input=None):
        return await self._async_profile_form("add_profile", user_input)

    def _profile_selector(self, profiles):
        return SelectSelector(
            {
                "options": [
                    {"value": key, "label": profile["name"]}
                    for key, profile in sorted_profiles(
                        profiles, self.hass.config.language
                    )
                ],
                "mode": "dropdown",
            }
        )

    async def async_step_choose_profile(self, user_input=None):
        profiles = self._get_reconfigure_entry().data["profiles"]
        if user_input is not None and user_input["profile_id"] in profiles:
            self._edit_id = user_input["profile_id"]
            return await self.async_step_edit_profile()
        return self.async_show_form(
            step_id="choose_profile",
            data_schema=vol.Schema(
                {
                    vol.Required("profile_id"): self._profile_selector(profiles),
                }
            ),
        )

    async def async_step_edit_profile(self, user_input=None):
        return await self._async_profile_form("edit_profile", user_input, self._edit_id)

    async def async_step_export_profile(self, user_input=None):
        return self._export_form("export_profile", "horizon", "download_ready", user_input)

    async def async_step_export_profile_zip(self, user_input=None):
        return self._export_form("export_profile_zip", "profile", "download_zip_ready", user_input)

    def _export_form(self, step_id, kind, reason, user_input):
        entry = self._get_reconfigure_entry()
        profiles = entry.data["profiles"]
        if user_input is not None:
            profile_id = user_input["profile_id"]
            if profile_id not in profiles:
                return self.async_abort(reason="unknown_profile")
            url = async_sign_path(
                self.hass,
                f"/api/terrain_sun/{kind}/{entry.entry_id}/{profile_id}",
                timedelta(minutes=5),
            )
            return self.async_abort(reason=reason, description_placeholders={"url": url})
        return self.async_show_form(
            step_id=step_id,
            data_schema=vol.Schema({vol.Required("profile_id"): self._profile_selector(profiles)}),
        )

    async def async_step_remove_profile(self, user_input=None):
        entry = self._get_reconfigure_entry()
        errors = {}
        async with profile_lock(self.hass):
            profiles = dict(entry.data["profiles"])
            if len(profiles) <= 1:
                return self.async_abort(reason="last_profile")
            if user_input is not None:
                profile_id = user_input["profile_id"]
                if profile_id not in profiles:
                    return self.async_abort(reason="unknown_profile")
                if user_input["confirm"]:
                    removed = profiles.pop(profile_id)
                    result = self._save_profiles(entry, profiles)
                    identifier = (DOMAIN, f"{entry.entry_id}_{profile_id}")
                    entities = er.async_get(self.hass)
                    keys = [
                        *((Platform.BINARY_SENSOR, sensor.key) for sensor in BINARY_SENSORS),
                        *((Platform.SENSOR, sensor.key) for sensor in SENSORS),
                    ]
                    for domain, key in keys:
                        entity_id = entities.async_get_entity_id(
                            domain, DOMAIN, f"{identifier[1]}_{key}"
                        )
                        if entity_id:
                            entities.async_remove(entity_id)
                    registry = dr.async_get(self.hass)
                    device = registry.async_get_device(identifiers={identifier})
                    if (
                        device
                        and device.identifiers == {identifier}
                        and device.config_entries == {entry.entry_id}
                    ):
                        registry.async_remove_device(device.id)
                    await remove_years(self.hass, entry.entry_id, profile_id)
                    await self._async_cleanup_panorama(removed.get("panorama_id"))
                    return result
                errors["confirm"] = "confirm_removal"
        return self.async_show_form(
            step_id="remove_profile",
            errors=errors,
            data_schema=vol.Schema(
                {
                    vol.Required("profile_id"): self._profile_selector(profiles),
                    vol.Required("confirm", default=False): BooleanSelector(),
                }
            ),
        )

    def _save_profiles(self, entry, profiles):
        options = dict(entry.options)
        if options.get(DEFAULT_PROFILE) not in profiles:
            options[DEFAULT_PROFILE] = next(iter(profiles))
        return self.async_update_reload_and_abort(
            entry,
            data={"profiles": profiles},
            options=options,
            reload_even_if_entry_is_unchanged=False,
        )

    @staticmethod
    def _name_error(name, profiles, profile_id):
        if not name:
            return "empty_name"
        if any(
            key != profile_id and item["name"].casefold() == name.casefold()
            for key, item in profiles.items()
        ):
            return "name_in_use"
        return None

    async def _async_profile_form(self, step, user_input, profile_id=None):
        entry = None if step == "user" else self._get_reconfigure_entry()
        profiles = entry.data["profiles"] if entry else {}
        previous = profiles.get(profile_id)
        if profile_id is not None and previous is None:
            return self.async_abort(reason="unknown_profile")
        fields = {
            (vol.Required("name", default=previous["name"]) if previous else vol.Optional("name")):
                TextSelector(),
            (vol.Optional(_PROFILE) if previous else vol.Required(_PROFILE)): _UPLOAD,
        }
        altitude = previous.get("viewpoint_altitude") if previous else None
        altitude_field = (
            vol.Optional("viewpoint_altitude", default=altitude) if altitude is not None
            else vol.Optional("viewpoint_altitude")
        )
        fields[altitude_field] = NumberSelector(
            {"min": -500, "max": 9000, "step": 0.1, "mode": "box", "unit_of_measurement": "m"}
        )
        errors = {}
        if user_input is not None:
            name = user_input.get("name", "").strip()
            name_error = self._name_error(name, profiles, profile_id)
            if name_error and (name or not user_input.get(_PROFILE)):
                errors["name"] = name_error
            if not errors:
                profile = {**(previous or {}), "name": name}
                profile.pop("viewpoint_altitude", None)
                if "viewpoint_altitude" in user_input:
                    profile["viewpoint_altitude"] = user_input["viewpoint_altitude"]
                upload = user_input.get(_PROFILE)
                if not upload:
                    return await self._async_save_profile(entry, profile_id, previous, profile)
                try:
                    data = await self.hass.async_add_executor_job(_read_upload, self.hass, upload)
                except ConflictingCoordinatesError:
                    errors[_PROFILE] = "conflicting_coordinates"
                except (ValueError, OSError) as err:
                    _LOGGER.debug("Could not import terrain data: %s", err)
                    errors[_PROFILE] = "invalid_profile"
                else:
                    metadata = data.pop("profile_metadata", None)
                    coords = data.get("coordinates")
                    if metadata is None and name_error:
                        errors["name"] = name_error
                    elif "bearings" not in data and previous is None:
                        errors[_PROFILE] = "horizon_required"
                    elif coords and previous and _changed_observer(
                        previous["coordinates"] or [self.hass.config.latitude, self.hass.config.longitude],
                        coords,
                    ):
                        errors[_PROFILE] = "different_observer"
                    else:
                        if metadata is not None:
                            profile = {"name": name or metadata["name"].strip()}
                            if metadata.get("viewpoint_altitude") is not None:
                                profile["viewpoint_altitude"] = metadata["viewpoint_altitude"]
                        elif previous and coords is None:
                            data.pop("coordinates", None)
                        panorama = data.pop("panorama", None)
                        omitted = data.pop("omitted", [])
                        self._pending = (step, profile_id, previous, {**profile, **data}, panorama)
                        self._preview = {
                            "points": str(len(data.get("bearings", []))),
                            "peaks": str(len(data.get("peaks", []))),
                            "tiles": str(len(panorama["tiles"]) if panorama else 0),
                        }
                        if metadata is not None:
                            return await self.async_step_confirm_restore()
                        self._preview["omitted"] = str(len(omitted))
                        return await self.async_step_confirm_import()
        return self.async_show_form(
            step_id=step, data_schema=vol.Schema(fields), errors=errors
        )

    async def async_step_confirm_import(self, user_input=None):
        return await self._async_confirm_import("confirm_import", user_input)

    async def async_step_confirm_restore(self, user_input=None):
        return await self._async_confirm_import("confirm_restore", user_input)

    async def _async_confirm_import(self, step_id, user_input):
        step, profile_id, previous, profile, panorama = self._pending
        entry = None if step == "user" else self._get_reconfigure_entry()
        restore = step_id == "confirm_restore"
        errors = {}
        if user_input is not None:
            if not user_input["confirm"]:
                return await self._async_profile_form(step, None, profile_id)
            if restore:
                name = user_input["name"].strip()
                profiles = entry.data["profiles"] if entry else {}
                if name_error := self._name_error(name, profiles, profile_id):
                    errors["name"] = name_error
                else:
                    profile = {**profile, "name": name}
            if not errors:
                return await self._async_save_profile(entry, profile_id, previous, profile, panorama)
        fields = {vol.Required("confirm", default=False): BooleanSelector()}
        if restore:
            fields = {vol.Required("name", default=profile["name"]): TextSelector(), **fields}
        return self.async_show_form(
            step_id=step_id,
            description_placeholders=self._preview,
            data_schema=vol.Schema(fields),
            errors=errors,
        )

    async def _async_save_profile(self, entry, profile_id, previous, profile, panorama=None):
        name = profile["name"]
        async with profile_lock(self.hass):
            profiles = dict(entry.data["profiles"]) if entry else {}
            if profile_id is not None and profiles.get(profile_id) != previous:
                return self.async_abort(reason="profile_changed")
            if any(
                key != profile_id and item["name"].casefold() == name.casefold()
                for key, item in profiles.items()
            ):
                return self.async_abort(reason="name_in_use")
            if profile_id is None:
                base = slugify(name)[:64].rstrip("_") or "profile"
                profile_id = base
                index = 2
                while profile_id in profiles:
                    profile_id = f"{base}_{index}"
                    index += 1
            if panorama is not None:
                try:
                    store = panorama_store(self.hass, profile["panorama_id"])
                    await store.async_save(panorama)
                    if await store.async_load() is None:
                        return self.async_abort(reason="storage_error")
                except OSError:
                    _LOGGER.exception("Could not store the profile panorama")
                    return self.async_abort(reason="storage_error")
            profiles[profile_id] = profile
            if entry is None:
                return self.async_create_entry(title="Terrain Sun", data={"profiles": profiles})
            result = self._save_profiles(entry, profiles)
            if previous and previous.get("panorama_id") != profile.get("panorama_id"):
                await self._async_cleanup_panorama(previous.get("panorama_id"))
            return result

    async def _async_cleanup_panorama(self, panorama_id):
        try:
            await async_remove_unused_panorama(self.hass, panorama_id)
        except OSError:
            _LOGGER.exception("Could not remove the unused panorama")
