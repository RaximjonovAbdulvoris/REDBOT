#!/usr/bin/env bash
# Run on the bot server from its checkout. Requires an existing .env.
set -euo pipefail
PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"
if [[ ! -f .env ]]; then
  echo 'Missing .env: configure the bot environment before deployment.' >&2
  exit 1
fi
if [[ ! -x venv/bin/python ]]; then
  echo 'Missing venv: run python3 -m venv venv first.' >&2
  exit 1
fi
if ! command -v systemctl >/dev/null; then
  echo 'This deployment requires a Linux server with systemd.' >&2
  exit 1
fi
if [[ $EUID -ne 0 ]]; then
  echo 'Run with sudo to install/update the systemd service.' >&2
  exit 1
fi
venv/bin/python -m pip install -r requirements.txt
# Validate code before stopping a previously running instance.
venv/bin/python -m compileall -q bot
SERVICE_FILE=/etc/systemd/system/redbot.service
cat > "$SERVICE_FILE" <<EOF
[Unit]
Description=RED TAXI Telegram bot
Wants=network-online.target
After=network-online.target
StartLimitIntervalSec=0

[Service]
Type=simple
WorkingDirectory=$PROJECT_DIR
EnvironmentFile=$PROJECT_DIR/.env
Environment=PYTHONUNBUFFERED=1
ExecStart=$PROJECT_DIR/venv/bin/python -m bot.main
Restart=always
RestartSec=5
TimeoutStopSec=90

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable redbot.service
systemctl restart redbot.service
systemctl is-active redbot.service
