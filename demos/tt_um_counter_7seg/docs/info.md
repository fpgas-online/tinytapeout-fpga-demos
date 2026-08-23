## What it does

A hexadecimal counter driving a single 7-segment digit. The digit steps
`0 1 2 3 4 5 6 7 8 9 A b C d E F` and then wraps back to `0`.

How fast it counts is set by `ui[3:0]`, which selects a power-of-two prescaler: the digit
advances once every `2**ui[3:0]` clock cycles. With `ui[3:0]` = 0 it advances on every clock
cycle, with `ui[3:0]` = 4 every 16 cycles, and so on up to every 32768 cycles.

`ui[7]` pauses the count: the current digit is held for as long as the input is high, and the
decimal point lights up to show that the counter is frozen. Releasing it resumes counting
from where it stopped (the prescaler carries on, it is not restarted).

The segment outputs are active-high and use the Tiny Tapeout 7-segment PMOD order:
`uo[0]` = segment A, through `uo[6]` = segment G, with `uo[7]` = decimal point.

## How to test

Select this demo on the board page at <https://tinytapeout.fpgas.online/>, plug a 7-segment
PMOD into the output header (or just watch the `uo_out` LEDs), and release reset.

1. Leave `ui_in` at 0 and start the 10 Hz clock. The digit advances ten times a second.
2. Raise `ui[2]` (rate = 4) to slow it down to one step every 16 clocks - about 1.6 s per digit.
3. Raise `ui[7]` while it is counting: the digit freezes and the decimal point lights.
   Lower it again and counting resumes.
4. Assert reset: the display returns to `0` (segments `0b0111111`).

## Pinout

| Pin | Direction | Function |
| --- | --------- | -------- |
| `ui[3:0]` | in | Rate select: one tick every `2**ui[3:0]` clock cycles |
| `ui[6:4]` | in | Unused |
| `ui[7]` | in | Pause |
| `uo[6:0]` | out | Segments A-G, active high |
| `uo[7]` | out | Decimal point (lit while paused) |
| `uio[7:0]` | bidir | Unused (driven as inputs) |

## Clock

`clock_hz` is 10, so at the default clock the counter is comfortably readable by eye.
