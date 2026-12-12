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
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT / "harness"
REPO_URL = "https://github.com/fpgas-online/tinytapeout-fpga-demos"
PLACEHOLDER = "__tt_um_placeholder"
NAME_RE = re.compile(r"[a-z0-9_]{1,40}")
MAX_BITSTREAM_BYTES = 262144  # iCE40UP5K SPI flash image budget
MAX_CAMERA_CHARS = 200  # the line stands on a small card


def demo_entry(info: dict) -> dict:
    p, pin = info["project"], info.get("pinout", {})
    name = p["top_module"]
    camera = info.get("camera")  # ours, not in Tiny Tapeout's schema
    assert isinstance(camera, str) and camera.strip(), f"{name}: info.yaml has no `camera` line (what a visitor sees)"
    assert len(camera.strip()) <= MAX_CAMERA_CHARS, f"{name}: the `camera` line is over {MAX_CAMERA_CHARS} characters"

    def arr(prefix):
        return [str(pin.get(f"{prefix}[{i}]", "") or "") for i in range(8)]

    return {
        "name": name,
        "title": p.get("title", name),
        "author": p.get("author", ""),
        "description": p.get("description", ""),
        "camera": camera.strip(),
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


def commands(work: Path, sources: list[Path], freq_mhz: float | None = None) -> list[list[str]]:
    nextpnr = ["nextpnr-ice40", "--up5k", "--package", "sg48", "--pcf-allow-unconstrained",
               "--pcf", str(HARNESS / "tt_fpga_fabricfox.pcf"),
               "--json", str(work / "out.json"), "--asc", str(work / "out.asc")]
    if freq_mhz:  # target frequency, so the Fmax/timing report in the (non -q) log is meaningful
        nextpnr += ["--freq", str(freq_mhz)]
    return [
        ["yosys", "-q", "-l", str(work / "yosys.log"), "-p", f"synth_ice40 -top tt_fpga_top -json {work / 'out.json'}",
         str(work / "tt_fpga_top.v"), *map(str, sources)],
        nextpnr,
        ["icepack", str(work / "out.asc"), str(work / "out.bin")],
    ]


def build_one(demo_dir: Path, info: dict, out_dir: Path, work_root: Path) -> Path:
    name = info["project"]["top_module"]
    assert NAME_RE.fullmatch(name), f"bad top_module {name!r}: must match {NAME_RE.pattern!r}"
    work = work_root / name
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    top = (HARNESS / "tt_fpga_top.v").read_text().replace(PLACEHOLDER, name)
    (work / "tt_fpga_top.v").write_text(top)
    sources = [demo_dir / "src" / s for s in info["project"]["source_files"]]
    clock_hz = info["project"].get("clock_hz")
    freq_mhz = clock_hz / 1_000_000 if clock_hz else None
    for cmd in commands(work, sources, freq_mhz):
        print("+", " ".join(cmd), flush=True)
        subprocess.run(cmd, check=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / f"{name}.bin"
    shutil.copyfile(work / "out.bin", dst)
    data = dst.read_bytes()
    assert b"\x7e\xaa\x99\x7e" in data[:68], f"{dst}: no iCE40 preamble"
    assert len(data) <= MAX_BITSTREAM_BYTES, f"{dst}: {len(data)} bytes > {MAX_BITSTREAM_BYTES} byte budget"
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
    # index.json must describe exactly what's in bundle/: reuse the (possibly --only
    # filtered) `demos` list rather than re-discovering everything under --demos.
    write_index(demos, a.out, a.version)
    print(f"bundle: {len(demos)} demo(s) -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
