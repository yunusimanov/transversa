from __future__ import annotations

import pytest

from transversa import __version__
from transversa.cli import main


@pytest.fixture
def files(tmp_path):
    h = tmp_path / "h.txt"
    h.write_text("a b\nb c\nc d\n")
    tr = tmp_path / "tr.txt"
    tr.write_text("a c\nb c\nb d\n")
    partial = tmp_path / "partial.txt"
    partial.write_text("a c\nb c\n")
    extra = tmp_path / "extra.txt"
    extra.write_text("a c\nb c\nb d\na b c\n")
    triangle = tmp_path / "triangle.txt"
    triangle.write_text("x y\ny z\nx z\n")
    graph = tmp_path / "g.txt"
    graph.write_text("1 2\n2 3\n3 4  # path\n5\n")
    cycle = tmp_path / "c.txt"
    cycle.write_text("1 2\n2 3\n3 4\n4 1\n")
    sun = tmp_path / "sun.txt"
    sun.write_text("c0 c1\nc1 c2\nc0 c2\ns0 c0\ns0 c1\ns1 c1\ns1 c2\ns2 c2\ns2 c0\n")
    bad = tmp_path / "bad.txt"
    bad.write_text("1 2 3\n")
    return {p.stem: str(p) for p in tmp_path.iterdir()}


def test_dualize(files, capsys):
    assert main(["dualize", files["h"]]) == 0
    assert capsys.readouterr().out.splitlines() == ["a c", "b c", "b d"]
    assert main(["dualize", files["h"], "--algorithm", "fk", "--limit", "1"]) == 0
    assert len(capsys.readouterr().out.splitlines()) == 1
    assert main(["dualize", files["h"], "--count"]) == 0
    assert capsys.readouterr().out.strip() == "3"


def test_dual_check(files, capsys):
    assert main(["dual-check", files["h"], files["tr"]]) == 0
    assert capsys.readouterr().out.strip() == "dual"
    assert main(["dual-check", files["h"], files["partial"]]) == 1
    assert "missing minimal transversal b d" in capsys.readouterr().out
    assert main(["dual-check", files["h"], files["extra"]]) == 1
    assert "extra edge a b c" in capsys.readouterr().out


def test_dominate(files, capsys):
    assert main(["dominate", files["g"]]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert "2 3 5" in lines
    assert main(["dominate", files["g"], "--polynomial"]) == 0
    assert capsys.readouterr().out.strip().startswith("x^5")
    assert main(["dominate", files["g"], "--count"]) == 0
    assert capsys.readouterr().out.strip() == str(len(lines))


def test_recognize(files, capsys):
    assert main(["recognize", files["h"], "--class", "beta-acyclic"]) == 0
    assert "elimination order" in capsys.readouterr().out
    assert main(["recognize", files["triangle"], "--class", "beta-acyclic"]) == 1
    assert "beta-cycle" in capsys.readouterr().out
    assert main(["recognize", files["g"], "--class", "chordal"]) == 0
    assert "perfect elimination" in capsys.readouterr().out
    assert main(["recognize", files["c"], "--class", "chordal"]) == 1
    assert "hole" in capsys.readouterr().out
    assert main(["recognize", files["g"], "--class", "strongly-chordal"]) == 0
    assert "simple elimination" in capsys.readouterr().out
    assert main(["recognize", files["c"], "--class", "strongly-chordal"]) == 1
    assert "hole" in capsys.readouterr().out
    assert main(["recognize", files["sun"], "--class", "strongly-chordal"]) == 1
    assert "neighbourhood beta-cycle" in capsys.readouterr().out


def test_errors(files, capsys):
    assert main(["dominate", files["bad"]]) == 2
    assert "expected" in capsys.readouterr().err
    assert main(["dualize", "/nonexistent/file.txt"]) == 2


def test_version(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert __version__ in capsys.readouterr().out
