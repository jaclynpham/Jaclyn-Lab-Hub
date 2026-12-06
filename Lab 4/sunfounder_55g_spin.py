import pi_servo_hat
import time

# SunFounder 55g servo on the SparkFun Servo pHAT.
# This script drives continuous 360 spin. A continuous-rotation 55g
# keeps turning while the pulse stays off center. A standard 180
# positional 55g will only travel end to end and then stop, so it
# cannot make a true full circle.
# Plug a USB-C cable into the Servo pHAT. That jack powers the servo.
# Take the horn off for the first run.

SERVO_CH = 0  # Channel 0 by default
# With swing 180: 0 spins one way, 90 stops, 180 spins the other way.
SPIN_ANGLE = 0
STOP_ANGLE = 90
SWING = 180

servo = pi_servo_hat.PiServoHat()
servo.restart()
servo.set_pulse_time(0.5, 2.5)

print(
    f"Spinning SunFounder 55g on channel {SERVO_CH} "
    f"at angle {SPIN_ANGLE} (continuous 360). Ctrl+C to stop."
)

try:
    while True:
        servo.move_servo_position(SERVO_CH, SPIN_ANGLE, swing=SWING)
        time.sleep(0.05)
except KeyboardInterrupt:
    print("\nTest stopped.")
    servo.move_servo_position(SERVO_CH, STOP_ANGLE, swing=SWING)
    time.sleep(0.3)
