import os
import sqlite3
import stat

import pytest

from umbra_hunter.home_migration import HomeMigrationError, migrate_home, migration_paths


def _create_wal_database(path):
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA journal_mode=WAL")
    connection.execute("CREATE TABLE state (value TEXT)")
    connection.execute("INSERT INTO state VALUES ('committed-in-wal')")
    connection.commit()
    return connection


def _read_state(path):
    with sqlite3.connect(path) as connection:
        return connection.execute("SELECT value FROM state").fetchone()[0]


def test_migration_dry_run_does_not_create_backup_or_destination(tmp_path):
    source = tmp_path / ".hermes"
    destination = tmp_path / ".umbra-hunter"
    source.mkdir()
    (source / ".env").write_text("API_KEY=local\n")

    result = migrate_home(source, destination, dry_run=True)

    assert result.dry_run
    assert result.backup is None
    assert result.source == source
    assert result.destination == destination
    assert (source / ".env").read_text() == "API_KEY=local\n"
    assert not destination.exists()
    assert not list(tmp_path.glob(".*migration*"))


def test_migration_preserves_permissions_symlinks_env_and_wal_state(tmp_path):
    source = tmp_path / ".hermes"
    destination = tmp_path / ".umbra-hunter"
    source.mkdir(mode=0o750)
    env_file = source / ".env"
    env_file.write_text("API_KEY=local\n")
    env_file.chmod(0o600)
    (source / "env-link").symlink_to(".env")
    connection = _create_wal_database(source / "state.db")
    try:
        assert (source / "state.db-wal").exists()
        result = migrate_home(source, destination)
        assert (source / "state.db-wal").exists()
    finally:
        connection.close()

    assert _read_state(destination / "state.db") == "committed-in-wal"
    assert _read_state(result.backup / "state.db") == "committed-in-wal"
    assert (source / ".env").read_text() == "API_KEY=local\n"
    assert (destination / "env-link").is_symlink()
    assert os.readlink(destination / "env-link") == ".env"
    if os.name != "nt":
        assert stat.S_IMODE((destination / ".env").stat().st_mode) == 0o600
        assert stat.S_IMODE((destination / "state.db").stat().st_mode) == stat.S_IMODE(
            (source / "state.db").stat().st_mode
        )
    assert result.backup.is_dir()


def test_migration_refuses_existing_destination_without_changing_it(tmp_path):
    source = tmp_path / "legacy"
    destination = tmp_path / "new"
    source.mkdir()
    destination.mkdir()
    (destination / "sentinel").write_text("keep")

    with pytest.raises(HomeMigrationError, match="already exists"):
        migrate_home(source, destination)

    assert (destination / "sentinel").read_text() == "keep"
    assert not list(tmp_path.glob(".*migration*"))


def test_migration_refuses_special_files_instead_of_silently_skipping(tmp_path):
    if not hasattr(os, "mkfifo"):
        pytest.skip("named pipes are unavailable")
    source = tmp_path / "legacy"
    destination = tmp_path / "new"
    source.mkdir()
    os.mkfifo(source / "pipe")

    with pytest.raises(HomeMigrationError, match="special file"):
        migrate_home(source, destination)

    assert not destination.exists()


def test_migration_paths_use_legacy_source_and_new_home_destination(tmp_path, monkeypatch):
    source = tmp_path / ".hermes"
    destination = tmp_path / "custom-umbra-home"
    monkeypatch.setenv("HERMES_HOME", str(source))
    monkeypatch.setenv("UMBRA_HUNTER_HOME", str(destination))

    assert migration_paths() == (source, destination)


def test_main_registers_migrate_home_dry_run():
    from umbra_hunter.main import _build_cli_parser

    parser, _ = _build_cli_parser()
    args = parser.parse_args(["migrate-home", "--dry-run"])

    assert args.dry_run is True
    assert args.command == "migrate-home"
    assert callable(args.func)
