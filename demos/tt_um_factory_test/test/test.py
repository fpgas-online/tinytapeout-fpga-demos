# SPDX-FileCopyrightText: (c) 2026 fpgas.online
# SPDX-License-Identifier: Apache-2.0
"""cocotb tests for tt_um_factory_test (counter mode and loopback mode)."""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, Timer

SETTLE_NS = 1  # sample a little after the clock edge, once the outputs have settled


async def tick(dut, cycles=1):
    await ClockCycles(dut.clk, cycles)
    await Timer(SETTLE_NS, units="ns")


async def reset(dut, ui_in=0):
    """Start the clock and pulse the active-low reset."""
    cocotb.start_soon(Clock(dut.clk, 10, units="us").start())
    dut.ena.value = 1
    dut.ui_in.value = ui_in
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await tick(dut, 5)
    dut.rst_n.value = 1
    await tick(dut, 2)


@cocotb.test()
async def test_counter_mode(dut):
    """With ui_in[0] = 1 the outputs are a free-running counter, also driven onto uio."""
    await reset(dut, ui_in=1)

    first = int(dut.uo_out.value)
    for step in range(1, 20):
        await tick(dut)
        expected = (first + step) & 0xFF
        assert int(dut.uo_out.value) == expected, f"uo_out {int(dut.uo_out.value)} != {expected}"
        # In counter mode the same count is driven out of the bidirectional pins.
        assert int(dut.uio_oe.value) == 0xFF, "uio should be outputs in counter mode"
        assert int(dut.uio_out.value) == expected


@cocotb.test()
async def test_loopback_mode(dut):
    """With ui_in[0] = 0 the uio inputs are copied to uo_out and uio is high-Z."""
    await reset(dut, ui_in=0)

    for value in (0x00, 0xFF, 0x5A, 0xA5, 0x01, 0x80):
        dut.uio_in.value = value
        await tick(dut)
        assert int(dut.uo_out.value) == value, f"loopback {int(dut.uo_out.value):#04x} != {value:#04x}"
        assert int(dut.uio_oe.value) == 0x00, "uio must be inputs in loopback mode"


@cocotb.test()
async def test_counter_starts_from_zero_after_reset(dut):
    """The counter is cleared by reset."""
    await reset(dut, ui_in=1)
    # reset() releases rst_n and then clocks exactly twice: the first edge registers the
    # internal reset (the counter is still held at zero), the second is the first counting
    # edge. So the count is exactly 1 here, and 2 one clock later.
    assert int(dut.uo_out.value) == 1, f"expected 1 after reset, got {int(dut.uo_out.value)}"
    await tick(dut)
    assert int(dut.uo_out.value) == 2
