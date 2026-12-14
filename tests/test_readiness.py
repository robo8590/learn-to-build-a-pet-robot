import unittest
from unittest.mock import Mock, patch

from sparky.config.runtime import RuntimeConfig
from sparky.llm import text_llm
from sparky.llm.backends.base import Capabilities, HealthStatus
from sparky.llm.backends.remote_http import ProviderUnavailable
from sparky.llm.conversation import Conversation
from sparky.llm.readiness import ServerNotReady, wait_for_server

CONFIG = RuntimeConfig(url="http://127.0.0.1:8080/v1", model="model-a")


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class FakeProvider:
    capabilities = Capabilities(supports_vision=True, supports_streaming=True)

    def __init__(self, statuses):
        self.statuses = list(statuses)
        self.calls = 0

    def health(self):
        index = min(self.calls, len(self.statuses) - 1)
        self.calls += 1
        return self.statuses[index]


class ReadinessTests(unittest.TestCase):
    def test_healthy_server_returns_immediately(self):
        provider = FakeProvider([HealthStatus(True, "ok")])
        clock = FakeClock()

        status = wait_for_server(provider, clock=clock, sleep=clock.sleep)

        self.assertTrue(status.ok)
        self.assertEqual(provider.calls, 1)
        self.assertEqual(clock.now, 0.0)

    def test_waits_until_server_becomes_healthy(self):
        provider = FakeProvider(
            [HealthStatus(False, "loading"), HealthStatus(False, "loading"), HealthStatus(True, "ok")]
        )
        clock = FakeClock()

        status = wait_for_server(
            provider, timeout=5.0, interval=0.5, clock=clock, sleep=clock.sleep
        )

        self.assertTrue(status.ok)
        self.assertEqual(provider.calls, 3)
        self.assertEqual(clock.now, 1.0)

    def test_returns_last_status_after_timeout(self):
        provider = FakeProvider([HealthStatus(False, "loading")])
        clock = FakeClock()

        status = wait_for_server(
            provider, timeout=1.0, interval=0.5, clock=clock, sleep=clock.sleep
        )

        self.assertFalse(status.ok)
        self.assertEqual(status.detail, "loading")
        self.assertGreaterEqual(clock.now, 1.0)


class InitializeReadinessTests(unittest.TestCase):
    def test_unhealthy_server_raises_with_url_and_detail(self):
        provider = FakeProvider([HealthStatus(False, "HTTP 503")])
        with patch(
            "sparky.llm.backends.factory.resolve_runtime_config", return_value=CONFIG
        ), patch(
            "sparky.llm.backends.factory.build_provider", return_value=provider
        ), patch(
            "sparky.llm.backends.factory.wait_for_server",
            return_value=HealthStatus(False, "HTTP 503"),
        ):
            from sparky.llm.backends.factory import initialize_llm

            with self.assertRaises(ServerNotReady) as raised:
                initialize_llm(None)

        self.assertIn(CONFIG.url, str(raised.exception))
        self.assertIn("HTTP 503", str(raised.exception))

    def test_wait_false_skips_the_readiness_check(self):
        provider = FakeProvider([HealthStatus(False, "loading")])
        with patch(
            "sparky.llm.backends.factory.resolve_runtime_config",
            return_value=CONFIG,
        ) as resolve_config, patch(
            "sparky.llm.backends.factory.build_provider", return_value=provider
        ), patch(
            "sparky.llm.backends.factory.wait_for_server"
        ) as wait:
            from sparky.llm.backends.factory import initialize_llm

            initialize_llm(None, wait=False)

        wait.assert_not_called()
        self.assertEqual(resolve_config.call_args.kwargs["ready_timeout"], 0.0)
        self.assertIsNone(resolve_config.call_args.kwargs["fallback_model"])
        self.assertEqual(provider.calls, 0)

    def test_fallback_model_is_passed_to_config_resolution(self):
        provider = FakeProvider([HealthStatus(False, "loading")])
        with patch(
            "sparky.llm.backends.factory.resolve_runtime_config",
            return_value=CONFIG,
        ) as resolve_config, patch(
            "sparky.llm.backends.factory.build_provider", return_value=provider
        ):
            from sparky.llm.backends.factory import initialize_llm

            initialize_llm(None, wait=False, fallback_model="unavailable")

        self.assertEqual(
            resolve_config.call_args.kwargs["fallback_model"], "unavailable"
        )


class DegradedConversationTests(unittest.TestCase):
    def test_unreachable_server_speaks_a_clear_message(self):
        llm = Mock()
        llm.stream_chat.side_effect = ProviderUnavailable("connection refused")
        conversation = Conversation()

        sentences = list(text_llm.stream_response(llm, "hi", conversation))

        self.assertEqual(sentences, [text_llm._SERVER_DOWN_REPLY])
        self.assertEqual(conversation.turn_count, 0)

    def test_unreachable_server_answers_time_locally(self):
        llm = Mock()
        llm.stream_chat.side_effect = ProviderUnavailable("connection refused")

        with patch("sparky.llm.text_llm.spoken_time", return_value="3:45 PM"):
            sentences = list(text_llm.stream_response(llm, "what time is it?"))

        self.assertEqual(sentences, ["It's 3:45 PM."])

    def test_unreachable_server_answers_weather_locally(self):
        line = "The current local weather in Hanoi is 28°C and partly cloudy."
        llm = Mock()
        llm.stream_chat.side_effect = ProviderUnavailable("connection refused")

        with patch("sparky.llm.text_llm.weather_context", return_value=line):
            sentences = list(text_llm.stream_response(llm, "what's the weather?"))

        self.assertEqual(sentences, [line])

    def test_unreachable_server_reports_when_weather_is_unavailable(self):
        llm = Mock()
        llm.stream_chat.side_effect = ProviderUnavailable("connection refused")

        with patch("sparky.llm.text_llm.weather_context", return_value=""):
            sentences = list(text_llm.stream_response(llm, "what's the weather?"))

        self.assertEqual(sentences, [text_llm._WEATHER_DOWN_REPLY])

    def test_local_answer_does_not_change_memory(self):
        llm = Mock()
        llm.stream_chat.side_effect = ProviderUnavailable("connection refused")
        conversation = Conversation()

        with patch("sparky.llm.text_llm.spoken_time", return_value="3:45 PM"):
            sentences = list(
                text_llm.stream_response(llm, "what time is it?", conversation)
            )

        self.assertEqual(sentences, ["It's 3:45 PM."])
        self.assertEqual(conversation.turn_count, 0)

    def test_unreachable_server_during_vision_is_reported(self):
        from sparky.llm import vision_llm

        llm = Mock()
        llm.vision_chat.side_effect = ProviderUnavailable("connection refused")
        conversation = Conversation()

        reply = vision_llm.generate_vision_response(
            llm, b"jpeg", "read this", conversation
        )

        self.assertEqual(reply, vision_llm._SERVER_DOWN_REPLY)
        self.assertEqual(conversation.turn_count, 0)


if __name__ == "__main__":
    unittest.main()
