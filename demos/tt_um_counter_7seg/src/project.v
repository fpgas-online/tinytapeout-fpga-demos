/*
 * Copyright (c) 2026 fpgas.online
 * SPDX-License-Identifier: Apache-2.0
 *
 * tt_um_counter_7seg - hex counter on a Tiny Tapeout 7-segment PMOD.
 */

`default_nettype none

module tt_um_counter_7seg (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

  wire [3:0] speed = ui_in[3:0];  // tick every 2**(15 - speed) clocks: each step doubles the rate
  wire       pause = ui_in[7];    // hold the current digit

  // The prescaler counts 0 .. top. speed = 0 gives the widest count, 0 .. 32767: one digit a
  // second at the 32768 Hz clock, which a camera shows with no input touched.
  wire [14:0] top = 15'h7FFF >> speed;

  reg [14:0] prescale;
  reg  [3:0] digit;

  // ">=" rather than "==" so that raising `speed` while the prescaler is already
  // past the new top still produces a tick instead of wrapping all the way round.
  wire tick = (prescale >= top);

  always @(posedge clk) begin
    if (!rst_n) begin
      prescale <= 15'd0;
      digit    <= 4'd0;
    end else if (!pause) begin
      if (tick) begin
        prescale <= 15'd0;
        digit    <= digit + 4'd1;
      end else begin
        prescale <= prescale + 15'd1;
      end
    end
  end

  // Active-high segments for the Tiny Tapeout 7-segment PMOD: bit 0 = a ... bit 6 = g.
  reg [6:0] seg;
  always @(*) begin
    case (digit)
      4'h0:    seg = 7'b0111111;
      4'h1:    seg = 7'b0000110;
      4'h2:    seg = 7'b1011011;
      4'h3:    seg = 7'b1001111;
      4'h4:    seg = 7'b1100110;
      4'h5:    seg = 7'b1101101;
      4'h6:    seg = 7'b1111101;
      4'h7:    seg = 7'b0000111;
      4'h8:    seg = 7'b1111111;
      4'h9:    seg = 7'b1101111;
      4'hA:    seg = 7'b1110111;
      4'hB:    seg = 7'b1111100;
      4'hC:    seg = 7'b0111001;
      4'hD:    seg = 7'b1011110;
      4'hE:    seg = 7'b1111001;
      default: seg = 7'b1110001;  // 4'hF
    endcase
  end

  assign uo_out  = {pause, seg};  // uo[7] = decimal point, lit while paused
  assign uio_out = 8'h00;
  assign uio_oe  = 8'h00;

  // avoid linter warnings about unused pins:
  wire _unused = &{ena, ui_in[6:4], uio_in, 1'b0};

endmodule
