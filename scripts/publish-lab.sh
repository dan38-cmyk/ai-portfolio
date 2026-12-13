#!/usr/bin/env bash
# Publish the interactive engineering lab to the existing DigitalOcean portfolio.
set -euo pipefail
publish_portfolio() (
    set -euo pipefail
    local release=4a33e9700484289b0f35bf4c3eb5c14ff608a335
    local app=/opt/is373-portfolio/app
    local site=https://dan38.duckdns.org
    local service=is373-portfolio
    local files=(
        evaluation.json
        features/lab.py
        main.py
        portfolio_bot.py
        static/architecture.js
        static/evidence.js
        static/experience.css
        static/home.js
        static/inventory-preview.jpg
        static/inventory.js
        static/lab.css
        static/match.js
        static/portfolio-chat.js
        static/recovery-preview.jpg
        static/recovery.js
        static/theme.js
        templates/base.html
        templates/home.html
        templates/journey.html
        templates/lab.html
        templates/lab_activity.html
        templates/lab_architecture.html
        templates/lab_evaluation.html
        templates/lab_inventory.html
        templates/lab_match.html
        templates/lab_recovery.html
        templates/lab_teaser.html
        templates/project_northline.html
        templates/project_portfolio.html
        templates/project_sql.html
        templates/project_task_manager.html
        templates/project_vibeshift.html
        templates/projects.html
        templates/skill_filter.html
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
    python3 -m json.tool "$src/evaluation.json" >/dev/null
    /opt/is373-portfolio/.venv/bin/python -m py_compile "$src/features/lab.py" "$src/../scripts/project_activity.py"
    python3 -m json.tool "$src/portfolio.json" >/dev/null
    python3 -m json.tool "$src/brand.json" >/dev/null
    /opt/is373-portfolio/.venv/bin/python -m py_compile "$src/portfolio_bot.py" "$src/main.py"
    grep -q 'Projects from 10 NJIT courses' "$src/templates/home.html"
    grep -q 'VibeShift' "$src/templates/projects.html"
    backup=$(mktemp -d /opt/portfolio-before-lab.XXXXXXXX)
    echo "Backup: $backup"
    for file in "${files[@]}"; do
        test -f "$src/$file" && test ! -L "$app/$file" || exit 1
        if [[ -f "$app/$file" ]]; then
            mkdir -p "$backup/$(dirname "$file")"
            cp -p "$app/$file" "$backup/$file"
        else
            case "$file" in
                evaluation.json|features/lab.py|static/architecture.js|static/evidence.js|static/experience.css|static/home.js|static/inventory-preview.jpg|static/inventory.js|static/lab.css|static/match.js|static/recovery-preview.jpg|static/recovery.js|static/theme.js|templates/journey.html|templates/lab.html|templates/lab_activity.html|templates/lab_architecture.html|templates/lab_evaluation.html|templates/lab_inventory.html|templates/lab_match.html|templates/lab_recovery.html|templates/lab_teaser.html|templates/skill_filter.html) ;;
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
    grep -q 'Projects from 10 NJIT courses' "$stage/home"
    grep -q 'recruiter-mode' "$stage/home"
    for slug in vibeshift task-manager safety-locator portfolio sql-assistant; do
        curl -fsSL --retry 3 "$site/projects/$slug" -o "$stage/$slug"
        grep -q 'class="steps"' "$stage/$slug"
    done
    curl -fsSL --retry 2 -H "Origin: $site" -H 'Content-Type: application/json' \
        -d '{"question":"May I request a resume?"}' "$site/api/portfolio-question" -o "$stage/contact.json"
    python3 -c 'import json, sys; assert json.load(open(sys.argv[1]))["status"] == "contact"' "$stage/contact.json"
    curl -fsSL --retry 3 "$site/projects" -o "$stage/projects"
    grep -q 'VibeShift' "$stage/projects"
    grep -q 'Safety Locator' "$stage/projects"
    curl -fsSL --retry 3 "$site/projects/northline" -o "$stage/northline"
    grep -q 'Northline' "$stage/northline"
    curl -fsS --retry 3 -D "$stage/headers" "$site/login" -o "$stage/login"
    grep -qi '^Permissions-Policy:' "$stage/headers"
    test "$(curl -sS -o /dev/null -w '%{http_code}' "$site/signup")" = 404
    curl -fsS --retry 3 "$site/projects/operations" -o "$stage/ops"
    curl -fsS --retry 3 "$site/status" -o "$stage/status"
    grep -q 'Service status' "$stage/status"
    grep -q 'Open the inventory dashboard' "$stage/home"
    for slug in inventory architecture recovery evaluation match activity; do
        curl -fsS --retry 2 "$site/lab/$slug" -o "$stage/lab-$slug"
        grep -q 'class="lab-nav"' "$stage/lab-$slug"
    done
    curl -fsS --retry 2 "$site/static/inventory.js" -o "$stage/js"
    grep -q "classify" "$stage/js"
    trap - ERR HUP INT TERM
    echo "Website update verified."
    install -o root -g root -m 644 "$src/../scripts/project_activity.py" /usr/local/lib/portfolio-activity.py
    cat > /etc/systemd/system/portfolio-activity.service <<'UNIT'
[Unit]
Description=Refresh public engineering activity
After=network-online.target
[Service]
Type=oneshot
User=portfolio-sample
Group=portfolio-sample
StateDirectory=portfolio-status
StateDirectoryMode=0755
NoNewPrivileges=yes
PrivateTmp=yes
ProtectHome=yes
ProtectSystem=strict
UMask=0022
TimeoutStartSec=60
ExecStart=/usr/bin/python3 -I /usr/local/lib/portfolio-activity.py /var/lib/portfolio-status
UNIT
    cat >/etc/systemd/system/portfolio-activity.timer <<'UNIT'
[Unit]
Description=Refresh portfolio GitHub activity twice an hour
[Timer]
OnCalendar=*-*-* *:03,33:00
Persistent=true
[Install]
WantedBy=timers.target
UNIT
    systemctl daemon-reload
    systemctl enable --now portfolio-activity.timer
    systemctl start portfolio-activity.service
    curl -fsS "$site/lab/activity" -o "$stage/feed"
    grep -q 'Recent commits' "$stage/feed"
    echo "Engineering lab and GitHub feed verified."
)
publish_portfolio
