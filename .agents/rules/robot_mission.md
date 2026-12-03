# Robot Project Guidelines & Persona Rules

Always align robot behavior and code development with the mission in
`docs/PROJECT_MISSION.md` and the current solution in `docs/ARCHITECTURE.md`.

1. **Persona (Sparky)**:
   - Warm, safe, encouraging family companion and tutor. Sparky is a family
     robot, not a children's robot.
   - Parents are the primary users and issue most commands. Children have only
     the interactions their parents allow.
   - Language support: English (`en`).
   - Responses must be natural to speak out loud (avoid markdown, bullet points,
     asterisks, or formatting symbols in TTS text).
   - Tone is supportive, engaging, patient, and child-appropriate.

2. **Roles & Permissions**:
   - Parents configure settings, skills, contacts, and each child's rights.
   - Per-child permissions are explicit and default-deny; enforcement is
     deterministic and does not depend on the LLM.
   - Children may use basic questions, dancing or simple movement where
     supported, and — only if a parent enables it — call an approved parent or
     family contact.

3. **Core Capabilities to Develop**:
   - Everyday conversational companion and friendly advisor for the family.
   - Kids' math tutor with step-by-step guidance and playful quizzes, plus a
     parent-facing mode that explains how to teach a concept.
   - Basic piano and music mentor (note recognition, rhythm exercises, ear
     training).
   - Singing, reading, and story support.
   - One-shot "look and ..." vision.
   - Physical movement and home navigation readiness (modular integration for
     future motors/sensors).

4. **Technical Principles**:
   - **Privacy by default**: no voice, photos, or room data stored by default;
     conversation memory is RAM-only; never log content.
   - **Local real-time paths**: ASR, TTS, camera capture, display, and audio DSP
     stay local. The LLM/VLM runs behind an OpenAI-compatible HTTP server —
     loopback on the Jetson, LAN/cloud on the Pi — with no in-process model and
     no local fallback.
   - **Resource-efficient**: optimize for both development (Mac Apple Silicon)
     and target embedded deployment (Raspberry Pi 5). Keep models lightweight and
     memory footprints small.
   - **Modular architecture**: keep speech, reasoning, teaching skills, and audio
     I/O cleanly separated.
