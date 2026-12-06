"""Classic CLI prompt_toolkit UI helpers split out of ``umbra_hunter/cli_tui_mixin.py``.

- ``inline_commands``: which slash commands Enter runs at once (mid-turn or UI-thread) instead of
  queueing them for the next turn.
"""

from umbra_hunter.cli_tui.inline_commands import enter_inline_command

__all__ = ["enter_inline_command"]
