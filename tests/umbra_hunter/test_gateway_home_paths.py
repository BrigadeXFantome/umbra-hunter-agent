from pathlib import Path

import umbra_hunter.gateway as gateway_cli


def test_target_user_home_remaps_legacy_default(monkeypatch):
    monkeypatch.setattr(Path, "home", staticmethod(lambda: Path("/root")))
    monkeypatch.delenv("UMBRA_HUNTER_HOME", raising=False)
    monkeypatch.setenv("HERMES_HOME", "/root/.hermes")

    assert gateway_cli._hermes_home_for_target_user("/home/alice") == "/home/alice/.hermes"
