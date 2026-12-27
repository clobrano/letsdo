from datetime import datetime
from unittest.mock import patch

from docopt import docopt

import app
import cli
from tasks import Task


def test_detailed_report_includes_running_task(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setattr(app, "RAFFAELLO", None)
    assert Task("morning review", start_str="2024-08-21 08:33").start()

    with patch.object(app, "datetime", wraps=datetime) as clock:
        clock.now.return_value = datetime(2024, 8, 21, 10, 2)
        app.do_report(docopt(cli.__doc__, argv=["see", "--detailed", "--ascii"]))

    report = capsys.readouterr().out
    assert report.count("morning review") == 1
    assert "08:33 -> 10:02" in report
    assert "1h 29m" in report
    assert Task.get_running().name == "morning review"
