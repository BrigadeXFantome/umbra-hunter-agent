"""Parser for the explicit Hermes-to-Umbra home migration command."""

from __future__ import annotations

import sys
from argparse import ArgumentParser

from umbra_hunter.home_migration import HomeMigrationError, migrate_default_home


def cmd_migrate_home(args) -> int:
    """Migrate the legacy home to the Umbra Hunter home."""
    try:
        result = migrate_default_home(dry_run=args.dry_run)
    except (HomeMigrationError, OSError) as exc:
        print(f"Error: home migration failed: {exc}", file=sys.stderr)
        return 1

    action = "Would copy" if result.dry_run else "Copied"
    print(f"{action} {result.bytes_copied} bytes from {result.source} to {result.destination}.")
    if result.backup:
        print(f"Verified backup retained at {result.backup}.")
    elif result.dry_run:
        print(f"A verified backup will be created beside {result.destination} before copying.")
    return 0


def build_migrate_home_parser(subparsers) -> ArgumentParser:
    """Attach the explicit home-migration command."""
    parser = subparsers.add_parser(
        "migrate-home",
        help="Copy the legacy Hermes home to Umbra Hunter without removing the source",
        description="Create and verify a backup, then copy the legacy home to the Umbra Hunter home. "
        "The original home is never deleted or overwritten.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview source, destination, and copy size")
    parser.set_defaults(func=cmd_migrate_home)
    return parser
