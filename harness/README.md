# FabricFox build harness

`tt_fpga_top.v` and `tt_fpga_fabricfox.pcf` are copied verbatim (unmodified, SPDX headers
kept) from [TinyTapeout/tt-fpga-compiler](https://github.com/TinyTapeout/tt-fpga-compiler),
commit [`89893f61a7e66c9cc5d3c1e8b0c481bd29642c9d`](https://github.com/TinyTapeout/tt-fpga-compiler/tree/89893f61a7e66c9cc5d3c1e8b0c481bd29642c9d):

- [`verilog/tt_fpga_top.v`](https://github.com/TinyTapeout/tt-fpga-compiler/blob/89893f61a7e66c9cc5d3c1e8b0c481bd29642c9d/verilog/tt_fpga_top.v)
- [`verilog/tt_fpga_fabricfox.pcf`](https://github.com/TinyTapeout/tt-fpga-compiler/blob/89893f61a7e66c9cc5d3c1e8b0c481bd29642c9d/verilog/tt_fpga_fabricfox.pcf)

Licensed Apache-2.0 by Tiny Tapeout LTD (see the SPDX header in each file).

`tt_fpga_top.v` instantiates the demo's top module as `__tt_um_placeholder`; `tools/build.py`
substitutes the real module name into a per-build copy before synthesis. `tt_fpga_fabricfox.pcf`
is the pin constraint file for the FabricFox (iCE40UP5K, `sg48` package) breakout board used by
the fpgas.online FPGA emulation boards, and is passed to `nextpnr-ice40` unmodified.
