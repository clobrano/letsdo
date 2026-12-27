import re
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from docopt import docopt

import app
import cli


def report(*args):
    options = docopt(cli.__doc__, argv=["see", *args, "--detailed"])
    options["<query>"] = " ".join(options["<query>"])
    tasks = [
        SimpleNamespace(name="Review", last_end_date="2023-04-01"),
        SimpleNamespace(name="Build", last_end_date="2023-04-08"),
    ]
    get_tasks = patch.object(app, "get_tasks", lambda cond: list(filter(cond, tasks)))
    with get_tasks, patch.object(app, "report_task") as show:
        pattern = re.compile(options["--regex"]) if options["--regex"] else None
        app.do_report(options, pattern)
        return [task.name for task in show.call_args[0][0]]


def test_regex_filters_by_date_or_name():
    assert report("--regex=^2023-04-0[1-7]$") == ["Review"]
    assert report("--regex=^Bu.*d$") == ["Build"]


def test_regex_combines_with_literal_query():
    assert report("Review", "--regex=Build") == []
    assert report("Review", "--regex=2023") == ["Review"]
    assert report("B.*d") == []
    assert report("Review") == ["Review"]
    assert report("2023-04-08", "--regex=Build") == ["Build"]


def test_invalid_regex(capsys, monkeypatch):
    monkeypatch.setattr("sys.argv", ["lets", "see", "--regex=["])
    assert cli.main() == 1
    assert "Invalid regular expression" in capsys.readouterr().err
