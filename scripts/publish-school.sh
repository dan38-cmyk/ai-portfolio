#!/bin/bash
set -euo pipefail
exec 9>/run/lock/is373-portfolio-update.lock
flock -n 9
rev=4f738fe6f2a38845929cba77504c821a756191a2
cd /opt/is373-portfolio/app
backup=$(mktemp -d /opt/portfolio-before-school.XXXXXXXX)
echo "Backup: $backup"
files=(main.py portfolio.json portfolio_bot.py templates/{home,projects,status}.html)
cp -p --parents "${files[@]}" "$backup/"
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
curl -fsSL --retry 3 "https://codeload.github.com/dan38-cmyk/ai-portfolio/tar.gz/$rev" -o "$stage/release.tgz"
tar -xzf "$stage/release.tgz" -C "$stage"
src="$stage/ai-portfolio-$rev/app"
for f in "${files[@]}"; do test -s "$src/$f" && test -f "$f" && test ! -L "$f" || exit 1; done
python3 -I -m json.tool "$src/portfolio.json" >/dev/null
restore() {
    trap - ERR HUP INT TERM
    echo "Check failed, restoring previous files."
    for f in "${files[@]}"; do cp -p "$backup/$f" "$f"; done
    systemctl restart is373-portfolio
    exit 1
}
trap restore ERR HUP INT TERM
for f in "${files[@]}"; do install -o www-data -g www-data -m 644 "$src/$f" "$f"; done
systemctl restart is373-portfolio
site=https://dan38.duckdns.org
sleep 2
curl -fsS --retry 8 --retry-delay 1 "$site/" -o "$stage/home"
grep -q 'Projects from 13 NJIT courses' "$stage/home"
curl -fsS "$site/projects" -o "$stage/projects"
grep -q 'NJIT projects' "$stage/projects"
for path in lab projects/operations projects/task-manager; do
    test "$(curl -sS -o /dev/null -w '%{http_code}' "$site/$path")" = 404
done
trap - ERR HUP INT TERM
echo "School-only portfolio verified."
if systemctl is-active --quiet portfolio-activity.timer; then systemctl disable --now portfolio-activity.timer; fi
