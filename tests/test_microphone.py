import unittest
from unittest import mock

import numpy as np

import sparky.asr.microphone as mic

BLOCK = 1600  # 100ms at 16kHz, matching REC_BLOCK_SEC


class _FakeStream:
    """Feeds predetermined (left, right) RMS levels to the callback on entry."""

    def __init__(self, callback, levels):
        self._callback = callback
        self._levels = levels

    def __enter__(self):
        for left, right in self._levels:
            frame = np.empty((BLOCK, 2), dtype=np.float32)
            frame[:, 0] = left
            frame[:, 1] = right
            self._callback(frame, BLOCK, None, None)
        return self

    def __exit__(self, *exc):
        return False


def _record(levels):
    def fake_input_stream(*args, **kwargs):
        return _FakeStream(kwargs["callback"], levels)

    patches = [
        mock.patch.object(mic.sd, "InputStream", side_effect=fake_input_stream),
        mock.patch.object(mic, "REC_SILENCE_THRESHOLD", 0.012),
        mock.patch.object(mic, "REC_SILENCE_DURATION", 1.0),
        mock.patch.object(mic, "REC_INPUT_GAIN", 8.0),
        mock.patch.object(mic, "REC_MAX_WAIT_SEC", 2.0),
        mock.patch.object(mic, "REC_MAX_DURATION_SEC", 15.0),
    ]
    for patch in patches:
        patch.start()
    try:
        return mic.record_audio()
    finally:
        for patch in reversed(patches):
            patch.stop()


class RecordAudioTests(unittest.TestCase):
    def test_right_channel_impulses_do_not_trigger_recording(self):
        # Left channel near-silent (0.001 * gain 8 = 0.008 < 0.012 threshold),
        # right channel full-scale impulses: must never onset.
        levels = [(0.001, -1.0)] * 40
        self.assertIsNone(_record(levels))

    def test_speech_on_left_ends_on_silence_and_trims_tail(self):
        # 20 ambient blocks, 10 speech blocks (0.01 * 8 = 0.08 RMS), then
        # 15 trailing ambient blocks. Right channel is impulse garbage throughout.
        levels = [(0.001, -1.0)] * 20 + [(0.01, -1.0)] * 10 + [(0.001, -1.0)] * 15
        audio = _record(levels)
        self.assertIsNotNone(audio)
        # 5 pre-roll blocks + 10 speech blocks + 0.3s (3-block) tail.
        self.assertEqual(len(audio), (5 + 10 + 3) * BLOCK)
        # Returned audio is the gained left channel, clipped to [-1, 1].
        self.assertAlmostEqual(float(audio[0]), 0.008, places=5)

    def test_continuous_speech_hits_duration_cap(self):
        levels = [(0.01, -1.0)] * 200
        audio = _record(levels)
        self.assertIsNotNone(audio)
        self.assertGreaterEqual(len(audio), 150 * BLOCK)


if __name__ == "__main__":
    unittest.main()
