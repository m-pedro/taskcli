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
