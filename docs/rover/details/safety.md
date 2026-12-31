# Rover: safety rules

These rules hold for the rover with an arm and the pod on it. Those about the arm were written for the SO-ARM101, and must be calculated again for another one.

- Speed cap in firmware, not only in Nav2.
- `/cmd_vel` timeout stop.
- One button on the rover cuts the wheels and the arm through two relays ([stop button](stop-button.md)).
- Tilt cutoff: if the IMU shows > 30° for 0.5 s, stop.
- Low battery: stop at 10.2 V, in software; the pack's own cut-off is the last limit ([rover power](power.md)).
- **Coming back after a stop (rule):** releasing the button, or power coming back in any way, moves nothing. This holds for the rover, the arm and the pod.
  - The ESP32 starts in the state "stopped", with all PWM outputs at zero. It enters the same state whenever the motor
    voltage goes away, the USB link is lost, or commands stop arriving.
  - The arm's software starts with the servos' torque off. Before switching it on, it reads where each joint is and
    makes that the target. If a joint cannot be read, torque stays off.
  - Commands from before the stop are thrown away. The robot leaves "stopped" only after a person clears it in
    the program **and** a new command arrives. The model may not clear it by itself.
  - Test with the wheels lifted and the arm resting on the table: hold a drive command, press the button,
    release it. Nothing may move. VERIFY on our servos that they stay limp when their power returns, also while the program still sends positions.
- **Driving with the arm (rule):** drive only with the arm parked, or with anything it holds kept close to the body.
  - **Exception:** slow driving with the arm stretched forward, only while it is working: at most **0.15 m/s** and
    **1 m/s²** when starting or braking, on a flat floor. VERIFY on the real robot. On paper the rover tips forward at
    0.35 g with 250 g held far out, and when it hits a fixed edge at about 0.4 m/s.
  - Do not lift and drive at the same time: the battery's voltage may dip too far ([rover power](power.md)).
  - Parked, it tips at 0.71 g when braking and 0.88 g sideways, and its most loaded servo holds 3.7 of its rated 10 kg·cm
    while braking at 0.35 g. All of this uses estimated masses.
- **Reversing (rule):** nothing sees behind the robot. The Wi-Fi mast sticks out 26 behind the plates and the guards of the e-stop 29,
  so turn to face the way before driving. Only backing away from the dock is allowed: straight, slowly, and with the space behind checked first.
- **Places the moving arm can hit (rule):** the Wi-Fi mast, the charge jack, the power switch and the e-stop. The program must keep the
  arm away from all of them, and from the display. This is a software limit, so nobody reaches in while the arm has power.
- **Charging on the rover (rule):** park the arm, press the button, then plug in. **The button stays pressed until both plugs are out again.** The front sockets are inside the arm's reach. The button
  cuts wheels and arm, but not the charging, the Pi or the display: the robot can still talk.
  - **Second barrier, in software:** arm and wheels stay locked when the pod's gauge shows charging, or when its current jumps by more than 1 A towards charging within 2 s. Only a person clears the lock,
    after both plugs are out. A busy pod can hide the charging, so the button comes first. Not programmed yet.
  - **The lead from the front to the pod stays in,** also while the arm works, as long as no charger is connected.
- **Charging the pod on a table:** the arm may work meanwhile, if the pod stands out of its reach ([arm body](../../arm/body.md)).
- Announce low battery out loud before docking; silence looks like failure.
