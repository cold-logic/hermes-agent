"""Regression tests: primary adapter creation/reconnect binds primary secret scope in multiplex mode.

When ``multiplex_profiles`` is active, plugin adapters that call
``agent.secret_scope.get_secret(...)`` inside ``validate_config`` or
``adapter_factory`` (for example ``fluxer-platform`` reading
``FLUXER_BOT_TOKEN``) raise ``UnscopedSecretError`` unless the caller entered
``_async_profile_runtime_scope(primary_home)``.

``_hot_start_primary_platforms`` already entered that scope, while boot's direct
call to ``_prepare_primary_adapter`` and the reconnect watcher's
``_reconnect_failed_platform`` did not.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from agent import secret_scope as ss
from gateway.config import PlatformConfig
from gateway.platform_registry import PlatformEntry, platform_registry
from gateway.run_adapters import GatewayAdapterLifecycleMixin
from gateway.run_platform_reconcile import BuildPrint, GatewayPlatformReconcileMixin


class _FakeRunner(GatewayPlatformReconcileMixin, GatewayAdapterLifecycleMixin):
    def __init__(self, primary_home: Path, multiplex: bool = True) -> None:
        self._primary_home = primary_home
        self._multiplex = multiplex
        self.config = SimpleNamespace(
            platforms={},
            multiplex_profiles=multiplex,
            group_sessions_per_user=False,
            thread_sessions_per_user=False,
            platform_config={},
        )
        self._primary_build_prints = {}
        self._failed_platforms = {}
        self._platform_lock_takeover_on_start = False
        self.wired = []
        self.unavailable = []

    def _multiplex_on(self) -> bool:
        return self._multiplex

    def _primary_platform_home(self) -> Path:
        return self._primary_home

    def _get_executor(self):
        return None

    async def _run_in_executor_with_context(self, func, *args):
        import contextvars
        ctx = contextvars.copy_context()
        return await asyncio.get_running_loop().run_in_executor(None, ctx.run, func, *args)

    def _wire_adapter_handlers(self, adapter) -> None:
        self.wired.append(adapter)

    def _mark_adapter_unavailable(self, name, platform, *, retrying, needs_attention) -> None:
        self.unavailable.append((name, retrying, needs_attention))

    def _adapter_may_heal(self, platform, platform_config, requirements_met=True) -> bool:
        return False

    def _flag_reconnect_needs_attention(self, platform, info, now) -> None:
        pass

    def _drop_from_reconnect_queue(self, platform, reason) -> None:
        self._failed_platforms.pop(platform, None)

    def _update_platform_runtime_status(self, *args, **kwargs) -> None:
        pass

    async def _connect_adapter_with_timeout(self, adapter, platform, **kwargs) -> bool:
        self.connect_secret = ss.get_secret("TEST_PRIMARY_TOKEN") if self._multiplex else None
        return True

    async def _install_reconnected_adapter(self, platform, adapter) -> None:
        self.reconnected = (platform, adapter)


@pytest.fixture
def _primary_home_with_secret(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    home = tmp_path / "primary"
    home.mkdir()
    (home / ".env").write_text("TEST_PRIMARY_TOKEN=from-primary-dotenv\n", encoding="utf-8")
    monkeypatch.delenv("TEST_PRIMARY_TOKEN", raising=False)
    monkeypatch.setenv("HERMES_HOME", str(home))
    return home


@pytest.fixture(autouse=True)
def _reset_multiplex_state():
    ss.set_multiplex_active(False)
    tok = ss.set_secret_scope(None)
    yield
    ss.reset_secret_scope(tok)
    ss.set_multiplex_active(False)


def _register_fake_platform(monkeypatch: pytest.MonkeyPatch, name: str, observed: list[tuple[str, str]]):
    def validate_config(cfg) -> bool:
        observed.append(("validate", ss.get_secret("TEST_PRIMARY_TOKEN")))
        return True

    def factory(cfg):
        token = ss.get_secret("TEST_PRIMARY_TOKEN")
        observed.append(("factory", token))
        return SimpleNamespace(platform=name, token=token, config=cfg)

    entry = PlatformEntry(
        name=name,
        label="Fake",
        check_fn=lambda: True,
        validate_config=validate_config,
        adapter_factory=factory,
    )
    monkeypatch.setattr(platform_registry, "_entries", {**platform_registry._entries, name: entry})
    return entry


def _plugin_platform(name: str):
    from dataclasses import dataclass

    @dataclass(frozen=True)
    class _P:
        value: str
        name: str

    return _P(value=name, name=name.upper())


def test_prepare_primary_adapter_binds_primary_secret_scope_in_multiplex(
    _primary_home_with_secret: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ss.set_multiplex_active(True)
    observed: list[tuple[str, str]] = []
    _register_fake_platform(monkeypatch, "fluxer", observed)

    runner = _FakeRunner(_primary_home_with_secret, multiplex=True)
    cfg = PlatformConfig(enabled=True, extra={})
    build_print = BuildPrint(config="cfg1")
    plat = _plugin_platform("fluxer")

    adapter = asyncio.run(runner._prepare_primary_adapter(plat, cfg, build_print))

    assert adapter is not None
    assert adapter.token == "from-primary-dotenv"
    assert observed == [("validate", "from-primary-dotenv"), ("factory", "from-primary-dotenv")]
    assert runner.wired == [adapter]
    assert runner.unavailable == []
    # Scope must not leak after _prepare_primary_adapter returns.
    assert ss.current_secret_scope() is None


def test_reconnect_failed_platform_binds_primary_secret_scope_in_multiplex(
    _primary_home_with_secret: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ss.set_multiplex_active(True)
    observed: list[tuple[str, str]] = []
    _register_fake_platform(monkeypatch, "fluxer", observed)

    runner = _FakeRunner(_primary_home_with_secret, multiplex=True)
    cfg = PlatformConfig(enabled=True, extra={})
    plat = _plugin_platform("fluxer")
    runner._failed_platforms[plat] = {
        "config": cfg,
        "attempts": 0,
        "next_retry": 0.0,
    }
    monkeypatch.setattr(
        "gateway.run._platform_has_bot_credential",
        lambda platform, platform_config: True,
    )

    asyncio.run(runner._reconnect_failed_platform(plat, now=1.0))

    assert observed == [("validate", "from-primary-dotenv"), ("factory", "from-primary-dotenv")]
    assert runner.connect_secret == "from-primary-dotenv"
    assert runner.reconnected[0] is plat
    assert runner.reconnected[1].token == "from-primary-dotenv"
    assert ss.current_secret_scope() is None


def test_prepare_primary_adapter_skips_scope_when_standalone(
    _primary_home_with_secret: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    entered = False

    def _boom(_home):
        nonlocal entered
        entered = True
        raise AssertionError("standalone mode must not enter _async_profile_runtime_scope")

    monkeypatch.setattr("gateway.run._async_profile_runtime_scope", _boom)
    runner = _FakeRunner(_primary_home_with_secret, multiplex=False)
    runner._create_adapter_off_loop_deps = AsyncMock(return_value=SimpleNamespace(platform="fluxer"))
    cfg = PlatformConfig(enabled=True, extra={})
    build_print = BuildPrint(config="cfg1")
    plat = _plugin_platform("fluxer")

    adapter = asyncio.run(runner._prepare_primary_adapter(plat, cfg, build_print))

    assert adapter is not None
    assert entered is False
