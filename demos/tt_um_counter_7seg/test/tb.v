// SPDX-FileCopyrightText: (c) 2026 fpgas.online
// SPDX-License-Identifier: Apache-2.0
`default_nettype none
`timescale 1ns / 1ps

/* Testbench that instantiates the demo and exposes the Tiny Tapeout ports as
   wires the cocotb test in test.py can drive and check. */
module tb ();

  // Dump the signals to a VCD file you can view with gtkwave or surfer. Off unless asked
  // for, so that long tests do not write hundreds of megabytes on every CI run:
  //   uv run make -C <this directory> PLUSARGS=+vcd
  initial begin
    if ($test$plusargs("vcd")) begin
      $dumpfile("tb.vcd");
      $dumpvars(0, tb);
    end
    #1;
  end

  reg        clk;
  reg        rst_n;
  reg        ena;
  reg  [7:0] ui_in;
  reg  [7:0] uio_in;
  wire [7:0] uo_out;
  wire [7:0] uio_out;
  wire [7:0] uio_oe;

  tt_um_counter_7seg user_project (
      .ui_in  (ui_in),    // Dedicated inputs
      .uo_out (uo_out),   // Dedicated outputs
      .uio_in (uio_in),   // IOs: Input path
      .uio_out(uio_out),  // IOs: Output path
      .uio_oe (uio_oe),   // IOs: Enable path (active high: 0=input, 1=output)
      .ena    (ena),      // enable - goes high when the design is selected
      .clk    (clk),      // clock
      .rst_n  (rst_n)     // not reset
  );

endmodule
