# tinytapeout-fpga-demos — demo bundle repo + deb Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A new repo `fpgas-online/tinytapeout-fpga-demos` holding a curated set of Tiny Tapeout template projects, built in CI for the FabricFox/iCE40UP5K FPGA breakout into a bundle (`index.json` + `<name>.bin`) and shipped as the `fpgas-online-tt-demos` deb (`arch: all`, `/usr/share/fpgas-tt/demos/`), published on every green `main` run to the repo's `v0.0` series GitHub Release exactly like `fpgas.online-tt`, and pulled into the fpgas-online apt repo.

**Architecture:** `demos/<name>/` = a TT project directory (`info.yaml`, `src/*.v`, `docs/info.md`, optional `test/` cocotb). `tools/build.py` reads each `info.yaml`, runs yosys → nextpnr-ice40 → icepack with the FabricFox harness (`harness/tt_fpga_top.v` + `harness/tt_fpga_fabricfox.pcf`, copied from TinyTapeout/tt-fpga-compiler, Apache-2.0) and writes `bundle/<name>.bin` + `bundle/index.json` in the daemon's index shape. CI (`YosysHQ/setup-oss-cad-suite`) runs `tools/build.py`, the cocotb tests where present, then nfpm; `build-deb.yml` uploads the deb to the series release (`workflow_run` on CI success, same as fpgas.online-tt).

**Tech Stack:** Verilog, oss-cad-suite (yosys, nextpnr-ice40, icestorm, iverilog), cocotb 1.9 (pip), Python 3.11 `tools/`, nfpm, GitHub Actions. Apache-2.0.

**Spec:** design §8 (Component E), §5.3 (`index.json` consumed by the daemon: `{"demos": [{"name","title","author","description","docs_url","repo_url","clock_hz","pinout": {"ui_in": [8], "uo_out": [8], "uio": [8]}}]}`), §11 phase 2. Build flow verified from `TinyTapeout/tt-fpga-compiler` (`synth_ice40 -top tt_fpga_top -json`, `nextpnr-ice40 --up5k --package sg48 --pcf tt_fpga_fabricfox.pcf --pcf-allow-unconstrained`, `icepack`); the harness replaces `__tt_um_placeholder` with the project's `top_module`. Bitstreams are ~104,090 bytes; the daemon validates the `7E AA 99 7E` preamble within the first 64 bytes.

## Global Constraints

- New repo `fpgas-online/tinytapeout-fpga-demos` created with the `github-setup` skill (the controller does this before Task 1; Apache-2.0; default branch `main`; branch protection like the other fpgas-online repos; the tag ruleset allows only `vX.Y` series tags — the controller pushes `v0.0` on the root commit over SSH). Work in `.worktrees/`; every change via PR; CI green. Commit trailer:
  ```
  Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01UdRpsg6jY8PbcQxxX6txKE
  ```
- Demo set (phase 2): `tt_um_factory_test` (upstream TT factory test, Apache-2.0, attribution kept), `tt_um_counter_7seg` (7-segment counter on `uo_out`, 1 Hz tick from `ui_in` select), `tt_um_pwm_breathe` (breathing PWM on `uo_out[0..7]`), `tt_um_uart_hello` (sends "Hello from Tiny Tapeout FPGA\r\n" at 9600 baud on `uo_out[0]` every second at the default clock; `ui_in[0]` = retrigger), `tt_um_vga_pattern` (640×480@60 test pattern on the Tiny VGA PMOD pinout: `uo_out[0]`=R1,`[1]`=G1,`[2]`=B1,`[3]`=VSync,`[4]`=R0,`[5]`=G0,`[6]`=B0,`[7]`=HSync; `clock_hz: 25175000`). Every demo is a valid TT submission layout (`info.yaml` in the TT template schema, `src/`, `docs/info.md`).
- `index.json` field derivation: `name` = `project.top_module`; `title`, `author`, `description`, `clock_hz` from `info.yaml` (`clock_hz: 0` ⇒ `null`); `docs_url` = `https://github.com/fpgas-online/tinytapeout-fpga-demos/blob/main/demos/<name>/docs/info.md`; `repo_url` = `https://github.com/fpgas-online/tinytapeout-fpga-demos/tree/main/demos/<name>`; `pinout.ui_in[i]` = `pinout["ui[i]"]`, `uo_out[i]` = `pinout["uo[i]"]`, `uio[i]` = `pinout["uio[i]"]` (missing ⇒ `""`). Demos sorted by name. The bundle also includes `VERSION` (the deb version) for traceability.
- Deb: name `fpgas-online-tt-demos`, `arch: all`, `depends: fpgas-online-tt`, contents `bundle/*` → `/usr/share/fpgas-tt/demos/`; version from `packaging/deb-version.py` (copy from fpgas.online-tt verbatim); `build-deb.yml` and the series-release publish step copied from fpgas.online-tt (`gh release upload "$SERIES" dist/*.deb --clobber`).
- CI must finish in < 15 min: oss-cad-suite via `YosysHQ/setup-oss-cad-suite@v3`; cocotb tests run with iverilog for the demos that have `test/`.
- ISO dates; `uv run …` for Python; never `/tmp`.

---

## File structure

```
README.md, LICENSE (Apache-2.0), CLAUDE.md, .gitignore
harness/tt_fpga_top.v, harness/tt_fpga_fabricfox.pcf, harness/README.md (provenance)
demos/tt_um_factory_test/{info.yaml,src/project.v,docs/info.md,test/{Makefile,test.py,tb.v}}
demos/tt_um_counter_7seg/{info.yaml,src/project.v,docs/info.md,test/…}
demos/tt_um_pwm_breathe/{info.yaml,src/project.v,docs/info.md}
demos/tt_um_uart_hello/{info.yaml,src/project.v,docs/info.md,test/…}
demos/tt_um_vga_pattern/{info.yaml,src/project.v,src/hvsync_generator.v,docs/info.md}
tools/build.py          build all demos → bundle/ (idempotent; --only <name>; --skip-build to only regenerate index.json)
tools/test_build.py     unit tests for index derivation (pytest; no toolchain needed)
packaging/deb-version.py, nfpm.yaml
.github/workflows/ci.yml (lint: ruff on tools/; pytest tools/; build all demos; cocotb tests; nfpm deb artifact)
.github/workflows/build-deb.yml (workflow_run on CI success on main → upload deb to the series release)
pyproject.toml (uv; deps: pyyaml; dev: pytest, ruff, cocotb==1.9.*)
```

---

### Task 1: Repo skeleton, harness, build tool (TDD on the index derivation)

**Files:** everything except the demos and workflows.

- [ ] **Step 1: Skeleton** — `pyproject.toml`:
```toml
[project]
name = "tinytapeout-fpga-demos"
version = "0.0.0"
description = "Curated Tiny Tapeout demo designs built for the FabricFox FPGA breakout (fpgas.online)"
requires-python = ">=3.11"
license = "Apache-2.0"
dependencies = ["PyYAML>=6"]
[dependency-groups]
dev = ["pytest>=8", "ruff>=0.6", "cocotb==1.9.*", "pytest-cocotb>=0.1; python_version < '0'"]  # cocotb tests run via make, not pytest
[tool.ruff]
line-length = 120
[tool.pytest.ini_options]
testpaths = ["tools"]
```
(drop the `pytest-cocotb` line entirely if it causes resolution trouble — cocotb is driven by the demos' Makefiles.) `.gitignore`: `.venv/ bundle/ build/ dist/ .worktrees/ __pycache__/ *.json.bin sim_build/ results.xml`. `harness/tt_fpga_top.v` and `harness/tt_fpga_fabricfox.pcf` copied verbatim from TinyTapeout/tt-fpga-compiler `verilog/` (keep their SPDX headers; `harness/README.md` states the source commit URL and Apache-2.0).

- [ ] **Step 2: Failing tests** — `tools/test_build.py`:
```python
from pathlib import Path

import yaml

from tools import build

INFO = {
    "project": {"title": "Demo A", "author": "fpgas.online", "description": "First", "top_module": "tt_um_demo_a",
                "clock_hz": 1000, "source_files": ["project.v"]},
    "pinout": {"ui[0]": "a0", "ui[7]": "a7", "uo[0]": "o0", "uio[3]": "b3"},
}


def test_demo_entry_from_info():
    e = build.demo_entry(INFO)
    assert e["name"] == "tt_um_demo_a" and e["title"] == "Demo A" and e["clock_hz"] == 1000
    assert e["docs_url"].endswith("/demos/tt_um_demo_a/docs/info.md")
    assert e["repo_url"].endswith("/tree/main/demos/tt_um_demo_a")
    assert e["pinout"]["ui_in"] == ["a0", "", "", "", "", "", "", "a7"]
    assert e["pinout"]["uo_out"][0] == "o0" and e["pinout"]["uio"][3] == "b3" and len(e["pinout"]["uio"]) == 8


def test_clock_zero_is_null():
    info = {**INFO, "project": {**INFO["project"], "clock_hz": 0}}
    assert build.demo_entry(info)["clock_hz"] is None


def test_index_is_sorted_and_has_version(tmp_path):
    for n in ("tt_um_b", "tt_um_a"):
        d = tmp_path / "demos" / n
        (d / "src").mkdir(parents=True)
        info = {**INFO, "project": {**INFO["project"], "top_module": n}}
        (d / "info.yaml").write_text(yaml.safe_dump(info))
    out = tmp_path / "bundle"
    build.write_index(build.discover(tmp_path / "demos"), out, version="1.2.3")
    idx = __import__("json").loads((out / "index.json").read_text())
    assert [d["name"] for d in idx["demos"]] == ["tt_um_a", "tt_um_b"]
    assert (out / "VERSION").read_text().strip() == "1.2.3"


def test_commands_for_build(tmp_path):
    cmds = build.commands(tmp_path, "tt_um_x", [tmp_path / "project.v"])
    assert cmds[0][0] == "yosys" and "synth_ice40 -top tt_fpga_top -json" in " ".join(cmds[0])
    assert cmds[1][0] == "nextpnr-ice40" and "--up5k" in cmds[1] and "--package" in cmds[1] and "sg48" in cmds[1]
    assert cmds[2][0] == "icepack"
```

- [ ] **Step 3: Implement** — `tools/build.py` (`tools/__init__.py` empty):
```python
#!/usr/bin/env python3
"""Build every demo in demos/ for the FabricFox (iCE40UP5K) FPGA breakout and write bundle/.

Flow (from TinyTapeout/tt-fpga-compiler): the harness top `tt_fpga_top` instantiates the
project's top_module (placeholder __tt_um_placeholder); yosys synth_ice40 -> nextpnr-ice40
--up5k --package sg48 with the FabricFox pcf -> icepack -> <name>.bin. index.json is the
shape the fpgas-tt daemon reads (/usr/share/fpgas-tt/demos/index.json).
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT / "harness"
REPO_URL = "https://github.com/fpgas-online/tinytapeout-fpga-demos"
PLACEHOLDER = "__tt_um_placeholder"


def demo_entry(info: dict) -> dict:
    p, pin = info["project"], info.get("pinout", {})
    name = p["top_module"]
    def arr(prefix):  # noqa: E306
        return [str(pin.get(f"{prefix}[{i}]", "") or "") for i in range(8)]
    return {
        "name": name,
        "title": p.get("title", name),
        "author": p.get("author", ""),
        "description": p.get("description", ""),
        "docs_url": f"{REPO_URL}/blob/main/demos/{name}/docs/info.md",
        "repo_url": f"{REPO_URL}/tree/main/demos/{name}",
        "clock_hz": int(p["clock_hz"]) if p.get("clock_hz") else None,
        "pinout": {"ui_in": arr("ui"), "uo_out": arr("uo"), "uio": arr("uio")},
    }


def discover(demos_dir: Path) -> list[tuple[Path, dict]]:
    out = []
    for d in sorted(p for p in Path(demos_dir).iterdir() if (p / "info.yaml").exists()):
        with open(d / "info.yaml", encoding="utf-8") as f:
            out.append((d, yaml.safe_load(f)))
    return out


def commands(work: Path, top: str, sources: list[Path]) -> list[list[str]]:
    return [
        ["yosys", "-q", "-l", str(work / "yosys.log"), "-p", f"synth_ice40 -top tt_fpga_top -json {work / 'out.json'}",
         str(work / "tt_fpga_top.v"), *map(str, sources)],
        ["nextpnr-ice40", "-q", "--up5k", "--package", "sg48", "--pcf-allow-unconstrained", "--pcf", str(HARNESS / "tt_fpga_fabricfox.pcf"),
         "--json", str(work / "out.json"), "--asc", str(work / "out.asc")],
        ["icepack", str(work / "out.asc"), str(work / "out.bin")],
    ]


def build_one(demo_dir: Path, info: dict, out_dir: Path, work_root: Path) -> Path:
    name = info["project"]["top_module"]
    work = work_root / name
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    top = (HARNESS / "tt_fpga_top.v").read_text().replace(PLACEHOLDER, name)
    (work / "tt_fpga_top.v").write_text(top)
    sources = [demo_dir / "src" / s for s in info["project"]["source_files"]]
    for cmd in commands(work, name, sources):
        print("+", " ".join(cmd), flush=True)
        subprocess.run(cmd, check=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / f"{name}.bin"
    shutil.copyfile(work / "out.bin", dst)
    data = dst.read_bytes()
    assert b"\x7e\xaa\x99\x7e" in data[:68], f"{dst}: no iCE40 preamble"
    return dst


def write_index(demos: list[tuple[Path, dict]], out_dir: Path, version: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    entries = sorted((demo_entry(info) for _d, info in demos), key=lambda e: e["name"])
    (out_dir / "index.json").write_text(json.dumps({"demos": entries}, indent=2) + "\n")
    (out_dir / "VERSION").write_text(version + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demos", default=ROOT / "demos", type=Path)
    ap.add_argument("--out", default=ROOT / "bundle", type=Path)
    ap.add_argument("--work", default=ROOT / "build", type=Path)
    ap.add_argument("--only", action="append", default=[])
    ap.add_argument("--skip-build", action="store_true", help="only regenerate index.json/VERSION")
    ap.add_argument("--version", default="0.0.0")
    a = ap.parse_args(argv)
    demos = discover(a.demos)
    if a.only:
        demos = [(d, i) for d, i in demos if i["project"]["top_module"] in a.only]
    if not a.skip_build:
        for d, info in demos:
            build_one(d, info, a.out, a.work)
    write_index(discover(a.demos), a.out, a.version)
    print(f"bundle: {len(demos)} demo(s) -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 4:** `uv run pytest -q && uv run ruff check tools`; commit `feat: build tool + FabricFox harness` + trailer.

---

### Task 2: The five demos (each a TT-template project; cocotb for three)

For each demo: `info.yaml` (TT template schema), `src/project.v`, `docs/info.md` (what it does, how to test, pin table). Keep every module ≤ ~120 lines; all inputs/outputs as in the TT interface (`ui_in, uo_out, uio_in, uio_out, uio_oe, ena, clk, rst_n`); unused `uio_oe = 0`, `uio_out = 0`.

- [ ] **tt_um_factory_test** — verbatim upstream `test/tt_um_factory_test.v` from tt-fpga-compiler (header kept); `info.yaml` title "Tiny Tapeout Factory Test", author "Sylvain Munaut (Tiny Tapeout)", clock 0; pinout: ui[0] "counter/loopback select", uo "bit i of counter or loopback". cocotb test: with `ui_in[0]=1`, `uo_out` counts up each clock after reset; with `ui_in[0]=0`, `uo_out == uio_in`.
- [ ] **tt_um_counter_7seg** — 7-segment (common pinout of the TT 7-seg PMOD: `uo_out[0..6]` = a..g, `uo_out[7]` = dp) showing a hex digit that increments every `2^N` clocks where `ui_in[3:0]` selects N (0 ⇒ every clock), `ui_in[7]` = pause; `info.yaml` clock_hz 10 (so the default 10 Hz clock gives a visible count). cocotb: reset → digit 0 pattern (`7'b0111111`), after 16 ticks with N=0 → back to 0; pause holds.
- [ ] **tt_um_pwm_breathe** — 8 PWM channels on `uo_out`, each with a triangle-wave duty cycle phase-shifted by channel (a "breathing" bar); `ui_in[2:0]` speed divider; clock_hz 10000000. No cocotb (visual); a tiny iverilog smoke test that it elaborates is done by the build itself.
- [ ] **tt_um_uart_hello** — 8N1 UART TX at 9600 baud from a 1 MHz project clock (`clock_hz: 1000000`, baud divider 104), message "Hello from Tiny Tapeout FPGA\r\n" repeated every ~1 s; `uo_out[0]` = TX, `uo_out[1]` = TX busy; `ui_in[0]` rising edge sends now. cocotb: sample `uo_out[0]` at bit centres and decode the first 5 characters == "Hello".
- [ ] **tt_um_vga_pattern** — `hvsync_generator.v` (classic 640×480@60, from the TT VGA examples, Apache-2.0 attribution) + colour bars/moving gradient; Tiny VGA PMOD pinout as in Global Constraints; `clock_hz: 25175000`. No cocotb.

Each demo gets its `docs/info.md` (≥ 10 lines: what, how to use on the board page, pinout table) and pinout fully filled in `info.yaml`. Commit per demo (`feat(demos): tt_um_…`) + trailer.

- [ ] **Build check** — with oss-cad-suite on PATH (CI; locally `uvx`/`setup-oss-cad-suite` equivalent — if the toolchain is not available locally, the VM CI run is the gate): `uv run python tools/build.py` produces 5 `.bin` files of ~104 KB each + `index.json`; `python -c "import json; print([d['name'] for d in json.load(open('bundle/index.json'))['demos']])"`.

---

### Task 3: Packaging + CI + rolling release + apt

- [ ] **nfpm.yaml**:
```yaml
name: fpgas-online-tt-demos
arch: all
platform: linux
version: "${VERSION}"
maintainer: "fpgas.online <fpgas@fpgas.online>"
description: "Curated Tiny Tapeout demo bitstreams for the FPGA emulation boards (fpgas.online)"
homepage: https://github.com/fpgas-online/tinytapeout-fpga-demos
license: Apache-2.0
depends:
  - fpgas-online-tt
contents:
  - src: bundle/
    dst: /usr/share/fpgas-tt/demos/
```
- [ ] **`packaging/deb-version.py`** — copy from fpgas.online-tt (`git show origin/main:packaging/deb-version.py`), unchanged.
- [ ] **`.github/workflows/ci.yml`** — jobs: `lint` (ruff on `tools/`), `test` (pytest `tools/`), `build` (ubuntu-latest: `YosysHQ/setup-oss-cad-suite@v3`, `uv run python tools/build.py --version "$(uv run python packaging/deb-version.py)"`, run `make -C demos/<name>/test` for each demo with `test/` (cocotb via `uv run --with cocotb==1.9.* make …` or `pip install cocotb==1.9.*` into the runner's python), upload `bundle/` as artifact, `nfpm package -p deb -t dist/` with `VERSION` env, upload deb artifact).
- [ ] **`.github/workflows/build-deb.yml`** — copy from fpgas.online-tt; the deb job downloads oss-cad-suite, builds the bundle, runs nfpm, and on `workflow_run` success on `main` uploads `dist/*.deb` to the current `vX.Y` series release (`gh release create "$SERIES" --prerelease …` if missing, `gh release upload … --clobber`).
- [ ] **README.md** — what/why, how to add a demo (directory layout, `info.yaml`, run `tools/build.py --only …`), the build flow, release process (series tags human-pushed; rolling debs; apt repo), attribution.
- [ ] **apt repo** (separate small PR in `fpgas-online/apt`): add `"fpgas-online-tt-demos" = "fpgas-online/tinytapeout-fpga-demos"` to `tools/package_sources.toml`; after the first deb lands, `workflow_dispatch` `pull-debs.yml` with `force_update=true` and confirm `Packages` lists it.
- [ ] **Controller actions** (not the implementer): create the repo (github-setup skill), push `v0.0` series tag on the root commit over SSH, open PRs, merge on green, verify the release asset and the apt listing.

---

## Self-review

- Spec §8: one TT-template project per directory ✓ (factory_test, counter_7seg, pwm_breathe, uart_hello, vga_pattern; `wokwi_example`/KianV dropped — not buildable without extra tooling), CI oss-cad-suite build + cocotb where present + `bundle/index.json` + `.bin` + nfpm deb `arch: all` to `/usr/share/fpgas-tt/demos/` ✓, publish to apt ✓ (via the rolling-release pattern), updating = bump deb + re-run Pi play ✓ (documented in README).
- Index shape matches the daemon's loader (`demos` list; `pinout.ui_in/uo_out/uio` 8 strings) ✓.
- Placeholders: the Verilog for the demos is described by behaviour + tests rather than pasted in full (each is a small, well-known design; the implementer writes it and the cocotb tests + build gate it). Types consistent (`demo_entry`, `discover`, `commands`, `build_one`, `write_index`).
