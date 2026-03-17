"""Tests for the race framework and supporting modules."""

import os
import sys
from pathlib import Path
from unittest.mock import patch

# Ensure the worktree root is on sys.path
WORKTREE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORKTREE_ROOT))

from race import _extract_code, basic_score, discover_worktrees, RACE_TASKS, load_env


class TestExtractCode:
    """Test that _extract_code strips markdown fences."""

    def test_strips_python_fences(self):
        text = "```python\nprint('hello')\n```"
        assert _extract_code(text) == "print('hello')"

    def test_strips_plain_fences(self):
        text = "```\nx = 1\n```"
        assert _extract_code(text) == "x = 1"

    def test_no_fences_unchanged(self):
        text = "x = 1\ny = 2"
        assert _extract_code(text) == "x = 1\ny = 2"

    def test_strips_surrounding_whitespace(self):
        text = "\n\n```python\ncode()\n```\n\n"
        assert _extract_code(text) == "code()"

    def test_multiline_code(self):
        text = "```python\ndef foo():\n    return 42\n```"
        result = _extract_code(text)
        assert "def foo():" in result
        assert "return 42" in result


class TestBasicScore:
    """Test that basic_score returns expected structure."""

    def test_returns_required_keys(self):
        code = "x = 1\n"
        validation = {"passed": True, "stdout": "OK", "stderr": ""}
        result = basic_score(code, validation, ["correctness"])
        assert "syntax_valid" in result
        assert "total" in result
        assert "loc" in result

    def test_syntax_valid_score_when_passed(self):
        code = "x = 1\n"
        validation = {"passed": True, "stdout": "", "stderr": ""}
        result = basic_score(code, validation, [])
        assert result["syntax_valid"] == 10

    def test_syntax_valid_score_when_failed(self):
        code = "x = 1\n"
        validation = {"passed": False, "stdout": "", "stderr": "error"}
        result = basic_score(code, validation, [])
        assert result["syntax_valid"] == 0

    def test_error_handling_detected(self):
        code = "try:\n    x()\nexcept Exception:\n    pass\n"
        validation = {"passed": True, "stdout": "", "stderr": ""}
        result = basic_score(code, validation, [])
        assert result["error_handling"] == 1

    def test_loc_count(self):
        code = "a = 1\nb = 2\nc = 3\n"
        validation = {"passed": True, "stdout": "", "stderr": ""}
        result = basic_score(code, validation, [])
        assert result["loc"] == 3


class TestDiscoverWorktrees:
    """Test that discover_worktrees returns a dict."""

    def test_returns_dict(self):
        result = discover_worktrees()
        assert isinstance(result, dict)

    def test_excludes_main(self):
        result = discover_worktrees()
        assert "main" not in result


class TestRaceTasks:
    """Test that RACE_TASKS has expected keys."""

    def test_has_auth_service(self):
        assert "auth_service" in RACE_TASKS

    def test_has_fleet_router(self):
        assert "fleet_router" in RACE_TASKS

    def test_has_task_dag(self):
        assert "task_dag" in RACE_TASKS

    def test_has_nats_handler(self):
        assert "nats_handler" in RACE_TASKS

    def test_tasks_have_required_fields(self):
        required_fields = {"name", "filename", "prompt", "validate", "criteria"}
        for task_id, task in RACE_TASKS.items():
            assert required_fields.issubset(task.keys()), (
                f"Task '{task_id}' missing fields: {required_fields - task.keys()}"
            )


class TestLoadEnv:
    """Test that load_env handles missing .env gracefully."""

    def test_missing_env_file_no_error(self, tmp_path):
        """load_env should not raise when .env does not exist."""
        import race
        original = race.REPO_ROOT
        try:
            race.REPO_ROOT = tmp_path  # tmp_path has no .env
            load_env()  # should not raise
        finally:
            race.REPO_ROOT = original

    def test_loads_valid_env_file(self, tmp_path):
        """load_env should set env vars from a valid .env file."""
        import race
        original = race.REPO_ROOT
        env_file = tmp_path / ".env"
        env_file.write_text("TEST_RACE_VAR=hello123\n")
        try:
            race.REPO_ROOT = tmp_path
            os.environ.pop("TEST_RACE_VAR", None)
            load_env()
            assert os.environ.get("TEST_RACE_VAR") == "hello123"
        finally:
            race.REPO_ROOT = original
            os.environ.pop("TEST_RACE_VAR", None)
