"""Tests for PeakFinder ZIP imports and exported horizon files."""

from base64 import b64decode, b64encode
from io import BytesIO
from unittest import TestCase
from zipfile import ZipFile

from custom_components.terrain_sun.engine import Horizon, parse_horizon
from custom_components.terrain_sun.profile_data import export_horizon, export_profile, parse_upload

HORIZON = "# 61.12345°N, 10.54321°E 0m +2m\n0 3\n90 4\n180 8\n270 5\n"
GAZETTEER = "# Azimuth | Altitude | degrees | azimuth | label\n236.571 | 10.187 | 4 | 0 | Kyrkja"
PNG = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR14AAAAASUVORK5CYII=")


class ProfileDataTest(TestCase):
    def test_import_peakfinder_archive_with_folder_and_calibrated_png(self):
        content = BytesIO()
        with ZipFile(content, "w") as archive:
            archive.writestr("Øyer/horizon.txt", HORIZON)
            archive.writestr("Øyer/gazetteer.en.utf8", GAZETTEER)
            archive.writestr("Øyer/peakfinder0.png", PNG)
            archive.writestr(
                "Øyer/landscape.ini",
                """[landscape]
type = old_style
calibrated = true
nbside = 1
tex0 = peakfinder0.png
side0 = tex0:0:0:1:1
decor_angle_rotatez = -90
decor_alt_angle = 45
decor_angle_shift = -22.5
[location]
altitude = 2
""",
            )
        result = parse_upload(content.getvalue(), "nb-NO")
        self.assertEqual(result["coordinates"], [61.12345, 10.54321])
        self.assertEqual(result["peaks"], [[236.571, 10.187, "Kyrkja"]])
        self.assertEqual(result["omitted"], [])
        self.assertNotIn("viewpoint_altitude", result)
        panorama = result["panorama"]
        self.assertEqual((panorama["start"], panorama["bottom"], panorama["top"]), (0, -22.5, 22.5))
        self.assertEqual(b64decode(panorama["tiles"][0]), PNG)

    def test_bad_extras_leave_the_horizon_available(self):
        content = BytesIO()
        with ZipFile(content, "w") as archive:
            archive.writestr("horizon.txt", HORIZON)
            archive.writestr("gazetteer.en.utf8", "no peak data")
            archive.writestr("landscape.ini", "[landscape]\ntype = spherical")
        result = parse_upload(content.getvalue(), "en")
        self.assertEqual(result["bearings"], [0, 90, 180, 270])
        self.assertEqual(result["omitted"], ["peaks", "panorama"])
        self.assertNotIn("panorama", result)
        self.assertNotIn("peaks", result)

    def test_upload_gazetteer_with_a_name_and_no_horizon(self):
        self.assertEqual(parse_upload(GAZETTEER.encode(), "en"), {"peaks": [[236.571, 10.187, "Kyrkja"]]})

    def test_export_roundtrip_keeps_coordinates_and_horizon_precision(self):
        horizon = Horizon((0, 90, 180, 270), (1.123456789, 0, -2.31, 3))
        text = export_horizon(horizon, -0.00000023, -10.7654321, 191)
        self.assertEqual(parse_horizon(text), (horizon, (-0.00000023, -10.7654321)))
        self.assertIn("191 m", text)


    def test_profile_zip_restores_saved_metadata_labels_and_calibrated_tiles(self):
        horizon, coords = parse_horizon(HORIZON)
        panorama = {
            "tiles": [b64encode(PNG).decode("ascii")] * 2,
            "start": 11.25,
            "bottom": -24.125,
            "top": 15.875,
            "attribution": "PeakFinder – Example",
            "license": "CC BY 4.0",
        }
        profile = {
            "name": "Øyer profil",
            "viewpoint_altitude": 191.3,
            "peaks": [[236.571, 10.187, "Oppdatert topp | vest"]],
        }
        content = export_profile(profile, horizon, *coords, panorama)
        with ZipFile(BytesIO(content)) as archive:
            self.assertEqual(
                set(archive.namelist()),
                {"horizon.txt", "profile.json", "gazetteer.utf8", "landscape.ini",
                 "panorama-01.png", "panorama-02.png"},
            )
            self.assertEqual(archive.read("panorama-01.png"), PNG)
        restored = parse_upload(content, "nb-NO")
        self.assertEqual(restored["panorama"], panorama)
        self.assertEqual(restored["peaks"], profile["peaks"])
        self.assertEqual(restored["coordinates"], list(coords))
        self.assertEqual(restored["bearings"], list(horizon.bearings))
        self.assertEqual(restored["elevations"], list(horizon.elevations))
        self.assertEqual(restored["profile_metadata"]["name"], profile["name"])
        self.assertEqual(restored["profile_metadata"]["viewpoint_altitude"], 191.3)

    def test_profile_zip_without_optional_data_restores_explicit_coordinates(self):
        horizon, coords = parse_horizon(HORIZON)
        content = export_profile({"name": "Hjemme"}, horizon, *coords, None)
        restored = parse_upload(content, "en")
        self.assertEqual(restored["coordinates"], list(coords))
        self.assertFalse(restored["profile_metadata"]["has_peaks"])
        self.assertFalse(restored["profile_metadata"]["has_panorama"])
        self.assertIsNone(restored["profile_metadata"]["viewpoint_altitude"])
        self.assertNotIn("peaks", restored)
        self.assertNotIn("panorama", restored)

    def test_profile_zip_with_missing_declared_data_is_rejected(self):
        horizon, coords = parse_horizon(HORIZON)
        profile = {"name": "Hjemme", "peaks": [[100.25, 9.25, "Fjellet"]]}
        original = export_profile(profile, horizon, *coords, None)
        incomplete = BytesIO()
        with ZipFile(BytesIO(original)) as source, ZipFile(incomplete, "w") as target:
            for name in ("horizon.txt", "profile.json"):
                target.writestr(name, source.read(name))
        with self.assertRaisesRegex(ValueError, "Incomplete or invalid Terrain Sun profile ZIP"):
            parse_upload(incomplete.getvalue(), "en")
