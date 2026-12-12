## What it does

Eight independent 8-bit PWM channels, one per `uo_out` pin, driven by a shared triangle wave.
Each channel takes the triangle at a different phase - one eighth of the full cycle apart -
so a bar of eight LEDs on the output header looks like a wave of brightness travelling along
it from bit 7 to bit 0, over and over. It is the "is the board alive and is the clock running?" demo.

How it works:

* A free-running 8-bit counter (`pwm_cnt`) defines the PWM period: 256 clock cycles. A channel
  is on while `pwm_cnt` is below that channel's duty value, so the duty resolution is 1/256.
* A 9-bit phase counter walks through the triangle. The top bit selects the falling half, so
  the duty ramps 0 -> 255 -> 0 smoothly with no discontinuity.
* The phase advances once every `2**(7 - ui[2:0])` PWM periods, which is the speed control.

At the 10 MHz project clock a PWM period is 25.6 us (39 kHz, well above flicker), and a full
breath takes about 1.7 s with `ui[2:0]` = 0, down to about 13 ms with `ui[2:0]` = 7.

## How to test

Select this demo on the board page at <https://tinytapeout.fpgas.online/> and release reset.

1. Leave `ui[2:0]` at 0 for the slowest, most obvious breathing.
2. Watch the eight `uo_out` LEDs: the brightness peak sweeps along the bar from bit 7 to bit 0, then starts at bit 7 again.
3. Raise `ui[2:0]` towards 7 to speed the wave up until it blurs together.
4. Assert reset: all channels restart from the same phase (a static staircase of brightness
   across the bar) and the wave starts again from there.

## Pinout

| Pin | Direction | Function |
| --- | --------- | -------- |
| `ui[2:0]` | in | Speed: one phase step every `2**(7 - ui[2:0])` PWM periods (0 = slowest) |
| `ui[7:3]` | in | Unused |
| `uo[7:0]` | out | PWM channels 0-7, 256-step duty, phase-shifted by 1/8 cycle each |
| `uio[7:0]` | bidir | Unused (driven as inputs) |

## Clock

`clock_hz` is 10000000. There are no cocotb tests for this demo - the behaviour is visual -
but the design is elaborated and synthesised by the FPGA build in CI.
