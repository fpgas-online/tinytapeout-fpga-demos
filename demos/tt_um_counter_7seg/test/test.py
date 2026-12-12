# SPDX-FileCopyrightText: (c) 2026 fpgas.online
# SPDX-License-Identifier: Apache-2.0
"""cocotb tests for tt_um_counter_7seg."""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, Timer

SETTLE_NS = 1

# Active-high segment patterns, bit 0 = a ... bit 6 = g (uo_out[6:0]).
DIGITS = [
    0b0111111,  # 0
    0b0000110,  # 1
    0b1011011,  # 2
    0b1001111,  # 3
    0b1100110,  # 4
    0b1101101,  # 5
    0b1111101,  # 6
    0b0000111,  # 7
    0b1111111,  # 8
    0b1101111,  # 9
    0b1110111,  # A
    0b1111100,  # b
    0b0111001,  # C
    0b1011110,  # d
    0b1111001,  # E
    0b1110001,  # F
]


async def tick(dut, cycles=1):
    await ClockCycles(dut.clk, cycles)
    await Timer(SETTLE_NS, units="ns")


async def reset(dut, ui_in=0):
    cocotb.start_soon(Clock(dut.clk, 10, units="us").start())
    dut.ena.value = 1
    dut.ui_in.value = ui_in
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await tick(dut, 5)
    dut.rst_n.value = 1
    await Timer(SETTLE_NS, units="ns")


def segments(dut):
    return int(dut.uo_out.value) & 0x7F


def dp(dut):
    return (int(dut.uo_out.value) >> 7) & 1


@cocotb.test()
async def test_reset_shows_zero(dut):
    """Reset clears the digit, so the display shows a '0'."""
    await reset(dut, ui_in=0)
    assert segments(dut) == 0b0111111, f"expected '0', got {segments(dut):#09b}"
    assert dp(dut) == 0, "decimal point should be dark when not paused"


@cocotb.test()
async def test_counts_through_all_sixteen_digits(dut):
    """With speed = 15 the digit advances every clock and wraps after 16 ticks."""
    await reset(dut, ui_in=0x0F)
    for expected in DIGITS[1:] + [DIGITS[0]]:
        await tick(dut)
        assert segments(dut) == expected, f"expected {expected:#09b}, got {segments(dut):#09b}"
    # 16 ticks after reset we are back at '0'.
    assert segments(dut) == DIGITS[0]


@cocotb.test()
async def test_pause_holds_the_digit(dut):
    """ui_in[7] freezes the count and lights the decimal point."""
    await reset(dut, ui_in=0x0F)
    await tick(dut, 3)
    held = segments(dut)
    assert held == DIGITS[3]

    dut.ui_in.value = 0x8F  # pause, speed = 15
    for _ in range(20):
        await tick(dut)
        assert segments(dut) == held, "digit changed while paused"
        assert dp(dut) == 1, "decimal point should be lit while paused"

    dut.ui_in.value = 0x0F  # resume
    await tick(dut)
    assert segments(dut) == DIGITS[4], "counting did not resume"


@cocotb.test()
async def test_inputs_at_zero_count_once_a_second(dut):
    """speed = 0, what a visitor sees without touching an input: one tick every 32768 clocks, 1 s at clock_hz."""
    await reset(dut, ui_in=0)
    await tick(dut, 32767)
    assert segments(dut) == DIGITS[0], "digit advanced too early"
    await tick(dut)
    assert segments(dut) == DIGITS[1], "digit did not advance after 32768 clocks"


@cocotb.test()
async def test_speed_divider(dut):
    """speed = 12 means one tick every 8 clocks: each step doubles the rate."""
    await reset(dut, ui_in=12)
    for _ in range(7):
        await tick(dut)
        assert segments(dut) == DIGITS[0], "digit advanced too early"
    await tick(dut)
    assert segments(dut) == DIGITS[1], "digit did not advance after 2**3 clocks"
    for _ in range(7):
        await tick(dut)
        assert segments(dut) == DIGITS[1]
    await tick(dut)
    assert segments(dut) == DIGITS[2]
