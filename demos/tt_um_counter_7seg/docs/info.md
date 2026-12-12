## What it does

A hexadecimal counter driving a single 7-segment digit. The digit steps
`0 1 2 3 4 5 6 7 8 9 A b C d E F` and then wraps back to `0`.

How fast it counts is set by `ui[3:0]`: the digit advances once every `2**(15 - ui[3:0])` clock
cycles. With `ui[3:0]` = 0 that is every 32768 cycles, one digit a second at the design's clock,
and each step up doubles the rate, to every clock cycle with `ui[3:0]` = 15.

`ui[7]` pauses the count: the current digit is held for as long as the input is high, and the
decimal point lights up to show that the counter is frozen. The prescaler is frozen with it, so
releasing the input resumes counting exactly where it stopped.

The segment outputs are active-high and use the Tiny Tapeout 7-segment PMOD order:
`uo[0]` = segment A, through `uo[6]` = segment G, with `uo[7]` = decimal point.

## How to test

Select this demo on the board page at <https://tinytapeout.fpgas.online/>, plug a 7-segment
PMOD into the output header (or just watch the `uo_out` LEDs), and release reset.

1. Leave `ui_in` at 0 and start the 32768 Hz clock. The digit advances once a second.
2. Raise `ui[1]` (speed = 2) to speed it up to four digits a second.
3. Raise `ui[7]` while it is counting: the digit freezes and the decimal point lights.
   Lower it again and counting resumes.
4. Assert reset: the display returns to `0` (segments `0b0111111`).

## Pinout

| Pin | Direction | Function |
| --- | --------- | -------- |
| `ui[3:0]` | in | Speed: one tick every `2**(15 - ui[3:0])` clock cycles (0 = slowest) |
| `ui[6:4]` | in | Unused |
| `ui[7]` | in | Pause |
| `uo[6:0]` | out | Segments A-G, active high |
| `uo[7]` | out | Decimal point (lit while paused) |
| `uio[7:0]` | bidir | Unused (driven as inputs) |

## Clock

`clock_hz` is 32768, so with the inputs at 0 the digit changes once a second.
