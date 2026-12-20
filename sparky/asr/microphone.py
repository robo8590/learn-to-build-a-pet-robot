"""Microphone capture with energy-based voice activity detection."""

import collections
import logging
import threading
import time

import numpy as np
import sounddevice as sd

from sparky.config.settings import env_float

logger = logging.getLogger(__name__)

# ---- Dynamic microphone recording (energy-based voice activity) ----
# Recording runs until the user stops talking instead of a fixed timer:
#   1. Wait for speech onset (RMS louder than REC_SILENCE_THRESHOLD).
#   2. Record until trailing silence exceeds REC_SILENCE_DURATION.
#   3. Safety caps: give up after REC_MAX_WAIT_SEC without speech onset, or
#      after REC_MAX_DURATION_SEC of total recording.
# A short pre-roll buffer is kept so the first syllable is not clipped.
#
# Capture is stereo and only the LEFT channel is used: the standalone
# INMP441 module on this robot is wired as the left I2S channel (its L/R
# pin grounded), while the right slot of the googlevoicehat soundcard
# overlay carries full-scale impulse garbage that poisons both the RMS
# detector and Whisper when ALSA downmixes stereo to mono.
# REC_INPUT_GAIN compensates the INMP441's low digital level (-26 dBFS at
# 94 dB SPL); it is applied before RMS analysis and transcription.
REC_SAMPLE_RATE = 16000
REC_BLOCK_SEC = 0.1  # RMS analysis block size (100 ms)
REC_SILENCE_THRESHOLD = env_float("ROBOT_REC_SILENCE_THRESHOLD", 0.012)
REC_SILENCE_DURATION = env_float("ROBOT_REC_SILENCE_DURATION", 1.0)
REC_INPUT_GAIN = env_float("ROBOT_REC_GAIN", 1.0)
REC_PRE_ROLL_SEC = env_float("ROBOT_REC_PRE_ROLL_SEC", 0.5)
REC_MAX_WAIT_SEC = env_float("ROBOT_REC_MAX_WAIT_SEC", 6.0)
REC_MAX_DURATION_SEC = env_float("ROBOT_REC_MAX_DURATION_SEC", 15.0)
REC_MIN_DURATION_SEC = env_float("ROBOT_REC_MIN_DURATION_SEC", 0.5)
REC_TAIL_BLOCKS = 3  # keep 0.3s of audio after the last speech block
REC_STARTUP_SKIP_BLOCKS = 2  # drop first 200ms: stream-open transient click


def record_audio(sample_rate=REC_SAMPLE_RATE):
    """Dynamically record a user utterance (length driven by their speech).

    Uses an RMS energy detector over 100 ms blocks instead of a fixed timer:
    waits for speech onset (keeping a pre-roll buffer so the first syllable is
    not clipped), records while the user talks, and stops once trailing silence
    lasts long enough to mark the end of the utterance.

    Returns the recorded audio as a 1-D float32 array, or None when nothing
    usable was captured (silence, or speech too short to transcribe).
    """
    logger.info("Listening... Speak now")

    block_len = max(1, int(sample_rate * REC_BLOCK_SEC))
    pre_roll_blocks = max(1, int(REC_PRE_ROLL_SEC / REC_BLOCK_SEC))
    silence_limit = max(1, int(REC_SILENCE_DURATION / REC_BLOCK_SEC))
    max_wait_blocks = max(1, int(REC_MAX_WAIT_SEC / REC_BLOCK_SEC))
    max_blocks = max(1, int(REC_MAX_DURATION_SEC / REC_BLOCK_SEC))
    min_blocks = max(1, int(REC_MIN_DURATION_SEC / REC_BLOCK_SEC))

    lock = threading.Lock()
    state = {
        "started": False,       # speech onset detected?
        "elapsed_blocks": 0,    # blocks recorded before any speech
        "silence_blocks": 0,    # consecutive trailing silence blocks
        "total_blocks": 0,      # blocks recorded since speech onset
        "speech_blocks": 0,     # blocks that actually contained voice
        "last_speech_idx": None,  # index into collected of the last speech block
        "blocks_seen": 0,       # callbacks since stream open (startup skip)
    }
    pre_roll = collections.deque(maxlen=pre_roll_blocks)
    collected = []

    def _callback(indata, frames, time_info, status):
        # Left channel only (see module comment); gain before RMS/Whisper.
        block = indata[:, 0].copy() * REC_INPUT_GAIN
        rms = float(np.sqrt(np.mean(block * block)))
        with lock:
            state["blocks_seen"] += 1
            if state["blocks_seen"] <= REC_STARTUP_SKIP_BLOCKS:
                return
            if state["started"]:
                collected.append(block)
                state["total_blocks"] += 1
                if rms >= REC_SILENCE_THRESHOLD:
                    state["silence_blocks"] = 0
                    state["speech_blocks"] += 1
                    state["last_speech_idx"] = len(collected) - 1
                else:
                    state["silence_blocks"] += 1
            elif rms >= REC_SILENCE_THRESHOLD:
                # Speech onset: flush the pre-roll so the first syllable survives
                state["started"] = True
                collected.extend(pre_roll)
                collected.append(block)
                state["total_blocks"] = len(pre_roll) + 1
                state["speech_blocks"] = 1
                state["last_speech_idx"] = len(collected) - 1
                pre_roll.clear()
            else:
                pre_roll.append(block)
                state["elapsed_blocks"] += 1

    end_reason = "deadline"
    try:
        with sd.InputStream(
            samplerate=sample_rate,
            channels=2,  # stereo in, left channel only (see module comment)
            dtype="float32",
            blocksize=block_len,
            callback=_callback,
        ):
            # Hard wall-clock cap: max wait for onset + max recording length,
            # so a stalled audio device can never hang the loop forever.
            deadline = time.time() + REC_MAX_WAIT_SEC + REC_MAX_DURATION_SEC
            while True:
                time.sleep(REC_BLOCK_SEC)
                with lock:
                    started = state["started"]
                    elapsed = state["elapsed_blocks"]
                    silence = state["silence_blocks"]
                    total = state["total_blocks"]
                if not started and elapsed >= max_wait_blocks:
                    logger.debug("No speech detected")
                    return None
                if started and silence >= silence_limit:
                    end_reason = "silence"
                    break
                if started and total >= max_blocks:
                    end_reason = "max_duration"
                    break
                if time.time() > deadline:
                    break
    except Exception:
        logger.exception("Audio Recording Error")
        return None

    with lock:
        audio_blocks = list(collected)
        # Trim trailing silence beyond a short tail after the last speech
        # block so Whisper does not process seconds of padding.
        if state["last_speech_idx"] is not None:
            audio_blocks = audio_blocks[: state["last_speech_idx"] + 1 + REC_TAIL_BLOCKS]
        # Require real voice content (not just pre-roll silence) plus a minimum
        # captured length, so single-block noise blips are discarded.
        usable = (
            state["started"]
            and state["speech_blocks"] >= 2
            and len(audio_blocks) >= min_blocks
        )

    if end_reason == "max_duration":
        logger.warning(
            "Recording hit the %.0fs cap without trailing silence; "
            "check mic placement/gain (threshold=%.4g, gain=%.3g)",
            REC_MAX_DURATION_SEC,
            REC_SILENCE_THRESHOLD,
            REC_INPUT_GAIN,
        )
    if not usable:
        logger.debug("Speech too short to process")
        return None
    logger.debug(
        "Recording ended (%s): %.1fs audio",
        end_reason,
        len(audio_blocks) * REC_BLOCK_SEC,
    )
    return np.clip(np.concatenate(audio_blocks), -1.0, 1.0)
