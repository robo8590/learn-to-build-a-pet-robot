import os
import unittest
from unittest import mock

import offline_robot
import sparky.config.settings as settings
import sparky.vision.turn as vision_turn
from sparky.commands import is_sleep_command, parse_wakeword
from sparky.config.runtime import UNAVAILABLE_MODEL


class StopLoop(Exception):
    """Raised by the fake record_audio when a loop test runs out of turns."""


class ParseWakewordTests(unittest.TestCase):
    def test_trigger_forms(self):
        cases = {
            "Hey Sparky, what's 2 + 2?": "what's 2 + 2?",
            "hey sparky what is 2 + 2": "what is 2 + 2",
            "Hi Sparky, tell me a story": "tell me a story",
            "Okay Sparky, look and read this": "look and read this",
            "Sparky, what time is it?": "what time is it?",
            "Hey, Sparky!": "",
            "Hey Sparky": "",
            "Hey Sparky!": "",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(parse_wakeword(text), expected)

    def test_non_wake_utterances(self):
        for text in (
            "what is 2 + 2?",
            "tell sparky a story",
            "hey there",
            "sparkplug hello",
            "sparkyland is fun",
            "",
            None,
        ):
            with self.subTest(text=text):
                self.assertIsNone(parse_wakeword(text))


class SleepCommandTests(unittest.TestCase):
    def test_sleep_phrases(self):
        for text in ("sleep", "Sleep!", "stop", "bye", "Bye!", "goodbye"):
            with self.subTest(text=text):
                self.assertTrue(is_sleep_command(text))

    def test_whole_utterance_only(self):
        for text in ("sleep well", "look and read this sleep sign", "exit", ""):
            with self.subTest(text=text):
                self.assertFalse(is_sleep_command(text))


class AwakeTimeoutSettingsTests(unittest.TestCase):
    def test_env_sets_awake_timeout(self):
        try:
            with mock.patch.dict(
                os.environ, {"ROBOT_AWAKE_TIMEOUT_SEC": "45"}
            ):
                import importlib

                importlib.reload(settings)
                self.assertEqual(settings.ROBOT_AWAKE_TIMEOUT_SEC, 45.0)
        finally:
            import importlib

            importlib.reload(settings)


class WakeLoopTests(unittest.TestCase):
    def _run_loop(self, transcripts):
        spoken = []
        llm_calls = []

        def fake_stream(llm, text, conversation):
            llm_calls.append(text)
            return ["A reply."]

        patches = [
            mock.patch.object(
                offline_robot, "initialize_llm", return_value=(object(), True)
            ),
            mock.patch.object(offline_robot, "initialize_whisper", return_value=object()),
            mock.patch.object(offline_robot, "speak", side_effect=spoken.append),
            mock.patch.object(offline_robot, "stream_response", side_effect=fake_stream),
            mock.patch.object(
                offline_robot,
                "record_audio",
                side_effect=[object() for _ in transcripts] + [StopLoop()],
            ),
            mock.patch.object(offline_robot, "transcribe_audio", side_effect=list(transcripts)),
        ]
        for patch in patches:
            patch.start()
        try:
            offline_robot.main([])
        except StopLoop:
            pass
        finally:
            for patch in reversed(patches):
                patch.stop()
        return spoken, llm_calls

    def test_asleep_ignores_non_wake_and_sleep_word_sleeps(self):
        spoken, llm_calls = self._run_loop(
            [
                "what is 2 + 2?",  # asleep: ignored, never reaches the LLM
                "Hey Sparky, what is 2 + 2?",  # wakes, prefix stripped
                "and times 3?",  # awake follow-up, no prefix needed
                "sleep",  # back to sleep, process stays up
                "plus 4?",  # asleep again: ignored
            ]
        )
        self.assertEqual(llm_calls, ["what is 2 + 2?", "and times 3?"])
        self.assertEqual(spoken.count("A reply."), 2)
        self.assertTrue(any("Hey Sparky" in line for line in spoken))

    def test_wake_alone_acknowledges_then_listens(self):
        spoken, llm_calls = self._run_loop(["Hey Sparky", "what is 2 + 2?"])
        self.assertEqual(llm_calls, ["what is 2 + 2?"])
        self.assertIn("Hi! How can I help?", spoken)

    def test_wake_prefix_stripped_before_look_command(self):
        with mock.patch.object(vision_turn, "run_vision_once") as run_vision:
            spoken, llm_calls = self._run_loop(
                ["Hey Sparky, look and read this exit sign"]
            )
        run_vision.assert_called_once()
        self.assertEqual(run_vision.call_args.args[2], "read this exit sign")
        self.assertEqual(llm_calls, [])

    def test_startup_skips_the_server_wait(self):
        init = mock.Mock(return_value=(object(), True))
        patches = [
            mock.patch.object(offline_robot, "initialize_llm", init),
            mock.patch.object(offline_robot, "initialize_whisper", return_value=object()),
            mock.patch.object(offline_robot, "speak"),
            mock.patch.object(
                offline_robot,
                "record_audio",
                side_effect=[object(), object()],
            ),
            mock.patch.object(
                offline_robot,
                "transcribe_audio",
                side_effect=["Hey Sparky", "exit"],
            ),
        ]
        for patch in patches:
            patch.start()
        try:
            offline_robot.main([])
        finally:
            for patch in reversed(patches):
                patch.stop()

        self.assertEqual(init.call_count, 1)
        self.assertIsNotNone(init.call_args.args[0])
        self.assertEqual(
            init.call_args.kwargs,
            {"wait": False, "fallback_model": UNAVAILABLE_MODEL},
        )

    def test_time_questions_go_to_the_llm_when_available(self):
        spoken, llm_calls = self._run_loop(
            ["Hey Sparky, what time is it?", "what's the time?"]
        )
        self.assertEqual(llm_calls, ["what time is it?", "what's the time?"])
        self.assertEqual(spoken.count("A reply."), 2)
        self.assertFalse(any("It's " in line for line in spoken))

    def test_time_question_while_asleep_is_still_ignored(self):
        spoken, llm_calls = self._run_loop(
            ["what time is it?", "Hey Sparky, what time is it?"]
        )
        self.assertEqual(llm_calls, ["what time is it?"])
        self.assertEqual(spoken.count("A reply."), 1)

    def test_exit_word_quits_while_awake(self):
        spoken, llm_calls = self._run_loop(
            ["Hey Sparky, what is 2 + 2?", "exit"]
        )
        self.assertEqual(llm_calls, ["what is 2 + 2?"])
        self.assertIn("Goodbye! Have a wonderful day!", spoken)

    def test_awake_timeout_returns_to_sleep(self):
        clock = [1000.0]
        llm_calls = []
        record_calls = [0]

        def fake_record():
            record_calls[0] += 1
            if record_calls[0] == 2:
                # 31s of silence: record_audio times out with no audio.
                clock[0] += 31
                return None
            if record_calls[0] == 5:
                raise StopLoop()
            return object()

        def fake_stream(llm, text, conversation):
            llm_calls.append(text)
            return ["A reply."]

        patches = [
            mock.patch.object(
                offline_robot, "initialize_llm", return_value=(object(), True)
            ),
            mock.patch.object(offline_robot, "initialize_whisper", return_value=object()),
            mock.patch.object(offline_robot, "speak"),
            mock.patch.object(offline_robot, "stream_response", side_effect=fake_stream),
            mock.patch.object(offline_robot, "record_audio", side_effect=fake_record),
            mock.patch.object(
                offline_robot,
                "transcribe_audio",
                side_effect=[
                    "Hey Sparky, what is 2 + 2?",
                    "and times 3?",  # after the timeout: ignored
                    "Hey Sparky, plus 1?",  # re-wakes
                ],
            ),
            mock.patch.object(
                offline_robot.time, "monotonic", side_effect=lambda: clock[0]
            ),
            mock.patch.object(offline_robot, "ROBOT_AWAKE_TIMEOUT_SEC", 30.0),
        ]
        for patch in patches:
            patch.start()
        try:
            offline_robot.main([])
        except StopLoop:
            pass
        finally:
            for patch in reversed(patches):
                patch.stop()
        self.assertEqual(llm_calls, ["what is 2 + 2?", "plus 1?"])


if __name__ == "__main__":
    unittest.main()
