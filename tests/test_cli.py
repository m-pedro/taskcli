from pathlib import Path

from taskcli.cli import main


def test_add_list_complete_and_delete(tmp_path: Path, capsys):
    db = str(tmp_path / "tasks.json")

    assert main(["--db", db, "add", "Write CLI"]) == 0
    assert main(["--db", db, "add", "Push to GitHub"]) == 0
    capsys.readouterr()

    assert main(["--db", db, "done", "1"]) == 0
    assert "Completed [1]" in capsys.readouterr().out

    assert main(["--db", db, "list", "--pending"]) == 0
    out = capsys.readouterr().out
    assert "Push to GitHub" in out
    assert "Write CLI" not in out

    assert main(["--db", db, "delete", "2"]) == 0
    assert main(["--db", db, "delete", "99"]) == 1


def test_list_json_output(tmp_path: Path, capsys):
    import json

    db = str(tmp_path / "tasks.json")

    assert main(["--db", db, "list", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == []

    main(["--db", db, "add", "Alpha"])
    main(["--db", db, "add", "Beta"])
    main(["--db", db, "done", "1"])
    capsys.readouterr()

    assert main(["--db", db, "list", "--pending", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data == [{"id": 2, "title": "Beta", "done": False}]


def test_ansi_color_and_no_color_flag(tmp_path: Path, capsys, monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    db = str(tmp_path / "tasks.json")

    main(["--db", db, "add", "Color check"])
    colored_out = capsys.readouterr().out
    assert "\033[32m" in colored_out

    main(["--db", db, "--no-color", "list"])
    plain_out = capsys.readouterr().out
    assert "\033[" not in plain_out
    assert "[ ] 1: Color check" in plain_out
