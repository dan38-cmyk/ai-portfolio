#!/usr/bin/env bash
# Update only portfolio code; preserve its runtime, virtualenv, and environment.
set -Eeuo pipefail
app_dir=/opt/is373-portfolio
commit=a415565b2d8ebf4356164640758f988ea7de800f
work=$(mktemp -d /tmp/is373-portfolio-update.XXXXXXXX)
backup=$(mktemp -d /opt/portfolio-before-northline.XXXXXXXX)
echo "Backup: $backup"
test -d "$app_dir/app" && test -d "$app_dir/studio_tools" && test -d "$app_dir/.venv"
curl --fail --location --silent --show-error "https://github.com/dan38-cmyk/ai-portfolio/archive/$commit.tar.gz" -o "$work/source.tar.gz"
tar -xzf "$work/source.tar.gz" -C "$work"
source_dir="$work/ai-portfolio-$commit"
test -f "$source_dir/app/templates/project_northline.html"
cp -a "$app_dir/app" "$app_dir/studio_tools" "$backup/"
rollback() {
  echo "Update failed; restoring the previous code from $backup." >&2
  cp -a "$backup/app/." "$app_dir/app/"
  cp -a "$backup/studio_tools/." "$app_dir/studio_tools/"
  systemctl restart is373-portfolio || true
}
trap rollback ERR
cp -a "$source_dir/app/." "$app_dir/app/"
cp -a "$source_dir/studio_tools/." "$app_dir/studio_tools/"
chown -R www-data:www-data "$app_dir/app" "$app_dir/studio_tools"
systemctl restart is373-portfolio
systemctl is-active --quiet is373-portfolio
curl --fail --silent --show-error --retry 8 --retry-delay 1 --retry-connrefused https://dan38.duckdns.org/projects/northline -o "$work/health.html"
grep -q 'Northline' "$work/health.html"
trap - ERR
echo "Portfolio update passed the Northline page check. Backup retained at $backup."
