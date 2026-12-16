# Lab 2 — Time Gradient Clock

**Jaclyn Pham**

I wrote all of the code. I did not have a Raspberry Pi for this lab, so it ran on my teammate Vasudha's Pi. I SSH'd in and used her board and MiniPiTFT. She did not write any of the code.

[Watch the gradient lamp](lab2-gradientlamp.MOV)

The MiniPiTFT is a lamp for the time of day. The hour picks a pair of colors. Every ten minutes the screen fades from the first color to the second, then starts that fade again. The phase name and the clock time stay on top of the color.

The script is [`time_gradient_clock.py`](time_gradient_clock.py). The clip above is the clock running.

## The clock

| Hour | Phase | Fade | Text |
| :--- | :--- | :--- | :--- |
| 6:00–11:59 | Morning | `#FFD200` gold to `#F7971E` orange | Black, so it stays readable on the light colors |
| 12:00–17:59 | Afternoon | `#B0E0E6` pale blue to `#007BFF` blue | White |
| 18:00–5:59 | Evening | `#E1BEE7` lilac to `#6A1B92` purple | White |

The fade is tied to the real clock. At 17:00 the phase is Afternoon, so 17:00–17:10 runs pale blue into blue. 17:10–17:20 runs that same fade again. The hour does not move the fade. Only the minutes and seconds inside the current ten-minute window do.

```python
elapsed = (local.tm_min % 10) * 60 + local.tm_sec
pos = elapsed / 600.0
```

`pos` is 0 at `:00`, `:10`, `:20`, and so on. It is 1 at the end of that ten minutes. The screen color is the blend of the phase's two colors at `pos`.

The display is the Adafruit MiniPiTFT, an ST7789, 135 by 240, turned to landscape. Chip select is GPIO 5, data/command is GPIO 25, and the backlight is GPIO 22, turned on. The drawing setup matches `screen_test.py` and `screen_boot_script.py`.

## Answers

**Who worked on this.** Jaclyn Pham wrote all of the code, including `screen_clock.py` and `time_gradient_clock.py`. Vasudha lent her Raspberry Pi. I SSH'd into hers and ran my scripts there. The screen in the video is her MiniPiTFT. She did not write code for this lab.

**Command-line clock.** `cli_clock.py` prints the date and time once a second, in the form `02/24/2021 11:20:49`, and redraws on the same terminal line. Both screen clocks use the same `time.strftime` idea.

**The display.** The MiniPiTFT sits on the Pi's 40-pin header. It talks to the Pi over SPI. The two buttons on the left are GPIO 23 and GPIO 24. GPIO 22 is the backlight. Before a clock script runs, the boot screen has to be stopped, or it and the clock both try to use the display:

```bash
sudo systemctl stop piscreen.service --now
```

`screen_test.py` is the color check. Type a color name and press either button. The screen fills with that color. Start the boot screen again with `sudo systemctl start piscreen.service --now` when the test is done. That boot script is what shows the Pi's IP and MAC address. A photo of that boot screen is not in this folder. The video at the top is the display running the finished clock.

**Barebones screen clock.** `screen_clock.py` fills the loop the lab left empty. Once a second it clears the screen to black and draws the date and time in white, using the format from `cli_clock.py` and the text drawing from `stats.py`.

**The idea, before the color clock.** A normal clock face tells you the hour and nothing about the feel of that hour. This one uses the screen as sky. Morning is warm. Afternoon is blue. Evening is purple. You can still read `HH:MM:SS` and the phase name. The color is the part you notice first.

In interaction terms: a person looks at the MiniPiTFT. The Pi's clock is the only input. The output is one full-screen color plus two lines of text. There is no button to press while the clock is running. The hour selects the palette. The minute inside the current ten-minute block selects how far the fade has gone.

Classmate names from the Part E feedback exchange are not saved in this folder.

**The finished clock.** The first screen clock was white type on black. The gradient lamp is the version after that. The ten-minute repeat is there so the fade is visible in a short demo. Waiting for a real morning-to-evening blend would take hours. The phase still follows the real hour, so 5:00 p.m. is still Afternoon.

Code: [`time_gradient_clock.py`](time_gradient_clock.py)

Video: [lab2-gradientlamp.MOV](lab2-gradientlamp.MOV)

Run it on Vasudha's Pi. SSH in first, then from this folder, with the Lab 2 packages installed and the boot screen stopped:

```bash
ssh pi@<Vasudha's Pi IP address>
python time_gradient_clock.py
```

Ctrl+C stops it. The screen updates about four times a second.

<details>
<summary>Lab instructions</summary>

### Prep

1. Update the fork with [pull_updates/README.md](pull_updates/README.md).
2. Check the kit against [partslist.md](partslist.md).
3. Burn the Pi image using [prep.md](prep.md). The MiniPiTFT goes on the header before lab. The hole in the screen lines up with the hole in the Pi.

### Part A. Connect

```bash
ssh pi@<your Pi's IP address>
python -m venv venv
source venv/bin/activate
```

Set the git name and email. GitHub no longer accepts an account password from the terminal. Create a personal access token and use that as the password for `git clone` and `git push`.

### Part B. Command-line clock

```bash
git clone https://github.com/<YOURGITID>/Interactive-Lab-Hub.git
cd Interactive-Lab-Hub/Lab\ 2/
pip install -r requirements.txt
python cli_clock.py
```

Ctrl+C exits. The terminal should show the date and time.

### Part C. Display

Pin roles are on [pinout.xyz](https://pinout.xyz/). Stop the boot screen before any other display script:

```bash
sudo systemctl stop piscreen.service --now
python screen_test.py
```

Type a color, then press a button on the MiniPiTFT. `screen_boot_script.py` shows how text is drawn. `image.py` shows how an image is drawn. Start the boot screen again with `sudo systemctl start piscreen.service --now`.

### Part D. Barebones clock

Fill the loop at the bottom of `screen_clock.py`, using `cli_clock.py` and `stats.py`. Edit on the Pi with `nano`, with Thonny (`sudo apt install thonny`), or with VS Code remote.

### Part E. A clock of your own

Look at other timekeeping devices, or at other units of time. Keep it off a plain digital or analog face. Sketch the idea, including who looks, what they see, and what the Pi reads.

### Part 2

Pick one piece of the idea and make it run. Put the code in this folder. Film it. Then refine that into the clock you actually want, with code and a second video. Push from the Pi:

```bash
git add .
git commit -m "your message"
git push
```

Use the personal access token as the password.

</details>
