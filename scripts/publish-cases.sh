#!/usr/bin/env bash
# Publish the case studies to the existing DigitalOcean portfolio.
set -euo pipefail
publish_portfolio() (
    set -euo pipefail
    local release=6e13364e34d01e7d5d740bc106968f41f3694ae4
    local app=/opt/is373-portfolio/app
    local site=https://dan38.duckdns.org
    local service=is373-portfolio
    local files=(
        brand.json
        main.py
        portfolio_bot.py
        static/portfolio-chat.js
        static/site.css
        templates/base.html
        templates/flow.html
        templates/home.html
        templates/project_northline.html
        templates/project_portfolio.html
        templates/project_safety_locator.html
        templates/project_sql.html
        templates/project_task_manager.html
        templates/project_vibeshift.html
        templates/projects.html
    )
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
    /opt/is373-portfolio/.venv/bin/python -m py_compile "$src/portfolio_bot.py" "$src/main.py"
    grep -q 'Request resume on LinkedIn' "$src/templates/home.html"
    grep -q 'VibeShift' "$src/templates/projects.html"
    backup=$(mktemp -d /opt/portfolio-before-cases.XXXXXXXX)
    echo "Backup: $backup"
    for file in "${files[@]}"; do
        test -f "$src/$file" && test ! -L "$app/$file" || exit 1
        if [[ -f "$app/$file" ]]; then
            mkdir -p "$backup/$(dirname "$file")"
            cp -p "$app/$file" "$backup/$file"
        else
            case "$file" in
                templates/flow.html|templates/project_safety_locator.html|templates/project_task_manager.html|templates/project_vibeshift.html) ;;
                *) echo "Missing expected $file" >&2; exit 1 ;;
            esac
        fi
    done
    restore_portfolio() {
        trap - ERR HUP INT TERM
        echo "Restoring previous portfolio files." >&2
        for file in "${files[@]}"; do
            if [[ -f "$backup/$file" ]]; then
                cp -p "$backup/$file" "$app/$file"
            else
                rm -f -- "$app/$file"
            fi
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
    grep -q 'Request resume on LinkedIn' "$stage/home"
    grep -q 'recruiter-mode' "$stage/home"
    for slug in vibeshift task-manager safety-locator portfolio sql-assistant; do
        curl -fsSL --retry 3 "$site/projects/$slug" -o "$stage/$slug"
        grep -q 'class="steps"' "$stage/$slug"
    done
    curl -fsSL --retry 2 -H 'Content-Type: application/json' \
        -d '{"question":"May I request a resume?"}' "$site/api/portfolio-question" -o "$stage/contact.json"
    python3 -c 'import json, sys; assert json.load(open(sys.argv[1]))["status"] == "contact"' "$stage/contact.json"
    curl -fsSL --retry 3 "$site/projects" -o "$stage/projects"
    grep -q 'VibeShift' "$stage/projects"
    grep -q 'Safety Locator' "$stage/projects"
    curl -fsSL --retry 3 "$site/projects/northline" -o "$stage/northline"
    grep -q 'Northline' "$stage/northline"
    trap - ERR HUP INT TERM
    echo "Portfolio update verified at $site/"
)
publish_portfolio
