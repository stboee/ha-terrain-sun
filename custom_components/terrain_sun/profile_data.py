"""Read profile uploads and serialize the horizon used by the model."""

from __future__ import annotations

from base64 import b64encode
from configparser import ConfigParser, Error as ConfigError
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from pathlib import PurePosixPath
from struct import unpack
from zipfile import BadZipFile, ZipFile
from zlib import error as CompressionError

from .engine import Horizon, parse_horizon

MAX_TEXT = 256 * 1024
MAX_UPLOAD = 16 * 1024 * 1024


def _horizon_data(text: str) -> dict:
    horizon, coords = parse_horizon(text)
    return {
        "bearings": list(horizon.bearings),
        "elevations": list(horizon.elevations),
        "coordinates": list(coords) if coords is not None else None,
    }


def _peaks(text: str) -> list[list]:
    peaks = []
    for line in text.splitlines():
        if not (line := line.strip()) or line.startswith("#"):
            continue
        azimuth, altitude, _, _, name = (field.strip() for field in line.split("|", 4))
        azimuth, altitude = float(azimuth), float(altitude)
        if not 0 <= azimuth <= 360 or not -90 <= altitude <= 90 or not name or len(name) > 160:
            raise ValueError("Invalid gazetteer label")
        peaks.append([azimuth % 360, altitude, name])
    if not 0 < len(peaks) <= 512:
        raise ValueError("Gazetteer must contain 1–512 labels")
    return peaks


def _read_member(archive: ZipFile, path: PurePosixPath, limit: int) -> bytes:
    member = archive.getinfo(str(path))
    if member.file_size > limit:
        raise ValueError("Stellarium archive member is too large")
    return archive.read(member)


def _panorama(archive: ZipFile, folder: PurePosixPath, ini: ConfigParser) -> dict:
    """Read the calibrated full tiles that PeakFinder supplies to Stellarium."""
    section = ini["landscape"]
    if (
        section.get("type") != "old_style"
        or not section.getboolean("calibrated", fallback=False)
        or section.getboolean("tan_mode", fallback=False)
        or section.getint("nb_decor_repeat", 1) != 1
    ):
        raise ValueError("Unsupported Stellarium panorama projection")

    bottom = section.getfloat("decor_angle_shift")
    top = bottom + section.getfloat("decor_alt_angle")
    rotation = section.getfloat("decor_angle_rotatez", 0)
    count = section.getint("nbside")
    if not -90 <= bottom < top <= 90 or not -360 <= rotation <= 360 or not 1 <= count <= 16:
        raise ValueError("Invalid Stellarium panorama calibration")

    tiles = []
    remaining = MAX_UPLOAD
    for index in range(count):
        texture, *bounds = section[f"side{index}"].split(":")
        if not bounds or [float(bound) for bound in bounds] != [0, 0, 1, 1]:
            raise ValueError("Unsupported cropped panorama tile")
        filename = PurePosixPath(section[texture])
        if len(filename.parts) != 1 or filename.suffix.lower() != ".png":
            raise ValueError("Expected a PNG panorama tile")
        png = _read_member(archive, folder / filename, remaining)
        if len(png) < 24 or png[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
            raise ValueError("Invalid panorama PNG header")
        if not all(1 <= size <= 4096 for size in unpack(">II", png[16:24])):
            raise ValueError("Panorama PNG dimensions are too large")
        remaining -= len(png)
        tiles.append(b64encode(png).decode("ascii"))

    return {
        "tiles": tiles,
        "start": (90 + rotation) % 360,
        "bottom": bottom,
        "top": top,
        "attribution": section.get("author", "")[:256],
        "license": section.get("license", "")[:120],
    }


def _stellarium(content: bytes, language: str) -> dict:
    with ZipFile(BytesIO(content)) as archive:
        members = [PurePosixPath(name) for name in archive.namelist()]
        horizons = [path for path in members if path.name.lower() == "horizon.txt"]
        if len(horizons) != 1 or len(members) > 512 or len(set(members)) != len(members):
            raise ValueError("Expected one horizon.txt in the Stellarium archive")
        path = horizons[0]
        folder = path.parent
        data = _horizon_data(_read_member(archive, path, MAX_TEXT).decode("utf-8-sig"))
        data["omitted"] = []
        gazetteers = {
            member.name.lower(): member
            for member in members
            if member.parent == folder
            and member.name.lower().startswith("gazetteer.")
            and member.suffix.lower() == ".utf8"
        }
        preferred = (language.lower().replace("-", "_"), language.lower().split("-")[0], "en")
        if gazetteers:
            peak_file = next(
                (gazetteers[f"gazetteer.{locale}.utf8"] for locale in preferred
                 if f"gazetteer.{locale}.utf8" in gazetteers),
                next(iter(gazetteers.values())),
            )
            try:
                data["peaks"] = _peaks(_read_member(archive, peak_file, MAX_TEXT).decode("utf-8-sig"))
            except (ValueError, RuntimeError, BadZipFile, CompressionError):
                data["omitted"].append("peaks")
        if folder / "landscape.ini" in members:
            try:
                ini = ConfigParser(interpolation=None)
                ini.read_string(_read_member(archive, folder / "landscape.ini", MAX_TEXT).decode("utf-8-sig"))
                data["panorama"] = _panorama(archive, folder, ini)
                data["panorama_id"] = sha256(content).hexdigest()
            except (ValueError, RuntimeError, BadZipFile, CompressionError, KeyError, TypeError, ConfigError):
                data["omitted"].append("panorama")
        return data


def parse_upload(content: bytes, language: str) -> dict:
    """Auto-detect a Stellarium archive, horizon text, or standalone gazetteer."""
    if len(content) > MAX_UPLOAD:
        raise ValueError("Upload is too large")
    if content.startswith(b"PK\x03\x04"):
        try:
            return _stellarium(content, language)
        except (BadZipFile, CompressionError, RuntimeError, KeyError) as err:
            raise ValueError("Invalid Stellarium archive") from err
    if len(content) > MAX_TEXT:
        raise ValueError("Text upload is too large")
    text = content.decode("utf-8-sig")
    if any("|" in line for line in text.splitlines() if not line.lstrip().startswith("#")):
        return {"peaks": _peaks(text)}
    return _horizon_data(text)


def export_horizon(horizon: Horizon, latitude: float, longitude: float, altitude: float | None) -> str:
    """Export the normalized angles and exact configured observer coordinates."""
    north = "S" if latitude < 0 else "N"
    east = "W" if longitude < 0 else "E"
    lat, lon = (format(Decimal(str(abs(value))), "f") for value in (latitude, longitude))
    lines = [
        "# Horizon description file for Stellarium",
        f"# {lat}°{north}, {lon}°{east}",
    ]
    if altitude is not None:
        lines.append(f"# Viewpoint elevation above sea level: {altitude} m")
    lines.append("# Azimuth Altitude")
    lines.extend(f"{azimuth} {elevation}" for azimuth, elevation in zip(horizon.bearings, horizon.elevations, strict=True))
    return "\n".join(lines) + "\n"
