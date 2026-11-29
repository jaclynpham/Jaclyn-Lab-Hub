import pi_servo_hat
import time

# Power HD HD-1711MG on the SparkFun Servo pHAT.
# Datasheet operating travel is 1000-2000 us, about 90 degrees around
# the 1500 us neutral. With the pulse set below, angle 0 is 1.0 ms,
# 45 is 1.5 ms, and 90 is 2.0 ms. The wider 800-2200 us range reaches
# about 145 degrees and can run into the mechanical stop, so this
# test stays inside 0-90. Take the horn off for the first run.
# Plug a USB-C cable into the Servo pHAT. That jack powers the servo.

SERVO_MIN = 0
SERVO_MAX = 90
SERVO_CENTER = 45
SERVO_CH = 0  # Channel 0 by default

servo = pi_servo_hat.PiServoHat()
servo.restart()
servo.set_pulse_time(1.0, 2.0)

print(
    f"Sweeping HD-1711MG on channel {SERVO_CH} "
    f"from {SERVO_MIN} to {SERVO_MAX} degrees (1000-2000 us)..."
)

try:
    while True:
        for angle in range(SERVO_MIN, SERVO_MAX + 1):
            servo.move_servo_position(SERVO_CH, angle)
            print(f"Angle: {angle}")
            time.sleep(0.02)
        for angle in range(SERVO_MAX, SERVO_MIN - 1, -1):
            servo.move_servo_position(SERVO_CH, angle)
            print(f"Angle: {angle}")
            time.sleep(0.02)
except KeyboardInterrupt:
    print("\nTest stopped.")
    servo.move_servo_position(SERVO_CH, SERVO_CENTER)
