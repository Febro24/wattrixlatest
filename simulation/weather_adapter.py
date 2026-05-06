"""
Weather adapter for the energy simulation engine.

Provides a single entry point for weather data that can switch between:
1) Synthetic weather (existing WeatherGenerator) when USE_REAL_WEATHER is False
2) Real weather from NASA POWER (solar, temperature) + Open-Meteo (cloud cover) when True

Configuration is read from environment variable USE_REAL_WEATHER (default: False).
On API failure, falls back to synthetic weather automatically.

Caching logic:
- Cache key: (date_str "YYYY-MM-DD", hour 0..23, latitude_rounded, longitude_rounded).
  Lat/lon are rounded to 4 decimals (~11 m) so the same location reuses entries.
- On a cache miss for a given (date, hour, lat, lon), we fetch the full day for that
  location from both NASA POWER and Open-Meteo, then store all 24 hours for that day
  in the cache. So we make at most one NASA and one Open-Meteo request per (date, lat, lon),
  i.e. once per day per location, not once per hour.
- Cache is in-memory only (dict). Clear with clear_weather_cache() if needed.
"""

import logging
import os
from datetime import datetime
from typing import Dict, Optional, Tuple

import requests

# Import existing synthetic generator (no modifications to its logic)
from engines.weather_generator import WeatherGenerator

logger = logging.getLogger(__name__)

# -----------------------------------------------------------------------------
# Configuration (centralized, no hardcoded coordinates)
# -----------------------------------------------------------------------------

# Default timeout for all external API calls (seconds)
API_TIMEOUT_SECONDS = 5

# NASA POWER: base URL and community (RE = Renewable Energy)
NASA_POWER_BASE_URL = "https://power.larc.nasa.gov/api/temporal/hourly/point"

# Open-Meteo: forecast (for current/future) and archive (for past)
OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"


def _use_real_weather() -> bool:
    """
    Whether to use real weather APIs. Loaded from environment USE_REAL_WEATHER.
    Accepts: true, 1, yes (case-insensitive). Default: False.
    """
    raw = os.environ.get("USE_REAL_WEATHER", "false").strip().lower()
    return raw in ("true", "1", "yes")


# -----------------------------------------------------------------------------
# In-memory cache: one entry per (date, hour, lat, lon)
# -----------------------------------------------------------------------------
# Key: (date_str "YYYY-MM-DD", hour 0..23, lat_rounded, lon_rounded)
# Value: {"solar_radiation": float, "temperature": float, "cloud_coverage": float}
# We round lat/lon to 4 decimals (~11 m) to avoid cache fragmentation for same location.
_weather_cache: Dict[Tuple[str, int, float, float], Dict[str, float]] = {}


def _cache_key(timestamp: datetime, latitude: float, longitude: float) -> Tuple[str, int, float, float]:
    """Build cache key: (date_str, hour, lat_rounded, lon_rounded)."""
    date_str = timestamp.strftime("%Y-%m-%d")
    hour = timestamp.hour
    lat_r = round(float(latitude), 4)
    lon_r = round(float(longitude), 4)
    return (date_str, hour, lat_r, lon_r)


def _get_from_cache(timestamp: datetime, latitude: float, longitude: float) -> Optional[Dict[str, float]]:
    """Return cached weather for this (timestamp, lat, lon) or None."""
    key = _cache_key(timestamp, latitude, longitude)
    return _weather_cache.get(key)


def _set_cache(timestamp: datetime, latitude: float, longitude: float, data: Dict[str, float]) -> None:
    """Store weather in cache for this (timestamp, lat, lon)."""
    key = _cache_key(timestamp, latitude, longitude)
    _weather_cache[key] = data


def _fetch_nasa_power_day(
    latitude: float, longitude: float, date_str: str
) -> Optional[Dict[int, Dict[str, float]]]:
    """
    Fetch one full day of NASA POWER data (T2M, ALLSKY_SFC_SW_DWN) for the given location.
    Returns dict: hour (0..23) -> {"solar_radiation": W/m², "temperature": °C}, or None on failure.
    """
    # start/end in YYYYMMDD
    start = end = date_str.replace("-", "")
    url = (
        f"{NASA_POWER_BASE_URL}"
        f"?parameters=T2M,ALLSKY_SFC_SW_DWN"
        f"&community=RE"
        f"&longitude={longitude}&latitude={latitude}"
        f"&start={start}&end={end}"
        f"&format=JSON"
    )
    try:
        logger.debug("NASA POWER request: %s", url)
        resp = requests.get(url, timeout=API_TIMEOUT_SECONDS)
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError) as e:
        logger.warning("NASA POWER API request failed: %s", e)
        return None

    # Parse JSON: properties.parameter.T2M and ALLSKY_SFC_SW_DWN
    # Keys are often "YYYYMMDDHH" (e.g. 2024010114 for 2 PM) or "YYYY-MM-DD HH:MM:SS"
    try:
        params = data.get("properties", {}).get("parameter", {})
        t2m = params.get("T2M", {})
        sw_dwn = params.get("ALLSKY_SFC_SW_DWN", {})
    except (AttributeError, TypeError):
        logger.warning("NASA POWER response structure unexpected")
        return None

    def get_hour_value(d: dict, hour: int) -> Optional[float]:
        key1 = f"{start}{hour:02d}"
        key2 = f"{date_str} {hour:02d}:00:00"
        key3 = f"{date_str}T{hour:02d}:00:00"
        v = d.get(key1) or d.get(key2) or d.get(key3)
        if v is not None:
            try:
                return float(v)
            except (TypeError, ValueError):
                pass
        for k, val in d.items():
            if f"{hour:02d}" in k or f" {hour:02d}:" in k:
                try:
                    return float(val)
                except (TypeError, ValueError):
                    pass
        return None

    result = {}
    for hour in range(24):
        temp_val = get_hour_value(t2m, hour)
        sw_val = get_hour_value(sw_dwn, hour)
        if temp_val is None:
            temp_val = 15.0
        if sw_val is None:
            sw_val = 0.0
        # ALLSKY_SFC_SW_DWN: hourly in MJ/m² -> W/m² = MJ/m² * 1e6 / 3600
        if sw_val < 10:
            solar_w_m2 = sw_val * 1e6 / 3600.0
        else:
            solar_w_m2 = sw_val
        result[hour] = {
            "solar_radiation": max(0.0, solar_w_m2),
            "temperature": temp_val,
        }
    logger.info("NASA POWER API: fetched day %s for (%.4f, %.4f)", date_str, latitude, longitude)
    return result


def _fetch_open_meteo_day(
    latitude: float, longitude: float, date_str: str
) -> Optional[Dict[int, float]]:
    """
    Fetch one full day of Open-Meteo cloud cover for the given location.
    Returns dict: hour (0..23) -> cloud_coverage (0-1), or None on failure.
    """
    base_url = OPEN_METEO_ARCHIVE_URL if date_str < datetime.utcnow().strftime("%Y-%m-%d") else OPEN_METEO_FORECAST_URL
    url = (
        f"{base_url}"
        f"?latitude={latitude}&longitude={longitude}"
        f"&start_date={date_str}&end_date={date_str}"
        f"&hourly=cloud_cover"
    )
    try:
        logger.debug("Open-Meteo request: %s", url)
        resp = requests.get(url, timeout=API_TIMEOUT_SECONDS)
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError) as e:
        logger.warning("Open-Meteo API request failed: %s", e)
        return None

    try:
        times = data.get("hourly", {}).get("time", [])
        cloud = data.get("hourly", {}).get("cloud_cover", [])
    except (AttributeError, TypeError):
        logger.warning("Open-Meteo response structure unexpected")
        return None

    result = {}
    for i, t in enumerate(times):
        try:
            # Parse "YYYY-MM-DDTHH:MM" or "YYYY-MM-DD HH:MM"
            if "T" in str(t):
                hour = int(str(t).split("T")[1][:2])
            else:
                hour = int(str(t).split(" ")[1][:2])
            val = cloud[i] if i < len(cloud) else 0
            # Open-Meteo cloud_cover is 0-100 %
            result[hour] = min(1.0, max(0.0, float(val) / 100.0))
        except (IndexError, ValueError, TypeError):
            continue
    logger.info("Open-Meteo API: fetched day %s for (%.4f, %.4f)", date_str, latitude, longitude)
    return result


def _fetch_real_weather(
    timestamp: datetime, latitude: float, longitude: float
) -> Optional[Dict[str, float]]:
    """
    Fetch real weather for one (timestamp, lat, lon). Uses cache; on cache miss
    fetches full day from NASA POWER and Open-Meteo, fills cache for that day, then returns.
    Returns None on failure (caller should fall back to synthetic).
    """
    key = _cache_key(timestamp, latitude, longitude)
    if key in _weather_cache:
        return _weather_cache[key]

    date_str = timestamp.strftime("%Y-%m-%d")
    hour = timestamp.hour

    nasa = _fetch_nasa_power_day(latitude, longitude, date_str)
    open_meteo = _fetch_open_meteo_day(latitude, longitude, date_str)

    if nasa is None:
        return None

    # Build result for each hour of the day and cache
    for h in range(24):
        entry = nasa.get(h, {"solar_radiation": 0.0, "temperature": 15.0}).copy()
        cloud = 0.0
        if open_meteo is not None:
            cloud = open_meteo.get(h, 0.0)
        entry["cloud_coverage"] = cloud
        day_ts = timestamp.replace(hour=h, minute=0, second=0, microsecond=0)
        _set_cache(day_ts, latitude, longitude, entry)

    return _weather_cache.get(key)


def get_weather(
    timestamp: datetime,
    latitude: float,
    longitude: float,
    synthetic_generator: Optional[WeatherGenerator] = None,
) -> Dict:
    """
    Get weather for the given timestamp and location.

    - If USE_REAL_WEATHER is True: fetches from NASA POWER + Open-Meteo (with cache and
      fallback to synthetic on API failure).
    - If USE_REAL_WEATHER is False: uses the existing synthetic WeatherGenerator (no
      change to formulas or behavior).

    Args:
        timestamp: Current simulation timestep (datetime).
        latitude: Location latitude (used for real API and for synthetic location).
        longitude: Location longitude (used for real API; synthetic generator uses latitude only).
        synthetic_generator: Optional WeatherGenerator instance for synthetic path.
            If None, a default is created with location_latitude=latitude.

    Returns:
        Dict with keys:
          - timestamp: ISO format string
          - solar_radiation: float (W/m²)
          - temperature: float (°C)
          - cloud_coverage: float (0-1)
    """
    if _use_real_weather():
        weather = _fetch_real_weather(timestamp, latitude, longitude)
        if weather is not None:
            return {
                "timestamp": timestamp.isoformat(),
                "solar_radiation": round(weather["solar_radiation"], 2),
                "temperature": round(weather["temperature"], 2),
                "cloud_coverage": round(weather["cloud_coverage"], 3),
            }
        logger.warning("Real weather API failed; falling back to synthetic for %s", timestamp)
        # Fall through to synthetic
    # Synthetic path: use existing generator unchanged
    gen = synthetic_generator or WeatherGenerator(location_latitude=latitude)
    return gen.generate_weather(timestamp)


def clear_weather_cache() -> None:
    """Clear the in-memory weather cache (e.g. for tests or memory control)."""
    global _weather_cache
    _weather_cache = {}
    logger.debug("Weather cache cleared")


# -----------------------------------------------------------------------------
# Example configuration (environment variables or .env)
# -----------------------------------------------------------------------------
# USE_REAL_WEATHER=true
# USE_REAL_WEATHER=false
# WATTRIX_DEFAULT_LATITUDE=9.5916
# WATTRIX_DEFAULT_LONGITUDE=76.5222
#
# Or when calling run_simulation.py: --lat 9.5916 --lon 76.5222
# And: set USE_REAL_WEATHER=true (Windows) / export USE_REAL_WEATHER=true (Unix)
