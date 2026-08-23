/*
 * Copyright (c) 2026 fpgas.online
 * SPDX-License-Identifier: Apache-2.0
 *
 * tt_um_uart_hello - 8N1 UART transmitter that greets you once a second.
 */

`default_nettype none

module tt_um_uart_hello (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

  // 9600 baud 8N1 from the 1 MHz project clock: 1000000 / 9600 = 104 clocks per bit.
  localparam [6:0] BaudDiv = 7'd104;
  localparam [4:0] LastChar = 5'd29;  // "Hello from Tiny Tapeout FPGA\r\n" is 30 bytes
  localparam [19:0] GapTop = 20'd999999;  // ~1 s of idle between messages

  // Message ROM.
  function [7:0] msg_char(input [4:0] idx);
    case (idx)
      5'd0:  msg_char = "H";
      5'd1:  msg_char = "e";
      5'd2:  msg_char = "l";
      5'd3:  msg_char = "l";
      5'd4:  msg_char = "o";
      5'd5:  msg_char = " ";
      5'd6:  msg_char = "f";
      5'd7:  msg_char = "r";
      5'd8:  msg_char = "o";
      5'd9:  msg_char = "m";
      5'd10: msg_char = " ";
      5'd11: msg_char = "T";
      5'd12: msg_char = "i";
      5'd13: msg_char = "n";
      5'd14: msg_char = "y";
      5'd15: msg_char = " ";
      5'd16: msg_char = "T";
      5'd17: msg_char = "a";
      5'd18: msg_char = "p";
      5'd19: msg_char = "e";
      5'd20: msg_char = "o";
      5'd21: msg_char = "u";
      5'd22: msg_char = "t";
      5'd23: msg_char = " ";
      5'd24: msg_char = "F";
      5'd25: msg_char = "P";
      5'd26: msg_char = "G";
      5'd27: msg_char = "A";
      5'd28: msg_char = 8'h0D;  // CR
      default: msg_char = 8'h0A;  // LF
    endcase
  endfunction

  reg        tx;         // serial output, idle high
  reg        busy;       // a message is being sent
  reg  [9:0] shifter;    // {stop, data[7:0], start}, shifted out LSB first
  reg  [3:0] bit_idx;    // 0 = start bit, 1..8 = data, 9 = stop bit
  reg  [6:0] baud_cnt;   // 0 .. BaudDiv-1
  reg  [4:0] char_idx;   // index into the message
  reg [19:0] gap_cnt;    // idle time since the last message
  reg  [2:0] send_sync;  // two-flop synchroniser (bits 1:0) plus a delay for edge detection

  wire send_edge   = send_sync[1] & ~send_sync[2];  // rising edge of the synchronised input
  wire gap_expired = (gap_cnt == GapTop);

  always @(posedge clk) begin
    if (!rst_n) begin
      tx        <= 1'b1;
      busy      <= 1'b0;
      shifter   <= 10'h3FF;
      bit_idx   <= 4'd0;
      baud_cnt  <= 7'd0;
      char_idx  <= 5'd0;
      gap_cnt   <= 20'd0;
      send_sync <= 3'b000;
    end else begin
      send_sync <= {send_sync[1:0], ui_in[0]};

      if (!busy) begin
        tx <= 1'b1;
        if (send_edge || gap_expired) begin
          busy     <= 1'b1;
          char_idx <= 5'd0;
          bit_idx  <= 4'd0;
          baud_cnt <= 7'd0;
          shifter  <= {1'b1, msg_char(5'd0), 1'b0};
          tx       <= 1'b0;  // start bit of the first character
          gap_cnt  <= 20'd0;
        end else begin
          gap_cnt <= gap_cnt + 20'd1;
        end
      end else begin
        gap_cnt <= 20'd0;
        if (baud_cnt == BaudDiv - 7'd1) begin
          baud_cnt <= 7'd0;
          if (bit_idx == 4'd9) begin  // the stop bit has been held for a full bit time
            if (char_idx == LastChar) begin
              busy <= 1'b0;
              tx   <= 1'b1;
            end else begin
              char_idx <= char_idx + 5'd1;
              shifter  <= {1'b1, msg_char(char_idx + 5'd1), 1'b0};
              bit_idx  <= 4'd0;
              tx       <= 1'b0;  // start bit of the next character
            end
          end else begin
            bit_idx <= bit_idx + 4'd1;
            shifter <= {1'b1, shifter[9:1]};
            tx      <= shifter[1];
          end
        end else begin
          baud_cnt <= baud_cnt + 7'd1;
        end
      end
    end
  end

  assign uo_out  = {6'b000000, busy, tx};
  assign uio_out = 8'h00;
  assign uio_oe  = 8'h00;

  // avoid linter warnings about unused pins:
  wire _unused = &{ena, ui_in[7:1], uio_in, 1'b0};

endmodule
