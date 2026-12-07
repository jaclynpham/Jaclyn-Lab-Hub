import pi_servo_hat
import time

# Four servos on the SparkFun Servo pHAT, channels 0, 1, 2, and 3.
# Sweep the full 0-180 range both ways. Pulse 700-2300 µs matches the
# FS5106B datasheet maximum. Take the horns off for the first run.
# If a servo buzzes at either end, stop the script.
# Plug a USB-C cable into the Servo pHAT. That jack powers the servos.

SERVO_MIN = 0
SERVO_MAX = 180
SERVO_CENTER = 90
SERVO_SWING = 180
SERVO_CHANNELS = [0, 1, 2, 3]

servo = pi_servo_hat.PiServoHat()
servo.restart()
servo.set_pulse_time(0.7, 2.3)

print(
    f"Sweeping servos on channels {SERVO_CHANNELS} "
    f"from {SERVO_MIN} to {SERVO_MAX} degrees (max both ways)..."
)


def move_all(angle):
    for channel in SERVO_CHANNELS:
        servo.move_servo_position(channel, angle, swing=SERVO_SWING)


try:
    while True:
        for angle in range(SERVO_MIN, SERVO_MAX + 1, 1):
            move_all(angle)
            print(f"Angle: {angle}")
            time.sleep(0.01)
        for angle in range(SERVO_MAX, SERVO_MIN - 1, -1):
            move_all(angle)
            print(f"Angle: {angle}")
            time.sleep(0.01)
except KeyboardInterrupt:
    print("\nTest stopped.")
    move_all(SERVO_CENTER)
