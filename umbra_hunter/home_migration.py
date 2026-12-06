"""Explicit, verified migration from the legacy Hermes home to the Umbra Hunter home."""

from __future__ import annotations

import hashlib
import os
import secrets
import shutil
import sqlite3
import stat
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from umbra_hunter_constants import (
    _expand_hermes_home,
    get_legacy_hermes_home,
    get_umbra_hunter_root,
)

_STATE_DB_SIDECARS = frozenset({"state.db-wal", "state.db-shm", "state.db-journal"})


class HomeMigrationError(RuntimeError):
    """A migration could not be completed without risking existing user data."""


@dataclass(frozen=True)
class HomeMigrationResult:
    source: Path
    destination: Path
    backup: Path | None
    bytes_copied: int
    dry_run: bool


def migration_paths() -> tuple[Path, Path]:
    """Resolve the legacy source and new destination, independent of legacy fallback behavior."""
    destination = get_umbra_hunter_root()
    legacy = os.environ.get("HERMES_HOME", "").strip()
    if not legacy:
        return get_legacy_hermes_home(), destination

    source = _expand_hermes_home(legacy)
    if source.parent.name == "profiles":
        source = source.parent.parent

    if _same_path(source, destination):
        source = get_legacy_hermes_home()
    return source, destination


def migrate_home(source: Path, destination: Path, *, dry_run: bool = False) -> HomeMigrationResult:
    """Copy *source* to *destination*, retaining a verified backup and never replacing either."""
    source = Path(source).expanduser().resolve()
    destination = Path(destination).expanduser().resolve()
    _validate_paths(source, destination)
    entries = _list_entries(source)
    byte_count = sum(entry.st_size for entry in entries.values() if stat.S_ISREG(entry.st_mode))
    byte_count += sum(
        (source / sidecar).stat().st_size
        for sidecar in _STATE_DB_SIDECARS
        if (source / sidecar).is_file()
    )
    if dry_run:
        return HomeMigrationResult(source, destination, None, byte_count, True)

    destination.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    suffix = f"{stamp}-{secrets.token_hex(4)}"
    backup = destination.parent / f".{destination.name}.migration-backup-{suffix}"
    backup_stage = destination.parent / f".{destination.name}.migration-backup-stage-{suffix}"
    target_stage = destination.parent / f".{destination.name}.migration-stage-{suffix}"

    try:
        _copy_home(source, backup_stage, snapshot_state_db=True)
        _verify_tree(source, backup_stage, snapshot_state_db=True)
        _verify_sqlite(backup_stage / "state.db")
        os.rename(backup_stage, backup)

        try:
            shutil.copytree(backup, target_stage, symlinks=True, copy_function=shutil.copy2)
            _verify_tree(backup, target_stage, snapshot_state_db=False)
            _verify_sqlite(target_stage / "state.db")
            os.rename(target_stage, destination)
        except (HomeMigrationError, OSError) as exc:
            raise HomeMigrationError(
                f"Could not publish the verified copy; the verified backup remains at {backup}: {exc}"
            ) from exc
    finally:
        for stage in (backup_stage, target_stage):
            if stage.exists() or stage.is_symlink():
                if stage.is_dir() and not stage.is_symlink():
                    shutil.rmtree(stage)
                else:
                    stage.unlink()

    return HomeMigrationResult(source, destination, backup, byte_count, False)


def migrate_default_home(*, dry_run: bool = False) -> HomeMigrationResult:
    """Migrate the home selected by environment and platform defaults."""
    source, destination = migration_paths()
    return migrate_home(source, destination, dry_run=dry_run)


def _validate_paths(source: Path, destination: Path) -> None:
    if not source.is_dir():
        raise HomeMigrationError(f"Legacy home does not exist or is not a directory: {source}")
    if destination.exists() or destination.is_symlink():
        raise HomeMigrationError(f"Destination already exists; refusing to overwrite it: {destination}")
    if _same_path(source, destination):
        raise HomeMigrationError("Source and destination resolve to the same directory.")
    try:
        destination.relative_to(source)
    except ValueError:
        return
    raise HomeMigrationError("Destination is inside the legacy home; refusing a recursive migration.")


def _same_path(left: Path, right: Path) -> bool:
    try:
        return left.resolve() == right.resolve()
    except OSError:
        return left.absolute() == right.absolute()


def _list_entries(root: Path) -> dict[str, os.stat_result]:
    entries: dict[str, os.stat_result] = {"": root.lstat()}
    pending = [root]
    while pending:
        directory = pending.pop()
        for item in os.scandir(directory):
            path = Path(item.path)
            relative = path.relative_to(root).as_posix()
            if relative in _STATE_DB_SIDECARS:
                continue
            info = item.stat(follow_symlinks=False)
            if not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode)):
                raise HomeMigrationError(f"Unsupported special file in home; migration stopped: {path}")
            entries[relative] = info
            if stat.S_ISDIR(info.st_mode):
                pending.append(path)
    if "state.db" in entries and stat.S_ISLNK(entries["state.db"].st_mode):
        raise HomeMigrationError(f"state.db must not be a symlink for WAL-safe migration: {root / 'state.db'}")
    if "state.db" not in entries and any((root / sidecar).exists() for sidecar in _STATE_DB_SIDECARS):
        raise HomeMigrationError(f"SQLite state.db sidecars exist without state.db in {root}")
    return entries


def _copy_home(source: Path, destination: Path, *, snapshot_state_db: bool) -> None:
    def ignore(directory: str, names: list[str]) -> set[str]:
        if Path(directory) != source:
            return set()
        ignored = set(_STATE_DB_SIDECARS)
        if snapshot_state_db and (source / "state.db").is_file():
            ignored.add("state.db")
        return ignored

    shutil.copytree(source, destination, symlinks=True, copy_function=shutil.copy2, ignore=ignore)
    source_db = source / "state.db"
    if snapshot_state_db and source_db.is_file():
        from umbra_hunter.backup_sqlite import _safe_copy_db

        if not _safe_copy_db(source_db, destination / "state.db"):
            raise HomeMigrationError(f"Could not take a consistent SQLite snapshot of {source_db}")
        shutil.copystat(source_db, destination / "state.db", follow_symlinks=False)


def _verify_tree(source: Path, destination: Path, *, snapshot_state_db: bool) -> None:
    source_entries = _list_entries(source)
    destination_entries = _list_entries(destination)
    if set(source_entries) != set(destination_entries):
        missing = sorted(set(source_entries) - set(destination_entries))
        extra = sorted(set(destination_entries) - set(source_entries))
        raise HomeMigrationError(f"Copy verification found missing entries {missing} and unexpected entries {extra}")

    for relative, expected in source_entries.items():
        actual = destination_entries[relative]
        path = source if not relative else source / relative
        copied = destination if not relative else destination / relative
        if stat.S_IFMT(expected.st_mode) != stat.S_IFMT(actual.st_mode):
            raise HomeMigrationError(f"Copy verification found a file-type mismatch: {path}")
        if stat.S_ISLNK(expected.st_mode):
            if os.readlink(path) != os.readlink(copied):
                raise HomeMigrationError(f"Copy verification found a symlink mismatch: {path}")
            continue
        if stat.S_IMODE(expected.st_mode) != stat.S_IMODE(actual.st_mode):
            raise HomeMigrationError(f"Copy verification found a permission mismatch: {path}")
        if stat.S_ISREG(expected.st_mode) and not (snapshot_state_db and relative == "state.db"):
            if _file_digest(path) != _file_digest(copied):
                raise HomeMigrationError(f"Copy verification found different file contents: {path}")


def _file_digest(path: Path) -> bytes:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.digest()


def _verify_sqlite(path: Path) -> None:
    if not path.exists():
        return
    connection = None
    try:
        connection = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
        result = connection.execute("PRAGMA integrity_check").fetchone()
    except sqlite3.Error as exc:
        raise HomeMigrationError(f"Could not verify SQLite database {path}: {exc}") from exc
    finally:
        if connection is not None:
            connection.close()
    if result != ("ok",):
        raise HomeMigrationError(f"SQLite integrity check failed for {path}: {result}")
