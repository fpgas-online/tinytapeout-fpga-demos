/*
 * Copyright (c) 2026 fpgas.online
 * SPDX-License-Identifier: Apache-2.0
 *
 * tt_um_vga_pattern - 640x480@60 colour bars over a scrolling gradient,
 * for the Tiny VGA PMOD.
 */

`default_nettype none

module tt_um_vga_pattern (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

  wire       hsync, vsync, display_on;
  wire [9:0] hpos, vpos;

  hvsync_generator vga_sync (
      .clk       (clk),
      .reset     (~rst_n),
      .hsync     (hsync),
      .vsync     (vsync),
      .hpos      (hpos),
      .vpos      (vpos),
      .display_on(display_on)
  );

  // One frame counter step per frame, to animate the gradient.
  reg [7:0] frame;
  reg       vsync_d;
  always @(posedge clk) begin
    if (!rst_n) begin
      frame   <= 8'd0;
      vsync_d <= 1'b1;
    end else begin
      vsync_d <= vsync;
      if (vsync_d && !vsync) frame <= frame + 8'd1;  // falling edge = start of vsync
    end
  end

  // Top half: eight 80-pixel colour bars, in the classic white-to-black order.
  function [2:0] bar_rgb(input [9:0] h);
    if      (h < 10'd80)  bar_rgb = 3'b111;  // white
    else if (h < 10'd160) bar_rgb = 3'b110;  // yellow
    else if (h < 10'd240) bar_rgb = 3'b011;  // cyan
    else if (h < 10'd320) bar_rgb = 3'b010;  // green
    else if (h < 10'd400) bar_rgb = 3'b101;  // magenta
    else if (h < 10'd480) bar_rgb = 3'b100;  // red
    else if (h < 10'd560) bar_rgb = 3'b001;  // blue
    else                  bar_rgb = 3'b000;  // black
  endfunction

  wire [2:0] bars = bar_rgb(hpos);

  // Bottom half: a two-bit gradient that scrolls one pixel pair per frame.
  wire [7:0] ramp = hpos[8:1] + frame;
  wire [1:0] level = ramp[7:6];

  wire top_half = (vpos < 10'd240);
  wire [1:0] red   = !display_on ? 2'b00 : top_half ? {2{bars[2]}} : level;
  wire [1:0] green = !display_on ? 2'b00 : top_half ? {2{bars[1]}} : ~level;
  wire [1:0] blue  = !display_on ? 2'b00 : top_half ? {2{bars[0]}} : {level[0], level[1]};

  // Tiny VGA PMOD: {HSync, B0, G0, R0, VSync, B1, G1, R1}
  assign uo_out  = {hsync, blue[0], green[0], red[0], vsync, blue[1], green[1], red[1]};
  assign uio_out = 8'h00;
  assign uio_oe  = 8'h00;

  // avoid linter warnings about unused pins:
  wire _unused = &{ena, ui_in, uio_in, 1'b0};

endmodule
