import pi_servo_hat
import time

# Four micro servos on the SparkFun Servo pHAT.
# Same sweep as pi_servo_hat_test.py, on channels 0, 1, 2, and 3 together.
# For most 9g micro servos (like SG90, MS18, SER0048), safe range is 0-120 degrees.
# Plug a USB-C cable into the Servo pHAT. That jack powers the servos.

SERVO_MIN = 0
SERVO_MAX = 120
SERVO_CENTER = 60
SERVO_CHANNELS = [0, 1, 2, 3]

servo = pi_servo_hat.PiServoHat()
servo.restart()

print(
    f"Sweeping servos on channels {SERVO_CHANNELS} "
    f"from {SERVO_MIN} to {SERVO_MAX} degrees..."
)


def move_all(angle):
    for channel in SERVO_CHANNELS:
        servo.move_servo_position(channel, angle)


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
