from expense_tracker.cli import main


def test_add_and_list(data_file, capsys):
    assert main(["add", "12.50", "-c", "food", "-d", "Lunch"]) == 0
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "Lunch" in out and "12.50" in out


def test_invalid_amount_returns_2(data_file, capsys):
    assert main(["add", "-5", "-d", "bad"]) == 2
    assert "amount" in capsys.readouterr().err.lower()


def test_summary_totals(data_file, capsys):
    main(["add", "10", "-c", "food", "-d", "a"])
    main(["add", "5.50", "-c", "food", "-d", "b"])
    capsys.readouterr()
    main(["summary"])
    assert "15.50" in capsys.readouterr().out


def test_delete_unknown_id_returns_1(data_file, capsys):
    assert main(["delete", "nope"]) == 1
    assert "no expense" in capsys.readouterr().err


def test_corrupted_file_gives_clean_error(data_file, capsys):
    data_file.write_text("garbage")
    assert main(["list"]) == 1
    assert "corrupted" in capsys.readouterr().err