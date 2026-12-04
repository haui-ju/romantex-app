import os
import subprocess
import sys

from .support import database_env


def _run_pytest(extra_env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    env = {
        **os.environ,
        "DB_PORT": "1",
        **{f"DB_{key.upper()}_PASSWORD": "x" for key in ("admin", "carga", "app", "sql_lector")},
        **extra_env,
    }
    return subprocess.run(
        [sys.executable, "-m", "pytest", "tests/schema", "-q", "-p", "no:cacheprovider"],
        cwd=database_env.BACKEND,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_missing_database_skips_integration_tests_by_default():
    result = _run_pytest({"REQUIRE_DATABASE": ""})
    assert result.returncode == 0, result.stdout + result.stderr
    assert "skipped" in result.stdout


def test_missing_database_fails_the_session_when_required():
    result = _run_pytest({"REQUIRE_DATABASE": "1"})
    assert result.returncode != 0
    assert "REQUIRE_DATABASE=1" in result.stdout + result.stderr
