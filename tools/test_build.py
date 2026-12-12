import pytest
import yaml

from tools import build

INFO = {
    "project": {"title": "Demo A", "author": "fpgas.online", "description": "First", "top_module": "tt_um_demo_a",
                "clock_hz": 1000, "source_files": ["project.v"]},
    "camera": "A digit counts.",
    "pinout": {"ui[0]": "a0", "ui[7]": "a7", "uo[0]": "o0", "uio[3]": "b3"},
}


def test_demo_entry_from_info():
    e = build.demo_entry(INFO)
    assert e["name"] == "tt_um_demo_a" and e["title"] == "Demo A" and e["clock_hz"] == 1000
    assert e["docs_url"].endswith("/demos/tt_um_demo_a/docs/info.md")
    assert e["repo_url"].endswith("/tree/main/demos/tt_um_demo_a")
    assert e["pinout"]["ui_in"] == ["a0", "", "", "", "", "", "", "a7"]
    assert e["pinout"]["uo_out"][0] == "o0" and e["pinout"]["uio"][3] == "b3" and len(e["pinout"]["uio"]) == 8


def test_the_camera_line_is_in_the_entry():
    assert build.demo_entry(INFO)["camera"] == "A digit counts."


@pytest.mark.parametrize("camera", [None, "", "  ", 5, "x" * (build.MAX_CAMERA_CHARS + 1)])
def test_a_demo_without_a_usable_camera_line_is_refused(camera):
    with pytest.raises(AssertionError, match="tt_um_demo_a.*camera"):
        build.demo_entry({**INFO, "camera": camera})


def test_every_demo_here_has_a_camera_line():
    for _dir, info in build.discover(build.ROOT / "demos"):
        assert build.demo_entry(info)["camera"]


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
    cmds = build.commands(tmp_path, [tmp_path / "project.v"])
    assert cmds[0][0] == "yosys" and "synth_ice40 -top tt_fpga_top -json" in " ".join(cmds[0])
    assert cmds[1][0] == "nextpnr-ice40" and "--up5k" in cmds[1] and "--package" in cmds[1] and "sg48" in cmds[1]
    assert "--freq" not in cmds[1]
    assert cmds[2][0] == "icepack"


def test_commands_includes_freq_when_given(tmp_path):
    cmds = build.commands(tmp_path, [tmp_path / "project.v"], freq_mhz=10.0)
    assert "--freq" in cmds[1] and "10.0" in cmds[1]


def test_build_one_rejects_bad_top_module_name(tmp_path):
    info = {**INFO, "project": {**INFO["project"], "top_module": "Not-A-Valid-Name!"}}
    with pytest.raises(AssertionError):
        build.build_one(tmp_path, info, tmp_path / "bundle", tmp_path / "build")


def test_only_filters_the_written_index(tmp_path):
    for n in ("tt_um_b", "tt_um_a"):
        d = tmp_path / "demos" / n
        (d / "src").mkdir(parents=True)
        info = {**INFO, "project": {**INFO["project"], "top_module": n}}
        (d / "info.yaml").write_text(yaml.safe_dump(info))
    demos = build.discover(tmp_path / "demos")
    filtered = [(d, i) for d, i in demos if i["project"]["top_module"] == "tt_um_b"]
    out = tmp_path / "bundle"
    build.write_index(filtered, out, version="1.2.3")
    idx = __import__("json").loads((out / "index.json").read_text())
    assert [d["name"] for d in idx["demos"]] == ["tt_um_b"]
