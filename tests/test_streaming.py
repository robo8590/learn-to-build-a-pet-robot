import unittest
from unittest.mock import Mock, patch

from sparky.config.runtime import resolve_runtime_config
from sparky.llm import text_llm
from sparky.llm.backends.remote_http import RemoteHTTPProvider
from sparky.llm.conversation import Conversation
from sparky.llm.sentences import SentenceBuffer

CONFIG = resolve_runtime_config(None, {"ROBOT_REMOTE_MODEL": "model-a"})


class FakeResponse:
    def __init__(self, body, content_type="text/event-stream"):
        self.headers = {"Content-Type": content_type}
        self._body = body

    def read(self):
        return self._body

    def __iter__(self):
        return iter(self._body.splitlines(keepends=True))

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False


def _stream(body, content_type="text/event-stream"):
    with patch(
        "sparky.llm.backends.remote_http.urlopen",
        return_value=FakeResponse(body, content_type),
    ):
        return list(
            RemoteHTTPProvider(CONFIG).stream_chat(
                [{"role": "user", "content": "hi"}], max_tokens=10
            )
        )


class RemoteStreamingTests(unittest.TestCase):
    def test_sse_content_is_streamed_and_reasoning_is_ignored(self):
        body = (
            b'data: {"choices":[{"delta":{"reasoning_content":"thinking"}}]}\n\n'
            b": keep-alive\n\n"
            b'data: {"choices":[{"delta":{"content":"Hello"}}]}\n\n'
            b'data: {"choices":[{"delta":{"content":" caf\xc3\xa9"}}]}\n\n'
            b"data: [DONE]\n\n"
        )
        self.assertEqual(_stream(body), ["Hello", " café"])

    def test_malformed_events_are_skipped(self):
        body = (
            b"data: not-json\n\n"
            b'data: {"choices":[{"delta":{"content":"ok"}}]}\n\n'
            b"data: [DONE]\n\n"
        )
        self.assertEqual(_stream(body), ["ok"])

    def test_server_ignoring_stream_falls_back_to_json(self):
        body = (
            b'{"choices":[{"message":{"content":"Hello there"}}]}'
        )
        self.assertEqual(_stream(body, "application/json"), ["Hello there"])


class SentenceBufferTests(unittest.TestCase):
    def test_emits_complete_sentences_as_chunks_arrive(self):
        buffer = SentenceBuffer()
        self.assertEqual(buffer.feed("Hello"), [])
        self.assertEqual(buffer.feed(" there. How"), ["Hello there."])
        self.assertEqual(buffer.feed(" are you?"), [])
        self.assertEqual(buffer.flush(), "How are you?")

    def test_newlines_also_end_a_sentence(self):
        buffer = SentenceBuffer()
        self.assertEqual(buffer.feed("Step one\n"), ["Step one"])
        self.assertEqual(buffer.flush(), "")


class TextStreamingTests(unittest.TestCase):
    def setUp(self):
        # _messages now folds in weather context; keep tests offline.
        patcher = patch("sparky.llm.text_llm.weather_context", return_value="")
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_sentences_are_yielded_and_the_full_reply_is_remembered(self):
        llm = Mock()
        llm.stream_chat.return_value = ["Hello", " there. How", " are you?"]
        conversation = Conversation()

        sentences = list(text_llm.stream_response(llm, "hi", conversation))

        self.assertEqual(sentences, ["Hello there.", "How are you?"])
        self.assertEqual(conversation.turn_count, 1)
        self.assertEqual(
            conversation.messages()[-1]["content"], "Hello there. How are you?"
        )


class TimeContextMessagesTests(unittest.TestCase):
    def setUp(self):
        # _messages now folds in weather context; keep tests offline.
        patcher = patch("sparky.llm.text_llm.weather_context", return_value="")
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_without_conversation_folds_clock_into_the_single_system_message(self):
        messages = text_llm._messages("what day is it?", None)

        self.assertEqual(
            [message["role"] for message in messages], ["system", "user"]
        )
        self.assertTrue(messages[0]["content"].startswith(text_llm.SYSTEM_PROMPT))
        self.assertIn("current local date and time", messages[0]["content"])
        self.assertEqual(messages[1]["content"], "what day is it?")

    def test_with_conversation_keeps_one_system_message_and_history_order(self):
        conversation = Conversation()
        conversation.add_exchange("hi", "Hello!")

        messages = text_llm._messages("what day is it?", conversation)

        self.assertEqual(
            [message["role"] for message in messages],
            ["system", "user", "assistant", "user"],
        )
        self.assertIn("current local date and time", messages[0]["content"])
        self.assertEqual(messages[-1]["content"], "what day is it?")

    def test_weather_line_is_folded_into_the_single_system_message(self):
        line = "The current local weather in Hanoi is 28°C and partly cloudy."
        with patch("sparky.llm.text_llm.weather_context", return_value=line):
            messages = text_llm._messages("what should I do today?", None)

        self.assertEqual([m["role"] for m in messages], ["system", "user"])
        self.assertIn(line, messages[0]["content"])
        self.assertIn("current local date and time", messages[0]["content"])
        self.assertEqual(messages[1]["content"], "what should I do today?")


if __name__ == "__main__":
    unittest.main()
