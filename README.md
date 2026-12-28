# tinytapeout-fpga-demos

Curated [Tiny Tapeout](https://tinytapeout.com/) demo designs, built in CI for the FabricFox (iCE40UP5K) FPGA emulation boards hosted at <https://tinytapeout.fpgas.online/>, and shipped as the `fpgas-online-tt-demos` Debian package for the fpgas.online Raspberry Pi image.

Part of the [fpgas.online](https://fpgas.online) platform. Design: `fpgas.online-infra/docs/superpowers/specs/2026-08-22-tinytapeout-fpgas-online-design.md` (section 8); plan: `docs/superpowers/plans/2026-08-23-tinytapeout-fpga-demos.md`.

## What/why

The `tinytapeout.fpgas.online` board page lets visitors load a demo bitstream onto a real
FabricFox breakout board over a browser. The `fpgas-online-tt` daemon on the Pi that drives the
board needs a curated set of ready-to-load bitstreams plus a JSON index describing each one
(title, pinout, clock) so the UI can render a picker without any board-side synthesis. This repo
is where that set lives: every demo is a normal Tiny Tapeout template project (the same layout
you'd submit to a TT shuttle), built here instead of taped out, and packaged as one rolling deb.
The deb goes into the shared Pi root when that root is next built, and the Pis get it when they
boot that root ([`ansible/roles/onpi/tasks/tt.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/onpi/tasks/tt.yml#L19-L36) in fpgas.online-infra).

## Layout

```
demos/<name>/
  info.yaml       Tiny Tapeout project info (TT template schema, yaml_version 6)
  src/*.v         Verilog sources (the module info.yaml's top_module names, in <top_module>.v
                  or project.v; extra files as needed)
  docs/info.md    what it does / how to test / pinout table
  test/           optional cocotb testbench (Makefile, tb.v, test.py)

harness/          FabricFox build harness (from TinyTapeout/tt-fpga-compiler, see Attribution)
  tt_fpga_top.v          wraps the demo's top module as `tt_fpga_top` for synthesis
  tt_fpga_fabricfox.pcf  pin constraints for the FabricFox (iCE40UP5K, sg48) board

tools/build.py       discovers demos/, builds each with yosys/nextpnr-ice40/icepack, writes bundle/
tools/test_build.py  pytest coverage for the index derivation (no toolchain needed)

packaging/deb-version.py   git-describe-derived package version (see fpgas.online-tt)
nfpm.yaml                  packages bundle/ as the fpgas-online-tt-demos deb

.github/workflows/ci.yml        lint, test, sim (cocotb), build (bundle + deb) on pushes to main
                                and on pull requests
.github/workflows/build-deb.yml publish the deb to the current series' rolling release
```

Current demo set: `tt_um_factory_test`, `tt_um_counter_7seg`, `tt_um_pwm_breathe`,
`tt_um_uart_hello`, `tt_um_vga_pattern`. Each directory's `docs/info.md` has the full
description, test procedure, and pin table.

## Adding a demo

1. Create `demos/<name>/` with a Tiny Tapeout `info.yaml` (copy an existing one as a
   template — `project.top_module` must equal `<name>` and match the module name in your
   Verilog; `project.source_files` lists the files under `src/` to synthesize; fill in
   `pinout.ui[0..7]`, `pinout.uo[0..7]`, `pinout.uio[0..7]` — leave unused pins as `""`).
2. Add `src/<top_module>.v` (or `src/project.v` + extra files) using the standard TT
   interface: `ui_in`, `uo_out`, `uio_in`, `uio_out`, `uio_oe`, `ena`, `clk`, `rst_n`. Drive
   `uio_oe = 0` and `uio_out = 0` unless the demo actually uses the bidirectional pins.
3. Write `docs/info.md`: what it does, how to test it on the board page, and a pinout table.
4. If the design has interesting internal behaviour worth checking automatically, add
   `test/{Makefile,tb.v,test.py}` following one of the existing demos — cocotb 1.9,
   `SIM = icarus`, `MODULE = test`, `TOPLEVEL = tb`. Pass `PLUSARGS=+vcd` to have `tb.v`
   dump a `.vcd` for local debugging; it's silent by default.
5. Build just this demo (needs yosys / nextpnr-ice40 / icepack on `PATH` — see Build flow):
   ```
   uv run python tools/build.py --only <name>
   ```
   This writes `bundle/<name>.bin` and regenerates `bundle/index.json`. Check the `.bin` is
   non-trivial in size (real demos land around 100 KB) and that `index.json` has the fields
   you expect.
6. If you added a `test/` directory, run it:
   ```
   uv run make -C demos/<name>/test
   ```
7. `uv run pytest -q` and `uv run ruff check .` must stay green. Open a PR; CI runs the full
   build + the cocotb suite of every demo that has a `test/` directory + a trial deb build.

## Build flow

`tools/build.py` discovers every `demos/<name>/info.yaml`, and for each one:

1. Copies `harness/tt_fpga_top.v`, substituting the demo's `top_module` for the
   `__tt_um_placeholder` instantiation — this harness is what turns a bare TT project module
   into something synthesizable standalone (the real TT flow does this at tapeout time; here
   it happens per demo, per build).
2. `yosys -p "synth_ice40 -top tt_fpga_top -json out.json" tt_fpga_top.v <sources>`
3. `nextpnr-ice40 --up5k --package sg48 --pcf harness/tt_fpga_fabricfox.pcf --pcf-allow-unconstrained --json out.json --asc out.asc`,
   plus `--freq <MHz>` when the demo's `info.yaml` sets `clock_hz` (`tools/build.py`:
   `if freq_mhz:` … `nextpnr += ["--freq", str(freq_mhz)]`)
4. `icepack out.asc <name>.bin`

The resulting `bundle/<name>.bin` is checked for the iCE40 bitstream preamble
(`7E AA 99 7E`) before being accepted. `tools/build.py` also writes `bundle/index.json` (the
shape the `fpgas-online-tt` daemon reads from `/usr/share/fpgas-tt/demos/index.json`) and
`bundle/VERSION`.

Useful flags: `--only <name>` (repeatable) to build a subset, `--skip-build` to only
regenerate `index.json`/`VERSION` from the current `demos/` metadata without re-synthesizing,
`--version <ver>` to stamp `bundle/VERSION`.

Locally, `yosys`/`nextpnr-ice40`/`icepack` can come from a native
[oss-cad-suite](https://github.com/YosysHQ/oss-cad-suite-build) install, or from the
[YoWASP](https://yowasp.org/) WebAssembly builds (`pip install yowasp-yosys
yowasp-nextpnr-ice40`, which also provides `yowasp-icepack`) wrapped in small `PATH` shims
named `yosys`, `nextpnr-ice40`, `icepack`. CI always uses
[`YosysHQ/setup-oss-cad-suite`](https://github.com/YosysHQ/setup-oss-cad-suite).

## CI and the rolling release

`.github/workflows/ci.yml` (workflow name `CI`) runs on every push to `main` and on every pull
request:

- **lint** — `ruff check .` (the repo's own pinned ruff via `uv sync`, not a floating latest)
- **test** — `pytest tools` (the index-derivation unit tests, no toolchain needed)
- **sim** — `make -C demos/<name>/test` for each demo that has one, using Ubuntu's packaged
  `iverilog` (deliberately *not* oss-cad-suite — see the comment in `ci.yml`: oss-cad-suite's
  `vvp` wrapper points cocotb's embedded Python at its own bundled cocotb build, which breaks
  a `uv sync`-installed cocotb 1.9 VPI module).
- **build** — installs a pinned oss-cad-suite, builds every demo into `bundle/`, uploads it as
  a build artifact, then builds and uploads a trial `fpgas-online-tt-demos` deb with a pinned,
  checksum-verified `nfpm` (this exercises the exact packaging path used for real releases,
  without publishing anything).

`.github/workflows/build-deb.yml` follows the same rolling-release pattern as
[`fpgas.online-tt`](https://github.com/fpgas-online/fpgas.online-tt): it triggers on a
successful `CI` run on `main` (also on `v*` tag pushes and manual dispatch), rebuilds the
bundle and the deb, and publishes `dist/*.deb` to the GitHub Release for the current series
tag — the nearest reachable `vX.Y` tag (e.g. `v0.1`; `v0.0` sits on the root commit). Series
tags are two-component (`vX.Y`) and are always pushed by a human over SSH, never by CI; the
release itself is created on demand (`gh release create "$SERIES" --prerelease …`) and every
green build just uploads a new asset to it (`gh release upload "$SERIES" dist/*.deb
--clobber`), so the package version (from `packaging/deb-version.py`, `git describe`) climbs
monotonically with every commit on `main` without any manual version bump.

The [`fpgas-online/apt`](https://github.com/fpgas-online/apt) repo polls the repos listed in
its `tools/package_sources.toml` (this repo is one of them, as
`"fpgas-online-tt-demos" = "fpgas-online/tinytapeout-fpga-demos"`) on a schedule (how often it runs: [its README](https://github.com/fpgas-online/apt#pull-based-ingest-primary-path-secretless))
and pulls in any release asset it doesn't already have, so a green `main` build reaches the apt
repo without any token or manual step in this repo. Updating a demo (or adding a new one) is
exactly "merge a PR to `main`": the next scheduled apt pull picks up the new deb, the next build of the
shared Pi root installs it, and the Pis get it when they boot that root
([`tt.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/onpi/tasks/tt.yml#L19-L36)).

## Attribution

- `harness/tt_fpga_top.v` and `harness/tt_fpga_fabricfox.pcf` are copied verbatim from
  [TinyTapeout/tt-fpga-compiler](https://github.com/TinyTapeout/tt-fpga-compiler)
  (Apache-2.0, Tiny Tapeout LTD) — see `harness/README.md` for the exact source commit.
- `demos/tt_um_factory_test/src/tt_um_factory_test.v` is the upstream Tiny Tapeout factory
  test design by Sylvain Munaut, kept with its original header.
- `demos/tt_um_vga_pattern/src/hvsync_generator.v` is the classic VGA hsync/vsync generator
  used across the Tiny Tapeout VGA examples and the [VGA
  Playground](https://tinytapeout.github.io/vga-playground/) (Apache-2.0, Zachary Catlin);
  kept with its original header.

## Licence

Apache-2.0. See `LICENSE`. Individual files carry their own SPDX headers where they are
sourced from elsewhere (see Attribution above); everything else in this repo is
Apache-2.0-licensed by fpgas.online.
