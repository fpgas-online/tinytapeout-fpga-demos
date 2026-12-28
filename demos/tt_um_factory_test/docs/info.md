## What it does

This is the Tiny Tapeout *factory test* design: the smallest possible "is this thing alive?"
design, used by Tiny Tapeout itself to check a freshly bonded chip. On fpgas.online the
chip's own factory test, on a board with a Tiny Tapeout chip, carries the boot check's wiring
test ([test-designs](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/designs/_host/README.md#L14)), and the bridge daemon puts such a board, which starts with that test
loaded, into a safe state ([fpgas.online-tt](https://github.com/fpgas-online/fpgas.online-tt/blob/main/README.md#L231-L235)). This FPGA build is one of the demos a visitor can run. It
has two modes, selected by `ui[0]`:

* **Counter mode** (`ui[0]` = 1) — a free-running 8-bit counter is driven onto both `uo_out`
  and the bidirectional pins (`uio_oe` = `0xff`, so all eight `uio` pins are outputs). The
  counter increments once per clock cycle, so every output bit toggles at a different rate:
  `uo[0]` at half the clock, `uo[1]` at a quarter, and so on down to `uo[7]`.
* **Loopback mode** (`ui[0]` = 0) — the bidirectional pins are inputs (`uio_oe` = `0x00`) and
  whatever is driven into `uio_in` appears directly on `uo_out`. This checks the input path.

While reset is asserted (`rst_n` low) the design instead mirrors `ui_in` onto `uo_out`, which
lets you check the dedicated input path without a clock.

The Verilog is copied verbatim from `test/tt_um_factory_test.v` in
[TinyTapeout/tt-fpga-compiler](https://github.com/TinyTapeout/tt-fpga-compiler)
(author: Sylvain Munaut), so what runs on the board is exactly the upstream factory test.

## How to test

On the board page at <https://tinytapeout.fpgas.online/>, select this demo and press **Run**.
Run sends no clock for it (`clock_hz: 0`, [`info.yaml`](https://github.com/fpgas-online/tinytapeout-fpga-demos/blob/main/demos/tt_um_factory_test/info.yaml#L8)), so the board clocks it at
100 Hz, as the board page says for a load with no clock ([board page](https://github.com/fpgas-online/fpgas.online-site/blob/main/ttsite/src/ttsite/templates/ttsite/board.html#L75)). For another
speed, such as 10 Hz to make the counting easier to follow, set the clock in the Commander's
**Config** tab, as the board page says.

1. Set `ui[0]` = 1 and release reset. The `uo_out` LEDs count up in binary; `uo[0]` blinks
   fastest, `uo[7]` slowest.
2. Set `ui[0]` = 0. The `uo_out` LEDs now follow the `uio` inputs — toggle a `uio` input and
   the matching `uo` output follows it immediately.
3. Hold reset low and change the `ui_in` switches: `uo_out` mirrors `ui_in`.

## Pinout

| Pin | Direction | Function |
| --- | --------- | -------- |
| `ui[0]` | in | Mode select: 1 = counter, 0 = loopback of `uio_in` |
| `ui[1:7]` | in | Unused (mirrored to `uo_out` while in reset) |
| `uo[0:7]` | out | Counter bits 0-7, or `uio_in[0:7]` in loopback mode |
| `uio[0:7]` | bidir | Counter bits 0-7 when `ui[0]` = 1 (outputs), loopback inputs otherwise |

## Clock

No particular clock frequency is required (`clock_hz: 0`); the design works at any speed.
