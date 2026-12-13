#!/usr/bin/env bash
# Publish the engineering highlights to the existing DigitalOcean portfolio.
set -euo pipefail
deploy_highlights() (
    set -euo pipefail
    local release=fb9fed2e11b94d326c9db71ced29efcaaa9b8a59
    local app=/opt/is373-portfolio/app
    local site=https://dan38.duckdns.org
    local service=is373-portfolio
    local files=(brand.json portfolio.json portfolio_bot.py static/site.css templates/home.html templates/projects.html)
    local stage backup file
    test "$(id -u)" -eq 0 || { echo "Run this deployment with sudo." >&2; exit 1; }
    exec 9>/run/lock/is373-portfolio-update.lock
    flock -n 9 || { echo "Another deployment is running." >&2; exit 1; }
    systemctl is-active --quiet "$service"
    stage=$(mktemp -d)
    trap 'rm -rf -- "$stage"' EXIT
    curl -fsSL --retry 3 "https://codeload.github.com/dan38-cmyk/ai-portfolio/tar.gz/$release" -o "$stage/site.tar.gz"
    tar -xzf "$stage/site.tar.gz" -C "$stage"
    local src="$stage/ai-portfolio-$release/app"
    python3 -m json.tool "$src/portfolio.json" >/dev/null
    python3 -m json.tool "$src/brand.json" >/dev/null
    /opt/is373-portfolio/.venv/bin/python -m py_compile "$src/portfolio_bot.py"
    grep -q 'Engineering highlights' "$src/templates/home.html"
    grep -q 'VibeShift' "$src/templates/projects.html"
    backup=$(mktemp -d /opt/portfolio-before-highlights.XXXXXXXX)
    echo "Backup: $backup"
    for file in "${files[@]}"; do
        test -f "$app/$file" && test ! -L "$app/$file" || exit 1
        mkdir -p "$backup/$(dirname "$file")"
        cp -p "$app/$file" "$backup/$file"
    done
    restore_portfolio() {
        trap - ERR HUP INT TERM
        echo "Restoring previous portfolio files." >&2
        for file in "${files[@]}"; do
            cp -p "$backup/$file" "$app/$file"
        done
        systemctl restart "$service"
        exit 1
    }
    trap restore_portfolio ERR HUP INT TERM
    for file in "${files[@]}"; do
        install -o www-data -g www-data -m 644 "$src/$file" "$app/$file"
    done
    systemctl restart "$service"
    curl -fsSL --retry 8 --retry-connrefused --retry-delay 1 "$site/" -o "$stage/home"
    grep -q 'Engineering highlights' "$stage/home"
    curl -fsSL --retry 3 "$site/projects" -o "$stage/projects"
    grep -q 'VibeShift' "$stage/projects"
    grep -q 'Safety Locator' "$stage/projects"
    curl -fsSL --retry 3 "$site/projects/northline" -o "$stage/northline"
    grep -q 'Northline' "$stage/northline"
    trap - ERR HUP INT TERM
    echo "Portfolio highlights are live at $site/projects"
)
deploy_highlights
