import logging
import os
import tempfile
import unittest
from logging.handlers import RotatingFileHandler
from pathlib import Path
from unittest.mock import patch

from sparky.cli import parse_args
from sparky.llm.backends.factory import initialize_llm
from sparky.logging_setup import setup_logging

TEST_LOGGER = logging.getLogger("sparky.test_logging")


def close_owned_handlers():
    root = logging.getLogger()
    for handler in list(root.handlers):
        if getattr(handler, "_sparky_owned", False):
            root.removeHandler(handler)
            handler.close()


class LoggingSetupTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.dir = Path(temporary.name)
        self.log_file = self.dir / "logs" / "sparky.log"
        self.addCleanup(close_owned_handlers)

    def read_log(self, path=None):
        # Handlers flush per record, so the content is readable immediately.
        return (path or self.log_file).read_text(encoding="utf-8")

    def test_creates_file_and_writes_record(self):
        path = setup_logging(env={}, log_file=str(self.log_file))
        self.assertEqual(path, self.log_file)
        self.assertTrue(self.log_file.is_file())

        TEST_LOGGER.info("hello from test")

        content = self.read_log()
        self.assertIn("hello from test", content)
        self.assertIn("INFO", content)
        self.assertIn("sparky.test_logging", content)

    def test_default_info_excludes_debug_transcript(self):
        setup_logging(env={}, log_file=str(self.log_file))
        TEST_LOGGER.debug("You said: a private phrase")
        TEST_LOGGER.info("operational line")
        content = self.read_log()
        self.assertNotIn("a private phrase", content)
        self.assertIn("operational line", content)

    def test_debug_level_includes_transcript(self):
        setup_logging(level="DEBUG", env={}, log_file=str(self.log_file))
        TEST_LOGGER.debug("You said: a private phrase")
        self.assertIn("a private phrase", self.read_log())

    def test_env_level_and_file(self):
        env = {"ROBOT_LOG_LEVEL": "ERROR", "ROBOT_LOG_FILE": str(self.log_file)}
        path = setup_logging(env=env)
        self.assertEqual(path, self.log_file)
        self.assertEqual(logging.getLogger().getEffectiveLevel(), logging.ERROR)

        TEST_LOGGER.info("hidden at error level")
        TEST_LOGGER.error("visible at error level")
        content = self.read_log()
        self.assertNotIn("hidden at error level", content)
        self.assertIn("visible at error level", content)

    def test_cli_arguments_win_over_env(self):
        cli_file = self.dir / "cli.log"
        env = {"ROBOT_LOG_LEVEL": "ERROR", "ROBOT_LOG_FILE": str(self.log_file)}
        path = setup_logging(level="DEBUG", log_file=str(cli_file), env=env)
        self.assertEqual(path, cli_file)
        self.assertEqual(logging.getLogger().getEffectiveLevel(), logging.DEBUG)

    def test_invalid_env_level_falls_back_to_info(self):
        setup_logging(env={"ROBOT_LOG_LEVEL": "bogus"}, log_file=str(self.log_file))
        self.assertEqual(logging.getLogger().getEffectiveLevel(), logging.INFO)

    def test_repeated_setup_does_not_duplicate_records(self):
        setup_logging(env={}, log_file=str(self.log_file))
        setup_logging(env={}, log_file=str(self.log_file))
        TEST_LOGGER.info("exactly once")
        self.assertEqual(self.read_log().count("exactly once"), 1)

    def test_rotation_handler_configuration(self):
        setup_logging(env={}, log_file=str(self.log_file), max_bytes=1234, backup_count=2)
        handlers = [
            handler
            for handler in logging.getLogger().handlers
            if isinstance(handler, RotatingFileHandler)
        ]
        self.assertEqual(len(handlers), 1)
        self.assertEqual(handlers[0].maxBytes, 1234)
        self.assertEqual(handlers[0].backupCount, 2)

    def test_cli_flags_are_wired(self):
        args = parse_args([])
        self.assertIsNone(args.log_level)
        self.assertIsNone(args.log_file)

        args = parse_args(["--log-level", "DEBUG", "--log-file", "x/y.log"])
        self.assertEqual(args.log_level, "DEBUG")
        self.assertEqual(args.log_file, "x/y.log")

    def test_llm_startup_line_never_contains_secret(self):
        setup_logging(env={}, log_file=str(self.log_file))
        args = parse_args(["--remote-model", "model-a"])
        env = {
            "ROBOT_REMOTE_MODEL": "model-a",
            "ROBOT_REMOTE_API_KEY": "super-secret",
        }
        with patch.dict(os.environ, env, clear=False):
            initialize_llm(args, wait=False)

        content = self.read_log()
        self.assertIn("Using LLM server", content)
        self.assertIn("model-a", content)
        self.assertNotIn("super-secret", content)


if __name__ == "__main__":
    unittest.main()
