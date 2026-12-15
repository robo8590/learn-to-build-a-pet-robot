"""Sparky application entry point and orchestration loop.

Capabilities live under the ``sparky`` package:

- ``sparky.asr``    microphone capture and Whisper transcription
- ``sparky.tts``    text cleanup, Piper voice, robot effects, playback
- ``sparky.llm``    HTTP text and vision inference
- ``sparky.vision`` camera capture and vision turns
- ``sparky.config`` paths, model registry, and runtime settings
"""

import logging
import os
import time

from sparky.asr.microphone import (
    REC_INPUT_GAIN,
    REC_MAX_DURATION_SEC,
    REC_MAX_WAIT_SEC,
    REC_SILENCE_DURATION,
    REC_SILENCE_THRESHOLD,
    record_audio,
)
from sparky.asr.whisper import initialize_whisper, transcribe_audio
from sparky.cli import parse_args, print_models_table
from sparky.commands import (
    is_exit_command,
    is_sleep_command,
    parse_look_command,
    parse_wakeword,
)
from sparky.config.runtime import ConfigError, UNAVAILABLE_MODEL
from sparky.config.settings import ROBOT_AWAKE_TIMEOUT_SEC
from sparky.display.face import FaceDisplay
from sparky.llm.backends.factory import initialize_llm
from sparky.llm.conversation import Conversation
from sparky.llm.text_llm import stream_response
from sparky.logging_setup import setup_logging
from sparky.tts.speaker import speak
from sparky.vision import check as vision_check
from sparky.vision import turn as vision_turn

logger = logging.getLogger("sparky.main")


def main(argv=None):
    args = parse_args(argv)

    if args.list_models:
        print_models_table()
        return

    # Configure logging before anything that can fail, so startup errors land
    # in the log file as well as the console (essential in the background).
    log_path = setup_logging(args.log_level, args.log_file)
    logger.info(
        "Starting Sparky Robot (log file: %s, level: %s)",
        log_path,
        logging.getLevelName(logging.getLogger().getEffectiveLevel()),
    )

    if args.check_vision:
        try:
            code = vision_check.check_vision(args)
        except ConfigError as exc:
            logger.error("Configuration error: %s", exc)
            raise SystemExit(f"Configuration error: {exc}") from exc
        raise SystemExit(code)

    # Start without waiting for the server: local ASR/TTS/wakeword and time and
    # weather questions keep working when it is down. If it comes up later,
    # restart Sparky so the model can be auto-detected for full answers.
    try:
        llm, vision_enabled = initialize_llm(
            args, wait=False, fallback_model=UNAVAILABLE_MODEL
        )
    except ConfigError as exc:
        logger.error("Configuration error: %s", exc)
        raise SystemExit(f"Configuration error: {exc}") from exc

    # One-shot vision mode: no microphone, Whisper, or greeting needed.
    if args.look is not None:
        vision_turn.run_vision_once(llm, vision_enabled, args.look)
        return

    whisper_model = initialize_whisper()

    # Face display thread (no-op headless). Shows conversation state and
    # the sentence being spoken; never blocks the voice loop.
    # ROBOT_DISPLAY=0 disables it.
    face = FaceDisplay()
    if os.environ.get("ROBOT_DISPLAY", "1") != "0":
        face.start()
    face.show("waking", "Waking up...")

    # Make the effective recorder tuning visible: a stale shell export must
    # never silently override what the run script configured.
    logger.info(
        "Recorder config: silence_threshold=%.4g silence_duration=%.3gs "
        "input_gain=%.3g max_wait=%.3gs max_duration=%.3gs (left channel only)",
        REC_SILENCE_THRESHOLD,
        REC_SILENCE_DURATION,
        REC_INPUT_GAIN,
        REC_MAX_WAIT_SEC,
        REC_MAX_DURATION_SEC,
    )

    # Sparky starts asleep and only wakes on the "Hey Sparky" wake phrase.
    awake = False
    last_active = time.monotonic()

    # Friendly greeting
    face.show("speaking", "Hello! I am Sparky, your offline robot assistant.")
    speak(
        "Hello! I am Sparky, your offline robot assistant. "
        "Say Hey Sparky when you would like to talk!"
    )
    face.show("idle", "Say Hey Sparky to talk.")

    # One in-memory conversation for the whole session; nothing is persisted.
    conversation = Conversation()

    try:
        while True:
            # Awake sessions end after ROBOT_AWAKE_TIMEOUT_SEC without a completed
            # turn. Checked here (record_audio returns at least every few seconds
            # when there is no speech) so silence puts Sparky back to sleep.
            if awake and time.monotonic() - last_active > ROBOT_AWAKE_TIMEOUT_SEC:
                awake = False
                logger.info("Awake timeout; going to sleep. Say Hey Sparky to wake me.")

            face.show("listening" if awake else "idle",
                      "I'm listening..." if awake else "Say Hey Sparky to talk.")
            audio = record_audio()
            if audio is None:
                continue

            user_speech = transcribe_audio(whisper_model, audio)
            if not user_speech:
                continue

            # Wakeword gate: while asleep only an utterance starting with the
            # wake phrase is accepted (any request after it rides along in the
            # same turn); while awake the prefix is optional and stripped.
            # Ignored speech never reaches the LLM or conversation memory.
            remainder = parse_wakeword(user_speech)
            if not awake and remainder is None:
                logger.info("No wakeword detected; ignoring utterance.")
                continue
            if remainder == "":
                # Wake phrase alone: acknowledge, then listen for the request.
                awake = True
                face.show("happy", "Hi! How can I help?")
                speak("Hi! How can I help?")
                last_active = time.monotonic()
                continue
            if remainder is not None:
                if not awake:
                    logger.info("Wakeword detected; I'm awake.")
                awake = True
                user_speech = remainder

            # "look and <task>" vision trigger: take a photo and ask the LLM.
            # Check this BEFORE exit/sleep phrases so "look and read this exit
            # sign" runs vision instead of quitting or sleeping.
            look_task = parse_look_command(user_speech)
            if look_task is not None:
                face.show("thinking", "Let me look...")
                vision_turn.run_vision_once(llm, vision_enabled, look_task, conversation)
                face.show("listening", "I'm listening...")
                last_active = time.monotonic()
                continue

            # Bye/stop/sleep end the awake session (the process stays up
            # listening for the wake phrase); exit/quit still quit it.
            if is_sleep_command(user_speech):
                face.show("idle", "Going to sleep. Say Hey Sparky when you need me.")
                speak("Okay, going to sleep. Say Hey Sparky when you need me.")
                awake = False
                continue

            # Check for exit commands (whole-utterance match).
            if is_exit_command(user_speech):
                face.show("happy", "Goodbye! Have a wonderful day!")
                speak("Goodbye! Have a wonderful day!")
                break

            # Stream the reply and speak each sentence as it completes.
            server_down = getattr(getattr(llm, "config", None), "model", None) == UNAVAILABLE_MODEL
            face.show("waking" if server_down else "thinking", "Let me think...")
            for sentence in stream_response(llm, user_speech, conversation):
                face.show("speaking", sentence)
                speak(sentence)
            face.show("listening", "I'm listening...")
            last_active = time.monotonic()

    finally:
        face.stop()


if __name__ == "__main__":
    main()
