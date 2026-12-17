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


def test_jj_main_repo_path_accepts_creation_and_dispatch_forms(tmp_path):
    """jj CLI verbs must work before dispatch and after workspace-path rewrite."""
    from hermes_cli.kanban import _jj_main_repo_path

    repo = tmp_path / "repo"
    workspace = tmp_path / "repo-jj-t_jjtest"
    assert _jj_main_repo_path(str(repo), "t_jjtest") == repo
    assert _jj_main_repo_path(str(workspace), "t_jjtest") == repo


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


def _revset(cmd: list[str]) -> str:
    return cmd[cmd.index("-r") + 1] if "-r" in cmd else ""


def test_jj_workspace_fast_forwards_integration_behind_trunk(tmp_path, monkeypatch):
    """A behind-only integration bookmark moves to trunk before workspace creation."""
    repo = _repo(tmp_path)
    commands = []

    def fake_run(cmd, **kwargs):
        commands.append(cmd)
        stdout = ""
        if "bookmark" in cmd and "list" in cmd:
            stdout = "integration\nmain\n"
        elif "log" in cmd and _revset(cmd) == "integration..main":
            stdout = "x\n"
        return subprocess.CompletedProcess(cmd, 0, stdout=stdout, stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    assert kbw.resolve_workspace(_task(repo)) == repo.parent / "repo-jj-t_jjtest"

    set_cmd = next(cmd for cmd in commands if cmd[1:4] == ["bookmark", "set", "integration"])
    assert set_cmd[set_cmd.index("-r") + 1] == "main"
    assert not any("rebase" in cmd for cmd in commands)
    add_cmd = next(cmd for cmd in commands if cmd[1:3] == ["workspace", "add"])
    assert add_cmd[add_cmd.index("-r") + 1] == "integration"


def test_jj_workspace_rebases_independent_integration_stack(tmp_path, monkeypatch):
    """An integration stack with its own commits is rebased onto the advanced trunk."""
    repo = _repo(tmp_path)
    commands = []

    def fake_run(cmd, **kwargs):
        commands.append(cmd)
        stdout = ""
        if "bookmark" in cmd and "list" in cmd:
            stdout = "integration\nmain\n"
        elif "log" in cmd:
            revset = _revset(cmd)
            if revset == "integration..main":
                stdout = "x\n"
            elif revset in {"roots(::integration ~ ::main)", "integration"}:
                stdout = "changeabc\n"
        return subprocess.CompletedProcess(cmd, 0, stdout=stdout, stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    assert kbw.resolve_workspace(_task(repo)) == repo.parent / "repo-jj-t_jjtest"

    rebase_cmd = next(cmd for cmd in commands if "rebase" in cmd)
    assert rebase_cmd[rebase_cmd.index("-s") + 1] == "roots(::integration ~ ::main)"
    assert rebase_cmd[rebase_cmd.index("-d") + 1] == "main"
    set_cmd = next(cmd for cmd in commands if cmd[1:4] == ["bookmark", "set", "integration"])
    assert set_cmd[set_cmd.index("-r") + 1] == "changeabc"
    assert commands.index(set_cmd) > commands.index(rebase_cmd)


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


def _cleanup_commands_with_fake_jj(tmp_path, kanban_home, monkeypatch, *, squash_rc=0):
    """Run jj cleanup against a fake two-commit branch and return the jj argv sequence."""
    repo = tmp_path / "repo"
    (repo / ".jj" / "repo").mkdir(parents=True)
    conn = kbc.connect()
    try:
        task_id = kb.create_task(
            conn, title="multi commit work", workspace_kind="jj", workspace_path=str(repo),
        )
        ws = repo.parent / f"repo-jj-{task_id}"
        ws.mkdir()
        kbw.set_workspace_path(conn, task_id, ws)
        commands = []

        def fake_run(cmd, **kwargs):
            commands.append(cmd)
            stdout = ""
            if "bookmark" in cmd and "list" in cmd:
                stdout = "integration\nmain\n"
            elif "log" in cmd:
                revset = _revset(cmd)
                if revset == f"{ws.name}@":
                    stdout = "tip\n"
                elif revset == "integration..tip":
                    stdout = "tip false\nmid false\n"
                elif revset == "tip":
                    stdout = "false\n"
            rc = squash_rc if "squash" in cmd else 0
            return subprocess.CompletedProcess(cmd, rc, stdout=stdout, stderr="squash failed" if rc else "")

        monkeypatch.setattr(subprocess, "run", fake_run)
        kbw._cleanup_workspace(conn, task_id)
        return commands, ws
    finally:
        conn.close()


def test_jj_cleanup_squashes_whole_workspace_branch_before_rebase(
    tmp_path, kanban_home, monkeypatch,
):
    """A `jj new` chain is integrated as one commit; the tip never travels alone."""
    commands, ws = _cleanup_commands_with_fake_jj(tmp_path, kanban_home, monkeypatch)

    branch_log = next(cmd for cmd in commands if "integration..tip" in cmd)
    assert 'change_id ++ " " ++ empty ++ "\\n"' in branch_log
    squash_cmd = next(cmd for cmd in commands if "squash" in cmd)
    assert squash_cmd[squash_cmd.index("--from") + 1] == "mid"
    assert squash_cmd[squash_cmd.index("--into") + 1] == "tip"
    assert "--use-destination-message" in squash_cmd
    rebase_cmd = next(cmd for cmd in commands if "rebase" in cmd)
    assert commands.index(squash_cmd) < commands.index(rebase_cmd)
    bookmark_cmd = next(cmd for cmd in commands if cmd[1:4] == ["bookmark", "set", "integration"])
    assert bookmark_cmd[bookmark_cmd.index("-r") + 1] == "tip"
    assert not ws.exists()


def test_jj_cleanup_does_not_rebase_tip_when_squash_fails(tmp_path, kanban_home, monkeypatch):
    """A failed squash must not advance a tip that is missing intermediate work."""
    commands, ws = _cleanup_commands_with_fake_jj(tmp_path, kanban_home, monkeypatch, squash_rc=1)

    assert any("squash" in cmd for cmd in commands)
    assert not any("rebase" in cmd for cmd in commands)
    assert not any(cmd[1:4] == ["bookmark", "set", "integration"] for cmd in commands)
    assert not ws.exists()
