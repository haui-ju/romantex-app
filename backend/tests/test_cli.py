import pytest

from app.loader.__main__ import HELP, build_parser
from app.loader.steps import Step


def test_lists_the_six_steps(capsys):
    build_parser().print_help()
    help_text = capsys.readouterr().out
    assert len(HELP) == 6
    assert all(step.value in help_text for step in Step)


def test_force_exists_only_in_reembed():
    parser = build_parser()
    assert parser.parse_args(["reembed", "--force"]).force is True
    assert parser.parse_args(["reembed"]).force is False
    with pytest.raises(SystemExit):
        parser.parse_args(["todo", "--force"])
