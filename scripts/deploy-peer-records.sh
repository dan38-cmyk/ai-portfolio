#!/usr/bin/env bash
# Deploy only the two peer-review articles; leave the rest of the service untouched.
set -Eeuo pipefail
commit=7788cfb9e78c7e3d13702b3c6a9bb5ce7313b094
app=/opt/is373-portfolio/app/templates
work=$(mktemp -d /tmp/peer-records.XXXXXXXX)
backup=$(mktemp -d /opt/portfolio-peer-before.XXXXXXXX)
test -d "$app"
curl --fail --location --silent --show-error "https://github.com/dan38-cmyk/ai-portfolio/archive/$commit.tar.gz" -o "$work/source.tar.gz"
tar -xzf "$work/source.tar.gz" -C "$work"
source="$work/ai-portfolio-$commit/app/templates"
for name in project_group.html project_portfolio.html; do test -f "$source/$name"; cp -a "$app/$name" "$backup/$name"; done
rollback() { cp -a "$backup/." "$app/"; systemctl restart is373-portfolio || true; }
trap rollback ERR
for name in project_group.html project_portfolio.html; do install -o www-data -g www-data -m 644 "$source/$name" "$app/$name"; done
systemctl restart is373-portfolio
systemctl is-active --quiet is373-portfolio
curl --fail --silent --show-error --retry 10 --retry-delay 1 --retry-connrefused https://dan38.duckdns.org/projects/lecture-to-learning -o "$work/group.html"
grep -q 'group-peer-review.md' "$work/group.html"
curl --fail --silent --show-error https://dan38.duckdns.org/projects/portfolio -o "$work/portfolio.html"
grep -q 'tested the portfolio with Megan' "$work/portfolio.html"
trap - ERR
echo "Peer records updated. Backup: $backup"
