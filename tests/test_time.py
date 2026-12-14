import unittest
from datetime import datetime

from sparky.commands import is_time_command, is_weather_command
from sparky.time_context import spoken_time, time_context


class SpokenTimeTests(unittest.TestCase):
    def test_leading_zero_hour_is_dropped(self):
        self.assertEqual(spoken_time(datetime(2026, 12, 13, 15, 45)), "3:45 PM")

    def test_morning_and_afternoon(self):
        self.assertEqual(spoken_time(datetime(2026, 12, 13, 9, 0)), "9:00 AM")
        self.assertEqual(spoken_time(datetime(2026, 12, 13, 15, 5)), "3:05 PM")

    def test_noon_and_midnight(self):
        self.assertEqual(spoken_time(datetime(2026, 12, 13, 12, 0)), "12:00 PM")
        self.assertEqual(spoken_time(datetime(2026, 12, 13, 0, 0)), "12:00 AM")


class TimeContextTests(unittest.TestCase):
    def test_includes_weekday_date_and_spoken_time(self):
        context = time_context(datetime(2026, 12, 13, 15, 45))
        self.assertIn("Sunday, December 13, 2026", context)
        self.assertIn("3:45 PM", context)

    def test_single_digit_day_has_no_leading_zero(self):
        context = time_context(datetime(2026, 12, 3, 9, 5))
        self.assertIn("December 3, 2026", context)


class IsTimeCommandTests(unittest.TestCase):
    def test_time_phrases(self):
        for text in (
            "what time is it",
            "What time is it?",
            "what time is it now",
            "what's the time",
            "whats the time?",
            "what is the time",
            "tell me the time",
            "do you know what time it is",
        ):
            with self.subTest(text=text):
                self.assertTrue(is_time_command(text))

    def test_other_utterances(self):
        for text in (
            "what is 2 + 2?",
            "what time did you say that?",
            "tell me a story",
            "sleep",
            "exit",
            "",
            None,
        ):
            with self.subTest(text=text):
                self.assertFalse(is_time_command(text))


class IsWeatherCommandTests(unittest.TestCase):
    def test_weather_phrases(self):
        for text in (
            "what's the weather",
            "What is the weather like?",
            "how's the weather",
            "tell me the weather",
            "what's the temperature?",
            "how hot is it",
            "is it raining",
        ):
            with self.subTest(text=text):
                self.assertTrue(is_weather_command(text))

    def test_other_utterances(self):
        for text in (
            "what is 2 + 2?",
            "what's the weather like in Paris?",
            "tell me a story",
            "sleep",
            "",
            None,
        ):
            with self.subTest(text=text):
                self.assertFalse(is_weather_command(text))


if __name__ == "__main__":
    unittest.main()
