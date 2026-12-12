/*
 * Copyright (c) 2026 fpgas.online
 * SPDX-License-Identifier: Apache-2.0
 *
 * tt_um_pwm_breathe - eight PWM channels sweeping through a phase-shifted
 * triangle wave, so a bar of eight LEDs appears to "breathe" as a wave.
 */

`default_nettype none

module tt_um_pwm_breathe (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

  wire [2:0] speed = ui_in[2:0];  // 0 = slowest, 7 = fastest

  reg [7:0] pwm_cnt;   // free-running PWM ramp, one 256-clock period per cycle
  reg [7:0] slow;      // counts PWM periods between phase steps
  reg [8:0] phase;     // triangle phase: bit 8 selects the falling half

  wire       pwm_wrap = (pwm_cnt == 8'hFF);
  wire [7:0] slow_top = 8'h7F >> speed;  // 2**(7 - speed) PWM periods
  wire       step     = pwm_wrap && (slow >= slow_top);

  always @(posedge clk) begin
    if (!rst_n) begin
      pwm_cnt <= 8'd0;
      slow    <= 8'd0;
      phase   <= 9'd0;
    end else begin
      pwm_cnt <= pwm_cnt + 8'd1;
      if (pwm_wrap) begin
        if (step) begin
          slow  <= 8'd0;
          phase <= phase + 9'd1;
        end else begin
          slow <= slow + 8'd1;
        end
      end
    end
  end

  // Each channel runs the same triangle, offset by an eighth of the full cycle,
  // which makes the brightness travel along the bar.
  wire [7:0] pwm;
  genvar i;
  generate
    for (i = 0; i < 8; i = i + 1) begin : g_channel
      localparam [8:0] Offset = i * 64;
      wire [8:0] ph = phase + Offset;
      // Fold the 9-bit phase into an 8-bit duty: up on the first half, down on the second.
      wire [7:0] duty = ph[8] ? ~ph[7:0] : ph[7:0];
      assign pwm[i] = (pwm_cnt < duty);
    end
  endgenerate

  assign uo_out  = pwm;
  assign uio_out = 8'h00;
  assign uio_oe  = 8'h00;

  // avoid linter warnings about unused pins:
  wire _unused = &{ena, ui_in[7:3], uio_in, 1'b0};

endmodule
