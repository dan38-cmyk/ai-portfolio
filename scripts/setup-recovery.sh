#!/usr/bin/env bash
# Install on the portfolio Droplet. Pass only a public encrypt-to recipient and a public SSH key.
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
export DEBIAN_FRONTEND=noninteractive
test "$(id -u)" = 0
test -f /usr/local/sbin/portfolio-maintenance
test -f /etc/ssh/ssh_host_ed25519_key.pub
test "$#" = 2
[[ "$1" =~ ^age1[a-z0-9]{58}$ ]]
[[ "$2" =~ ^AAAAC3NzaC1lZDI1NTE5AAAAI[A-Za-z0-9+/]{43}$ ]]
test ! -e /etc/portfolio-recipient || grep -Fxq "$1" /etc/portfolio-recipient
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
printf 'ssh-ed25519 %s\n' "$2" > "$tmp/public"
ssh-keygen -lf "$tmp/public" >/dev/null
curl -fsSL --retry 3 https://raw.githubusercontent.com/dan38-cmyk/ai-portfolio/36f55e6e6f3b10e54ebf14a049e19f077d2008e9/scripts/recovery_check.py -o "$tmp/check.py"
echo "2cbbd42b6da230bf4729158c2c900ddd89aec27ddfcee1642a7b1a350b3470bb  $tmp/check.py" | sha256sum -c -
python3 -m py_compile "$tmp/check.py"
apt-get -qq update
apt-get -yq --no-install-recommends install fail2ban python3-systemd age
printf 'check' | age -r "$1" > "$tmp/test.age"
if ! id -u portfolio-pull >/dev/null 2>&1; then
    useradd --system --user-group --home-dir /var/lib/portfolio-pull --shell /bin/sh portfolio-pull
elif [ "$(getent passwd portfolio-pull | cut -d: -f6)" != /var/lib/portfolio-pull ]; then
    echo "Unrelated account exists"; exit 1
fi
install -d -m 0755 -o root -g root /var/lib/portfolio-pull /var/lib/portfolio-pull/.ssh
install -d -m 0750 -o root -g portfolio-pull /var/lib/portfolio-export
keyfile=/var/lib/portfolio-pull/.ssh/authorized_keys
printf 'restrict,command="/bin/cat /var/lib/portfolio-export/latest.age" ssh-ed25519 %s\n' "$2" > "$tmp/allowed"
test ! -e "$keyfile" || cmp "$keyfile" "$tmp/allowed"
install -m 0644 "$tmp/allowed" "$keyfile"
printf '%s\n' "$1" >/etc/portfolio-recipient
install -m 0700 "$tmp/check.py" /usr/local/sbin/portfolio-recovery-check
install -d -m 0755 /etc/systemd/system/portfolio-backup.service.d
cat >/etc/systemd/system/portfolio-backup.service.d/verify.conf <<'END'
[Service]
ExecStartPost=/usr/bin/python3 -I /usr/local/sbin/portfolio-recovery-check
END
systemctl daemon-reload
systemctl start portfolio-backup.service
runuser -u portfolio-pull -- test -r /var/lib/portfolio-export/latest.age
echo "Encrypted export and isolated recovery test passed."
cat > /etc/fail2ban/jail.d/portfolio-ssh.local <<'END'
[sshd]
enabled = true
backend = systemd
port = 22
banaction = ufw
maxretry = 6
findtime = 10m
bantime = 10m
END
fail2ban-client -t
systemctl enable --now fail2ban
fail2ban-client reload
fail2ban-client status sshd >/dev/null
echo "Fail2ban SSH jail active."
if ! id -u portfolio-admin >/dev/null 2>&1; then
    adduser --disabled-password --gecos "Portfolio administrator" portfolio-admin
    touch /root/.portfolio-admin-created
fi
test -f /root/.portfolio-admin-created
if [ "$(passwd -S portfolio-admin | cut -d' ' -f2)" != P ]; then
    echo "Set a unique local sudo password for portfolio-admin. Do not send it to anyone."
    passwd portfolio-admin
fi
usermod -aG sudo portfolio-admin
sudo -l -U portfolio-admin >/dev/null
echo "Administrator created. To switch from your existing console use: su - portfolio-admin"
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
systemctl is-active portfolio-backup.timer fail2ban nginx is373-portfolio
