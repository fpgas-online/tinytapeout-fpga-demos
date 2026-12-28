## What it does

A VGA test pattern generator at the standard 640x480 @ 60 Hz mode, driving a
[Tiny VGA PMOD](https://github.com/mole99/tiny-vga) (two bits per colour channel plus the two
sync signals, all on `uo_out`).

The screen is split in half:

* **Top half** - eight 80-pixel-wide colour bars in the classic order: white, yellow, cyan,
  green, magenta, red, blue, black. Handy for checking that all six colour pins are wired up
  and that the monitor locks on.
* **Bottom half** - a two-bit gradient that scrolls sideways by one pixel pair every frame,
  with red rising, green falling and blue swapped, so the whole band cycles through colours.
  If it is moving, the pixel clock and the frame counter are both alive.

Timing comes from `hvsync_generator.v`, the same module (and the same interface) used by the
Tiny Tapeout [VGA Playground](https://tinytapeout.github.io/vga-playground/): 800 clocks per
line (640 visible + 16 front porch + 96 sync + 48 back porch) and 525 lines per frame
(480 visible + 10 + 2 + 33), with both sync pulses active low. Colour outputs are blanked to
black outside the visible area, as VGA requires.

## How to test

Select this demo on the board page at <https://tinytapeout.fpgas.online/>, plug a Tiny VGA
PMOD into the output header, connect a monitor, and release reset. The project clock must be
25.175 MHz (that is what `clock_hz` requests).
The site's camera shows the board only, and no VGA screen, so the picture cannot be seen on
the site ([board page](https://github.com/fpgas-online/fpgas.online-site/blob/main/ttsite/src/ttsite/templates/ttsite/board.html#L66)): it needs a monitor at the board.

1. Check the monitor reports a 640x480 60 Hz mode.
2. Check that the top half shows eight equal bars, brightest (white) on the left.
3. Check that the bottom half is a colour gradient sliding steadily to the left.
4. Assert reset: the pattern restarts from the top-left with the gradient back at its origin.

## Pinout

| Pin | Direction | Function |
| --- | --------- | -------- |
| `uo[0]` | out | R1 (red, MSB) |
| `uo[1]` | out | G1 (green, MSB) |
| `uo[2]` | out | B1 (blue, MSB) |
| `uo[3]` | out | VSync (active low) |
| `uo[4]` | out | R0 (red, LSB) |
| `uo[5]` | out | G0 (green, LSB) |
| `uo[6]` | out | B0 (blue, LSB) |
| `uo[7]` | out | HSync (active low) |
| `ui[7:0]` | in | Unused |
| `uio[7:0]` | bidir | Unused (driven as inputs) |

## Clock

`clock_hz` is 25175000, the standard 640x480@60 pixel clock.

## Credits

`hvsync_generator.v` is copied from the Tiny Tapeout `tt_um_zec_square1` project by
Zachary Catlin (Apache-2.0); its licence header is kept intact.
