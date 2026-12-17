"""Regression tests for the fork's jj workspace integration."""

from __future__ import annotations

import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from hermes_cli import kanban_db as kb
from hermes_cli import kanban_db_connect as kbc
from hermes_cli import kanban_db_workspace as kbw


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / ".jj" / "repo").mkdir(parents=True)
    return repo


def _task(repo: Path) -> SimpleNamespace:
    return SimpleNamespace(
        id="t_jjtest",
        title="jj workspace test",
        workspace_kind="jj",
        workspace_path=str(repo),
    )


@pytest.mark.parametrize(
    ("bookmarks", "expected_base"),
    [
        ("integration\n", "integration"),
        ("main\n", "main"),
        ("master\n", "master"),
        ("", "root()"),
    ],
)
def test_jj_workspace_add_pins_explicit_base_revision(
    tmp_path, monkeypatch, bookmarks, expected_base,
):
    """`jj workspace add` must not depend on jj's version-dependent default parent."""
    repo = _repo(tmp_path)
    commands = []

    def fake_run(cmd, **kwargs):
        commands.append(cmd)
        stdout = bookmarks if "bookmark" in cmd and "list" in cmd else ""
        return subprocess.CompletedProcess(cmd, 0, stdout=stdout, stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    assert kbw.resolve_workspace(_task(repo)) == repo.parent / "repo-jj-t_jjtest"

    add_cmd = next(cmd for cmd in commands if cmd[1:3] == ["workspace", "add"])
    assert add_cmd[add_cmd.index("-r") + 1] == expected_base


@pytest.fixture
def kanban_home(tmp_path, monkeypatch):
    home = tmp_path / ".hermes"
    home.mkdir()
    monkeypatch.setenv("HERMES_HOME", str(home))
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    kb.init_db()
    return home


def test_jj_notify_updates_result_and_registers_home_channel(kanban_home, monkeypatch):
    """The completion notifier writes through the late-bound kanban transaction helper."""
    conn = kbc.connect()
    try:
        task_id = kb.create_task(conn, title="jj notify", assignee="worker")
        monkeypatch.setenv("TELEGRAM_HOME_CHANNEL", "12345")
        monkeypatch.setenv("HERMES_PROFILE", "default")

        def fake_run(cmd, **kwargs):
            return subprocess.CompletedProcess(
                cmd, 0, stdout="file.py | 2 +-\n1 file changed\n", stderr="",
            )

        monkeypatch.setattr(subprocess, "run", fake_run)
        kbw._jj_notify(
            conn,
            task_id,
            "abcdef1234567890",
            outcome="integrated",
            bookmark="integration",
            main_repo=Path("/tmp/repo"),
            jj_bin="jj",
        )

        result = conn.execute("SELECT result FROM tasks WHERE id = ?", (task_id,)).fetchone()[0]
        assert "[jj integrated] abcdef12" in result
        assert "1 file changed" in result
        sub = conn.execute(
            "SELECT platform, chat_id, notifier_profile FROM kanban_notify_subs WHERE task_id = ?",
            (task_id,),
        ).fetchone()
        assert tuple(sub) == ("telegram", "12345", "default")
    finally:
        conn.close()
