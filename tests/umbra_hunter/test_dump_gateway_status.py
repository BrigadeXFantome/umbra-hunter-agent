"""``hermes dump`` gateway line for a supervised gateway with no scannable PID (#125390)."""

from __future__ import annotations

from umbra_hunter.dump import _gateway_status
from umbra_hunter.gateway import GatewayRuntimeSnapshot


def test_s6_supervised_gateway_without_pid_is_running_not_unknown(monkeypatch):
    """s6 service up, empty process scan: ``running (...)`` — not an IndexError swallowed into ``unknown``."""
    snapshot = GatewayRuntimeSnapshot(
        manager="s6 (container supervisor)", service_installed=True, service_running=True, gateway_pids=())
    monkeypatch.setattr("umbra_hunter.gateway.get_gateway_runtime_snapshot", lambda: snapshot)
    assert _gateway_status() == "running (s6 (container supervisor))"
