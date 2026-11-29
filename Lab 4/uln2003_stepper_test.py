from time import sleep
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

# 8-step half-step sequence. 512 cycles * 8 steps = 4096 half-steps,
# about one turn of the geared output shaft.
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


def step_motor(steps, delay=0.0015, reverse=False):
    seq = half_step_seq[::-1] if reverse else half_step_seq
    for _ in range(steps):
        for pattern in seq:
            for pin, state in zip(pins, pattern):
                pin.value = state
            sleep(delay)


def release_motor():
    for pin in pins:
        pin.off()


try:
    print("Spinning clockwise 1 full turn...")
    step_motor(512, delay=0.0015, reverse=False)
    sleep(0.5)

    print("Spinning counter-clockwise 1 full turn...")
    step_motor(512, delay=0.0015, reverse=True)

finally:
    # Turn off all coils so the motor does not stay powered while idle.
    release_motor()
    print("Done.")
