import json
import unittest
from unittest import mock

import sparky.weather_context as weather_module
from sparky.weather_context import (
    _condition,
    clear_cache,
    local_weather,
    weather_context,
)

IP_PAYLOAD = {
    "city": "Hanoi",
    "country_name": "Vietnam",
    "latitude": 21.03,
    "longitude": 105.85,
}
FORECAST_PAYLOAD = {"current": {"temperature_2m": 28, "weather_code": 2}}


class FakeResponse:
    def __init__(self, payload):
        self._body = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False


class LocalWeatherTests(unittest.TestCase):
    def test_fetches_ip_location_then_current_conditions(self):
        responses = [FakeResponse(IP_PAYLOAD), FakeResponse(FORECAST_PAYLOAD)]
        with mock.patch.object(
            weather_module, "urlopen", side_effect=responses
        ) as urlopen:
            weather = local_weather()

        self.assertEqual(
            weather,
            {"place": "Hanoi", "temperature_c": 28, "condition": "partly cloudy"},
        )
        self.assertEqual(urlopen.call_count, 2)
        self.assertIn("ipwho.is", urlopen.call_args_list[0].args[0].full_url)
        self.assertIn("api.open-meteo.com", urlopen.call_args_list[1].args[0].full_url)

    def test_falls_back_to_country_when_city_is_missing(self):
        payload = dict(IP_PAYLOAD, city="")
        responses = [FakeResponse(payload), FakeResponse(FORECAST_PAYLOAD)]
        with mock.patch.object(weather_module, "urlopen", side_effect=responses):
            weather = local_weather()
        self.assertEqual(weather["place"], "Vietnam")

    def test_condition_codes_map_to_spoken_words(self):
        cases = {
            0: "clear",
            2: "partly cloudy",
            3: "overcast",
            61: "rainy",
            75: "snowy",
            95: "thunderstorms",
            999: "unsettled",
        }
        for code, expected in cases.items():
            with self.subTest(code=code):
                self.assertEqual(_condition(code), expected)


class WeatherContextTests(unittest.TestCase):
    def setUp(self):
        clear_cache()

    def tearDown(self):
        clear_cache()

    def test_line_includes_place_temperature_and_condition(self):
        line = "The current local weather in Hanoi is 28°C and partly cloudy."
        with mock.patch.object(weather_module, "_weather_line", return_value=line):
            self.assertEqual(weather_context(now=1000), line)

    def test_line_without_a_place_is_still_readable(self):
        with mock.patch.object(
            weather_module,
            "_weather_line",
            return_value="The current local weather is 28°C and partly cloudy.",
        ):
            self.assertIn("is 28°C", weather_context(now=1000))

    def test_cache_avoids_refetch_within_ttl(self):
        with mock.patch.object(
            weather_module, "_weather_line", return_value="cached"
        ) as fetch:
            weather_context(now=1000)
            weather_context(now=1000 + 100)
        fetch.assert_called_once_with()

    def test_refetches_after_ttl(self):
        with mock.patch.object(
            weather_module, "_weather_line", side_effect=["old", "new"]
        ) as fetch:
            self.assertEqual(weather_context(now=1000), "old")
            self.assertEqual(weather_context(now=1000 + 21601), "new")
        self.assertEqual(fetch.call_count, 2)

    def test_failure_keeps_last_line_and_suppresses_retries_until_expiry(self):
        with mock.patch.object(
            weather_module, "_weather_line", side_effect=["cached", RuntimeError("boom")]
        ) as fetch:
            self.assertEqual(weather_context(now=1000), "cached")
            self.assertEqual(weather_context(now=1000 + 21601), "cached")
            self.assertEqual(weather_context(now=1000 + 21602), "cached")
        self.assertEqual(fetch.call_count, 2)

    def test_failure_without_prior_cache_returns_empty_string(self):
        with mock.patch.object(
            weather_module, "_weather_line", side_effect=RuntimeError("boom")
        ):
            self.assertEqual(weather_context(now=1000), "")

    def test_clear_cache_forces_a_refetch(self):
        with mock.patch.object(
            weather_module, "_weather_line", side_effect=["a", "b"]
        ) as fetch:
            self.assertEqual(weather_context(now=1000), "a")
            clear_cache()
            self.assertEqual(weather_context(now=1001), "b")
        self.assertEqual(fetch.call_count, 2)

    def test_failure_logs_no_location_or_weather_details(self):
        with mock.patch.object(
            weather_module,
            "_weather_line",
            side_effect=RuntimeError("Hanoi 21.03 105.85 28C"),
        ), self.assertLogs(weather_module.logger, level="WARNING") as logs:
            weather_context(now=1000)
        self.assertEqual(len(logs.records), 1)
        self.assertNotIn("Hanoi", logs.output[0])
        self.assertNotIn("21.03", logs.output[0])


if __name__ == "__main__":
    unittest.main()
