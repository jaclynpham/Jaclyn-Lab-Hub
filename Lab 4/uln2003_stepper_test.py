import select
import sys
import termios
import tty
from time import monotonic, sleep

from gpiozero import OutputDevice

# 28BYJ-48 stepper on a ULN2003AN, driven from a Raspberry Pi 5.
# ULN2003 IN1 -> physical pin 11, GPIO 17
# ULN2003 IN2 -> physical pin 12, GPIO 18
# ULN2003 IN3 -> physical pin 13, GPIO 27
# ULN2003 IN4 -> physical pin 15, GPIO 22
# ULN2003 + to physical pin 2 (5 V), ULN2003 - to physical pin 14 (ground).

in1 = OutputDevice(17)
in2 = OutputDevice(18)
in3 = OutputDevice(27)
in4 = OutputDevice(22)

pins = [in1, in2, in3, in4]

# 8-step half-step sequence. One step of this list is one half-step.
half_step_seq = [
    [1, 0, 0, 0],
    [1, 1, 0, 0],
    [0, 1, 0, 0],
    [0, 1, 1, 0],
    [0, 0, 1, 0],
    [0, 0, 1, 1],
    [0, 0, 0, 1],
    [1, 0, 0, 1],
]

# 28BYJ-48 at 5 V. The datasheet running limit is about 1000 half-steps
# per second, which is about 15 RPM at the output shaft (one turn in
# about 4 seconds). It stalls if it is asked to start that fast, so each
# press begins at the pull-in rate and ramps to the limit.
START_DELAY = 0.0017
MIN_DELAY = 0.001
# Steps taken between key checks, so polling does not slow the motor.
BURST = 8
# Hold F or B to keep turning. Stop shortly after the key is released.
RELEASE_AFTER = 0.4


def apply_pattern(pattern):
    for pin, state in zip(pins, pattern):
        pin.value = 1 if state else 0


def release_motor():
    for pin in pins:
        pin.off()


def read_keys():
    keys = []
    while select.select([sys.stdin], [], [], 0)[0]:
        keys.append(sys.stdin.read(1))
    return keys


def main():
    print("Hold F to turn forward, B to turn backward.")
    print("Release the key and the motor stops. Q quits.")
    step_index = 0
    direction = 0
    last_key_at = 0.0
    released = True
    announced = 0
    delay = START_DELAY

    while True:
        now = monotonic()
        for key in read_keys():
            if key in ("q", "Q", "\x03"):
                return
            if key in ("f", "F"):
                direction = 1
                last_key_at = now
            elif key in ("b", "B"):
                direction = -1
                last_key_at = now

        if direction and (now - last_key_at) > RELEASE_AFTER:
            direction = 0

        if direction != announced:
            if direction == 1:
                print("forward", flush=True)
            elif direction == -1:
                print("backward", flush=True)
            elif announced != 0:
                print("stopped", flush=True)
            announced = direction

        if direction == 0:
            if not released:
                release_motor()
                released = True
                delay = START_DELAY
            sleep(0.01)
            continue

        released = False
        for _ in range(BURST):
            step_index = (step_index + direction) % len(half_step_seq)
            apply_pattern(half_step_seq[step_index])
            sleep(delay)
        if delay > MIN_DELAY:
            delay = max(MIN_DELAY, delay - 0.0001)


if __name__ == "__main__":
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    tty.setcbreak(fd)
    try:
        main()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        release_motor()
        print("\nDone.")
