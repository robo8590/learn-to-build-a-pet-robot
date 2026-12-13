"""Local wall-clock helpers for time-aware answers and prompts."""

from datetime import datetime


def local_now():
    """Return the current time in the device's local timezone."""
    return datetime.now().astimezone()


def spoken_time(now=None):
    """Return the local time as short text meant to be spoken aloud."""
    now = local_now() if now is None else now
    return now.strftime("%I:%M %p").lstrip("0")


def time_context(now=None):
    """Return a one-line description of the current date and time for prompts."""
    now = local_now() if now is None else now
    date = f"{now.strftime('%A, %B')} {now.day}, {now.year}"
    return f"The current local date and time is {date}, {spoken_time(now)}."
