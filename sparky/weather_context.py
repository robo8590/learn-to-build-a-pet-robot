"""Cached local-weather context for prompts.

Like ``time_context``, this produces one plain-text line that is folded into
Sparky's single chat system prompt every turn. Weather is fetched for the
device's own location using its public IP (the way a web search for "weather"
uses the searcher's IP), then cached for a few hours so an ordinary question
costs no network request.

A failed lookup never breaks a turn: the last known line is kept (or an empty
string when there is none) and no retry happens until the cache expires.
"""

import json
import logging
import time
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from sparky.config.settings import WEATHER_CACHE_SEC, WEATHER_TIMEOUT

logger = logging.getLogger(__name__)

_IP_URL = "https://ipwho.is/"
_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# WMO weather codes -> short words that are natural to speak and easy for the
# model to use in an answer.
_CONDITIONS = {
    0: "clear",
    1: "mainly clear",
    2: "partly cloudy",
    3: "overcast",
    45: "foggy",
    48: "foggy",
    51: "drizzly",
    53: "drizzly",
    55: "drizzly",
    56: "drizzly",
    57: "drizzly",
    61: "rainy",
    63: "rainy",
    65: "rainy",
    66: "rainy",
    67: "rainy",
    71: "snowy",
    73: "snowy",
    75: "snowy",
    77: "snowy",
    80: "showery",
    81: "showery",
    82: "showery",
    85: "showery",
    86: "showery",
    95: "thunderstorms",
    96: "thunderstorms",
    99: "thunderstorms",
}

_cache = {"context": "", "fetched_at": None}


def clear_cache():
    """Forget the cached weather line (used by tests and manual refreshes)."""
    _cache["context"] = ""
    _cache["fetched_at"] = None


def _get_json(url):
    """Fetch one JSON document, logging only the host and latency."""
    request = Request(url, headers={"User-Agent": "Sparky/1.0"})
    started = time.monotonic()
    with urlopen(request, timeout=WEATHER_TIMEOUT) as response:
        payload = json.load(response)
    logger.debug(
        "Weather GET %s -> ok in %.0fms",
        urlsplit(url).hostname,
        (time.monotonic() - started) * 1000,
    )
    return payload


def _condition(code):
    return _CONDITIONS.get(code, "unsettled")


def local_weather():
    """Return current conditions for the device's location as a small dict."""
    location = _get_json(_IP_URL)
    latitude = location["latitude"]
    longitude = location["longitude"]
    place = location.get("city") or location.get("country_name") or ""

    query = urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,weather_code",
            "timezone": "auto",
        }
    )
    forecast = _get_json(f"{_FORECAST_URL}?{query}")
    current = forecast["current"]
    return {
        "place": place,
        "temperature_c": current["temperature_2m"],
        "condition": _condition(current["weather_code"]),
    }


def _weather_line():
    weather = local_weather()
    temperature = f"{weather['temperature_c']:g}°C"
    where = f" in {weather['place']}" if weather["place"] else ""
    return (
        f"The current local weather{where} is {temperature} "
        f"and {weather['condition']}."
    )


def weather_context(now=None):
    """Return a one-line weather description for the prompt, cached by time.

    ``now`` is an injectable epoch-seconds clock so tests can advance the cache
    without waiting. A failed refresh keeps the previous line and suppresses
    retries until the cache expires.
    """
    now = time.time() if now is None else now
    fetched_at = _cache["fetched_at"]
    if fetched_at is not None and now - fetched_at < WEATHER_CACHE_SEC:
        return _cache["context"]

    try:
        context = _weather_line()
    except Exception:
        # Never log the IP, coordinates, city, or any conversation text.
        logger.warning("Weather lookup failed; keeping the last known context.")
        context = _cache["context"]

    _cache["context"] = context
    _cache["fetched_at"] = now
    return context
