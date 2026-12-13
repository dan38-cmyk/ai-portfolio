"""Ubuntu portfolio host setup. Run as root after verifying the release hash."""

import datetime
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path("/var/backups/portfolio-local")
PROGRAM = Path("/usr/local/sbin/portfolio-maintenance")
SSH = Path("/etc/ssh/sshd_config.d/00-portfolio.conf")
APT = Path("/etc/apt/apt.conf.d/99portfolio-periodic")
SERVICE = Path("/etc/systemd/system/portfolio-backup.service")
TIMER = SERVICE.with_suffix(".timer")
GUARD = "portfolio-access-rollback"
STATE = Path("/root/portfolio-access-original")


def run(*args):
    return subprocess.run(
        args, check=True, text=True, stdout=subprocess.PIPE
    ).stdout.strip()


def check(test, message):
    if not test:
        raise SystemExit(message)


def write(path, value):
    with path.open("x") as f:
        f.write(value)
    path.chmod(0o644)


def snapshot(db, root, source):
    check(
        shutil.disk_usage(root).free > 536870912 + 3 * db.stat().st_size,
        "Not enough free space for a backup.",
    )
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        tmp = Path(tmp)
        copy = tmp / "accounts.sqlite3"
        with (
            sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as src,
            sqlite3.connect(copy) as dest,
        ):
            src.backup(dest)
            dest.execute("PRAGMA secure_delete=ON")
            dest.execute("DELETE FROM sessions")
            dest.execute("DELETE FROM login_attempts")
            dest.commit()
            dest.execute("VACUUM")
            check(
                dest.execute("PRAGMA integrity_check").fetchone() == ("ok",),
                "Database check failed",
            )
            check(
                src.execute("SELECT count(*) FROM users").fetchone()
                == dest.execute("SELECT count(*) FROM users").fetchone(),
                "Account count mismatch",
            )
        src.close()
        dest.close()
        archive = tmp / "backup.tar.gz"
        run(
            "tar",
            "-czf",
            str(archive),
            "-C",
            str(tmp),
            "accounts.sqlite3",
            "-C",
            str(source),
            "app",
        )
        listing = run("tar", "-tzf", str(archive)).splitlines()
        check(
            "accounts.sqlite3" in listing and "app/main.py" in listing,
            "Archive incomplete",
        )
        target = root / ("daily-" + datetime.date.today().isoformat() + ".tar.gz")
        archive.chmod(0o600)
        archive.replace(target)
        for old in sorted(root.glob("daily-????-??-??.tar.gz"))[:-7]:
            old.unlink()
        print("Verified local app and account backup:", target)


def backup():
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    check(not ROOT.is_symlink() and ROOT.stat().st_uid == 0, "Unexpected backup owner")
    ROOT.chmod(0o700)
    pid = int(run("systemctl", "show", "--value", "-p", "MainPID", "is373-portfolio"))
    check(pid > 1, "Portfolio service offline")
    proc = Path("/proc") / str(pid)
    source = (proc / "cwd").resolve()
    if not (source / "app/main.py").is_file():
        source = Path("/opt/is373-portfolio")
    entry = next(
        (
            v
            for v in (proc / "environ").read_bytes().split(b"\0")
            if v.startswith(b"APP_DATABASE=")
        ),
        None,
    )
    db = source / (
        os.fsdecode(entry.split(b"=", 1)[1]) if entry else "runtime/studio.sqlite3"
    )
    check(
        db.is_file() and not db.is_symlink(), "Portfolio database location needs review"
    )
    snapshot(db, ROOT, source)


def restore():
    check((STATE / "pending").exists(), "No pending changes")
    run("ufw", "--force", "disable")
    for name in ("user.rules", "user6.rules"):
        shutil.copy2(STATE / name, Path("/etc/ufw") / name)
    SSH.unlink(missing_ok=True)
    run("sshd", "-t")
    run("systemctl", "reload", "ssh")
    (STATE / "pending").unlink()
    print("Restored original SSH and inactive firewall. Daily backups remain enabled.")


def verify():
    conf = run("sshd", "-T").splitlines()
    for setting in (
        "port 22",
        "pubkeyauthentication yes",
        "passwordauthentication no",
        "kbdinteractiveauthentication no",
        "maxauthtries 4",
    ):
        check(setting in conf, "Unexpected SSH setting: " + setting)
    check(
        any(
            x in conf
            for x in (
                "permitrootlogin prohibit-password",
                "permitrootlogin without-password",
            )
        ),
        "SSH root policy not active",
    )
    status = run("ufw", "status", "verbose")
    check(
        "Status: active" in status and "deny (incoming)" in status,
        "Firewall check failed",
    )
    print("Firewall active. Default incoming policy is deny.")
    for port in (22, 80, 443):
        check(
            any(
                line.startswith(str(port) + "/tcp ") and "ALLOW" in line
                for line in status.splitlines()
            ),
            "Check UFW port " + str(port),
        )
    print("SSH keys required. Web and SSH firewall rules checked.")
    for unit in (
        "nginx",
        "ssh",
        "is373-portfolio",
        "apt-daily-upgrade.timer",
        "portfolio-backup.timer",
    ):
        print(unit, run("systemctl", "is-active", unit))


def setup():
    check(
        'VERSION_ID="24.04"' in Path("/etc/os-release").read_text(),
        "Expected Ubuntu 24.04",
    )
    check(
        "Status: inactive" in run("ufw", "status"),
        "Existing firewall active. No changes.",
    )
    check("port 22" in run("sshd", "-T").splitlines(), "Unexpected SSH port")
    check("IPV6=yes" in Path("/etc/default/ufw").read_text(), "Check UFW IPv6 support")
    for f in (PROGRAM, SSH, APT, SERVICE, TIMER, STATE):
        check(not f.exists() and not f.is_symlink(), "Already present: " + str(f))
    check(all(1024 <= int(v) <= 65535 for v in sys.argv[2:]), "Unexpected port")
    backup()
    shutil.copyfile(__file__, PROGRAM)
    PROGRAM.chmod(0o700)
    write(
        SERVICE,
        """[Unit]
Description=Portfolio local backup
After=is373-portfolio.service
[Service]
Type=oneshot
UMask=0077
Nice=15
ExecStart=/usr/bin/python3 -I /usr/local/sbin/portfolio-maintenance backup
""",
    )
    write(
        TIMER,
        """[Unit]
Description=Daily portfolio backup
[Timer]
OnCalendar=*-*-* 04:15:00
Persistent=true
RandomizedDelaySec=15min
[Install]
WantedBy=timers.target
""",
    )
    run("systemctl", "daemon-reload")
    run("systemctl", "enable", "--now", TIMER.name)
    run("systemctl", "start", SERVICE.name)
    write(
        APT,
        'APT::Periodic::Enable "1";\nAPT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n',
    )
    run("systemctl", "enable", "--now", "apt-daily.timer", "apt-daily-upgrade.timer")
    check(
        'APT::Periodic::Unattended-Upgrade "1";' in run("apt-config", "dump"),
        "Check automatic upgrade configuration",
    )
    print("Daily backups verified. Daily unattended upgrades enabled.")
    STATE.mkdir(mode=0o700)
    for name in ("user.rules", "user6.rules"):
        shutil.copy2(Path("/etc/ufw") / name, STATE / name)
    (STATE / "pending").touch()
    run(
        "systemd-run",
        "--unit=" + GUARD,
        "--on-active=10min",
        "/usr/bin/python3",
        "-I",
        str(PROGRAM),
        "restore",
    )
    try:
        write(
            SSH,
            """PermitRootLogin prohibit-password
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitEmptyPasswords no
MaxAuthTries 4
LoginGraceTime 60
X11Forwarding no
AllowAgentForwarding no
""",
        )
        run("sshd", "-t")
        run("systemctl", "reload", "ssh")
        run("ufw", "default", "deny", "incoming")
        for port in (22, 80, 443):
            run("ufw", "prepend", "allow", str(port) + "/tcp")
        for port in [int(value) for value in sys.argv[2:]]:
            run("ufw", "prepend", "deny", str(port) + "/tcp")
        run("ufw", "--force", "enable")
        verify()
    except BaseException:
        restore()
        raise
    print("Open a SECOND Droplet console within 10 minutes. In that new console run:")
    print("sudo python3 -I /usr/local/sbin/portfolio-maintenance confirm")


def confirm():
    check((STATE / "pending").exists(), "No pending changes")
    verify()
    run("systemctl", "is-active", GUARD + ".timer")
    run("systemctl", "stop", GUARD + ".timer")
    (STATE / "pending").unlink()
    print("Access protections confirmed. Rollback timer stopped.")


if __name__ == "__main__":
    os.umask(0o077)
    os.environ.update(PATH="/usr/sbin:/usr/bin:/sbin:/bin", LC_ALL="C")
    check(os.geteuid() == 0, "Run with sudo")
    {
        "setup": setup,
        "restore": restore,
        "confirm": confirm,
        "backup": backup,
        "verify": verify,
    }[sys.argv[1]]()
