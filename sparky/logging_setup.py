"""Central logging configuration for Sparky.

One call installs a console handler (stderr) and a rotating file handler on
the root logger, so every ``sparky`` module's ``logging.getLogger(__name__)``
goes to both. This is what makes logs viewable when the robot runs in the
background (``nohup ... &`` + ``tail -F logs/sparky.log``): handlers flush on
every record, unlike block-buffered ``print()`` to a redirected stdout.

Resolution follows the project-wide precedence **CLI → environment →
default**:

- level: ``level`` argument → ``ROBOT_LOG_LEVEL`` → ``INFO``
  (an unrecognized name falls back to ``INFO``)
- file:  ``log_file`` argument → ``ROBOT_LOG_FILE`` → ``logs/sparky.log``
  under the project root (see ``sparky.config.paths.LOG_FILE``)

Transcript content (``You said: …`` / ``Robot: …``) is logged at DEBUG only,
so it reaches the file only in an explicitly enabled debug session. Secrets,
prompts, and image/audio data are never logged at any level.
"""

from __future__ import annotations

import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Mapping, Optional

from sparky.config.paths import LOG_FILE

DEFAULT_MAX_BYTES = 1_000_000  # 1 MiB per file ...
DEFAULT_BACKUP_COUNT = 3       # ... times 3 backups ~= 4 MiB on disk, max

_FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
_DATEFMT = "%Y-%m-%d %H:%M:%S"
_OWNED = "_sparky_owned"  # marks handlers installed here, for idempotent re-setup


def _resolve_level(level, environ: Mapping[str, str]) -> int:
    raw = level if level is not None else environ.get("ROBOT_LOG_LEVEL")
    if isinstance(raw, int):
        return raw
    if raw is None or str(raw).strip() == "":
        return logging.INFO
    return logging.getLevelNamesMapping().get(str(raw).strip().upper(), logging.INFO)


def _resolve_path(log_file, environ: Mapping[str, str]) -> Path:
    raw = log_file if log_file is not None else environ.get("ROBOT_LOG_FILE")
    if raw is None or str(raw).strip() == "":
        raw = str(LOG_FILE)
    return Path(os.path.expanduser(str(raw)))


def _remove_owned_handlers(root: logging.Logger) -> None:
    for handler in list(root.handlers):
        if getattr(handler, _OWNED, False):
            root.removeHandler(handler)
            handler.close()


def setup_logging(
    level=None,
    log_file=None,
    *,
    env: Optional[Mapping[str, str]] = None,
    max_bytes: int = DEFAULT_MAX_BYTES,
    backup_count: int = DEFAULT_BACKUP_COUNT,
) -> Path:
    """Configure root logging to console + rotating file; return the log path.

    Safe to call more than once: handlers installed by an earlier call are
    removed and closed first, so records are never duplicated.
    """
    environ: Mapping[str, str] = os.environ if env is None else env
    resolved_level = _resolve_level(level, environ)
    path = _resolve_path(log_file, environ)
    path.parent.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(_FORMAT, datefmt=_DATEFMT)

    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(formatter)
    setattr(console, _OWNED, True)

    file_handler = RotatingFileHandler(
        path, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    setattr(file_handler, _OWNED, True)

    root = logging.getLogger()
    _remove_owned_handlers(root)
    root.setLevel(resolved_level)
    root.addHandler(console)
    root.addHandler(file_handler)
    return path
