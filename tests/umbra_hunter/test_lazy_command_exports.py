"""The frozen updater surface on umbra_hunter.main stays lazy and resolvable.

``umbra_hunter/update_cmd*.py`` (frozen: old installed versions call into it) reads
helpers off ``umbra_hunter.main`` via ``_m().<name>``. main.py resolves the ones that
live in the lazily-imported command modules through PEP 562 ``__getattr__`` so
every ``hermes`` invocation (including ``hermes --version``) does not pay for
update_cmd's dependency chain (jwt, click, ...) when no subcommand runs.
"""

import subprocess
import sys
import textwrap

import pytest

import umbra_hunter.main

def test_importing_main_does_not_import_command_modules():
    code = textwrap.dedent(
        """
        import sys
        import umbra_hunter.main  # noqa: F401
        loaded = [
            m
            for m in (
                "umbra_hunter.update_cmd",
                "umbra_hunter.sessions_cmd",
                "umbra_hunter.dashboard_procs",
            )
            if m in sys.modules
        ]
        assert not loaded, f"eagerly imported: {loaded}"
        """
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, result.stderr

@pytest.mark.real_concurrent_gate  # conftest autouse stub would shadow one frozen name
def test_frozen_updater_surface_resolves_to_real_objects():
    for module, names in umbra_hunter.main._FROZEN_UPDATER_SURFACE.items():
        mod = sys.modules[module] if module in sys.modules else __import__(module, fromlist=["_"])
        for name in names:
            got = getattr(umbra_hunter.main, name)
            # Identity, or the same function after another test importlib.reload()ed the module
            # (the resolved value is cached on umbra_hunter.main by design).
            assert got is getattr(mod, name) or (
                getattr(got, "__module__", None) == module and getattr(got, "__name__", None) == name
            ), name
