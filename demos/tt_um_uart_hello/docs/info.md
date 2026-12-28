## What it does

A minimal UART transmitter that says hello. Roughly once a second it sends the 30-byte
message `Hello from Tiny Tapeout FPGA\r\n` out of `uo[0]` as 9600 baud 8N1 serial
(one start bit, eight data bits LSB first, no parity, one stop bit, idle high).

The bit rate comes from a simple divider: the project clock is 1 MHz and
1000000 / 9600 = 104, so each bit is held for 104 clock cycles. That gives 9615 baud, which is
0.16% off 9600.

`uo[1]` mirrors the transmitter's busy flag, so an LED on that pin is steadily lit while the
message goes out and is dark in the gap between messages ([`src/project.v`](https://github.com/fpgas-online/tinytapeout-fpga-demos/blob/main/demos/tt_um_uart_hello/src/project.v#L87-L107)). A rising edge on `ui[0]` starts the message
straight away instead of waiting for the next automatic repeat; edges that arrive while a
message is already in flight are ignored (there is no queue). The input is passed through a
two-flop synchroniser first, so a button or a host GPIO can drive it safely.

## How to test

Select this demo on the board page at <https://tinytapeout.fpgas.online/> and release reset.

1. Connect a 3.3 V USB-serial adapter's RX line to `uo[0]` (and share ground), then open a
   terminal at **9600 8N1** - `picocom -b 9600 /dev/ttyUSB0` or similar.
2. Watch a `Hello from Tiny Tapeout FPGA` line arrive about once a second.
3. Toggle `ui[0]` from low to high: a message is sent immediately.
4. Watch `uo[1]`: it is high for the ~31 ms it takes to shift the message out.

Without a serial adapter you can still see the demo working: `uo[0]` flickers as the data goes
out and `uo[1]` pulses once a second.

## Pinout

| Pin | Direction | Function |
| --- | --------- | -------- |
| `ui[0]` | in | Send now (rising edge) |
| `ui[7:1]` | in | Unused |
| `uo[0]` | out | UART TX, 9600 8N1, idle high |
| `uo[1]` | out | TX busy |
| `uo[7:2]` | out | Unused (low) |
| `uio[7:0]` | bidir | Unused (driven as inputs) |

## Clock

`clock_hz` is 1000000. The baud divider is fixed at 104, so the demo must be run at 1 MHz for
the serial output to be readable.
