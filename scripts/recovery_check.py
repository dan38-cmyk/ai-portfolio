"""Restore a fresh daily archive in isolation and encrypt only validated copies."""

import os
from pathlib import Path
import sqlite3
import subprocess
import tarfile
import tempfile
import time


def restore(archive):
    """Read named regular files only. Never unpack or execute archived code."""
    with tarfile.open(archive, "r:gz") as files:
        code = files.getmember("app/main.py")
        info = files.getmember("accounts.sqlite3")
        if not code.isfile() or not info.isfile() or info.size > 32 * 1024 * 1024:
            raise ValueError("Unexpected archive content")
        raw = files.extractfile(info).read()
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "check.sqlite3"
        path.write_bytes(raw)
        db = sqlite3.connect(path)
        try:
            db.execute("PRAGMA trusted_schema=OFF")
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("Invalid database")
            if db.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("Invalid relationships")
            db.execute("SELECT id, username, role FROM users LIMIT 1")
            for table in ("sessions", "login_attempts"):
                if db.execute("SELECT count(*) FROM " + table).fetchone()[0]:
                    raise ValueError("Session data must be absent")
        finally:
            db.close()


def main():
    """Only the encrypted file is readable by the backup-only restricted login."""
    os.umask(0o077)
    archive = max(Path("/var/backups/portfolio-local").glob("daily-????-??-??.tar.gz"))
    if time.time() - archive.stat().st_mtime > 36 * 3600:
        raise ValueError("Backup is overdue")
    restore(archive)
    target = Path("/var/lib/portfolio-export")
    with tempfile.TemporaryDirectory(dir=target) as directory:
        encrypted = Path(directory) / "verified.age"
        subprocess.run(
            [
                "/usr/bin/age",
                "-R",
                "/etc/portfolio-recipient",
                "-o",
                str(encrypted),
                str(archive),
            ],
            check=True,
        )
        if not 0 < encrypted.stat().st_size <= 64 * 1024 * 1024:
            raise ValueError("Check archive size")
        os.chown(encrypted, 0, target.stat().st_gid)
        encrypted.chmod(0o640)
        encrypted.replace(target / "latest.age")
    print("Recovery check passed. Encrypted export available.")


if __name__ == "__main__":
    main()
