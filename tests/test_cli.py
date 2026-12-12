import json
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
    db = str(tmp_path / "tasks.json")

    assert main(["--db", db, "list", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == []

    main(["--db", db, "add", "Alpha"])
    main(["--db", db, "add", "Beta", "-p", "high", "-d", "2026-12-31"])
    main(["--db", db, "done", "1"])
    capsys.readouterr()

    assert main(["--db", db, "list", "--pending", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data == [
        {"id": 2, "title": "Beta", "done": False, "priority": "high", "due": "2026-12-31"}
    ]


def test_ansi_color_and_no_color_flag(tmp_path: Path, capsys, monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    db = str(tmp_path / "tasks.json")

    main(["--db", db, "add", "Color check"])
    colored_out = capsys.readouterr().out
    assert "\033[32m" in colored_out

    main(["--db", db, "--no-color", "list"])
    plain_out = capsys.readouterr().out
    assert "\033[" not in plain_out
    assert "[ ] 1: [MED] Color check" in plain_out


def test_priority_due_dates_and_search(tmp_path: Path, capsys):
    db = str(tmp_path / "tasks.json")

    assert main(["--db", db, "add", "Deploy API", "-p", "high", "-d", "2026-12-20"]) == 0
    assert main(["--db", db, "add", "Clean desk", "-p", "low"]) == 0
    assert main(["--db", db, "add", "Bad date", "-d", "2026-99-99"]) == 1
    capsys.readouterr()

    assert main(["--db", db, "--no-color", "list", "-p", "high"]) == 0
    high_out = capsys.readouterr().out
    assert "[HIGH] Deploy API (due: 2026-12-20)" in high_out
    assert "Clean desk" not in high_out

    assert main(["--db", db, "--no-color", "search", "api"]) == 0
    search_out = capsys.readouterr().out
    assert "Deploy API" in search_out
    assert "Clean desk" not in search_out


def test_edit_undo_and_clear(tmp_path: Path, capsys):
    db = str(tmp_path / "tasks.json")

    main(["--db", db, "add", "Draft post", "-p", "low", "-d", "2026-12-25"])
    main(["--db", db, "add", "Ship release", "-p", "high"])
    capsys.readouterr()

    # Edit title, priority, and clear due date
    assert main(["--db", db, "edit", "1"]) == 1  # no fields supplied
    assert main(["--db", db, "edit", "1", "-t", "Publish post", "-p", "high", "--clear-due"]) == 0
    assert main(["--db", db, "edit", "99", "-t", "Missing"]) == 1
    capsys.readouterr()

    main(["--db", db, "list", "--json"])
    items = json.loads(capsys.readouterr().out)
    assert items[0]["title"] == "Publish post"
    assert items[0]["priority"] == "high"
    assert items[0]["due"] is None

    # Complete then undo
    assert main(["--db", db, "done", "1"]) == 0
    assert main(["--db", db, "undo", "1"]) == 0
    assert main(["--db", db, "undo", "99"]) == 1
    capsys.readouterr()

    main(["--db", db, "list", "--json"])
    assert json.loads(capsys.readouterr().out)[0]["done"] is False

    # Clear completed only, then clear all
    main(["--db", db, "done", "2"])
    capsys.readouterr()
    assert main(["--db", db, "clear"]) == 0
    assert "Cleared 1 task(s)." in capsys.readouterr().out

    assert main(["--db", db, "clear", "--all"]) == 0
    assert "Cleared 1 task(s)." in capsys.readouterr().out
