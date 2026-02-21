#!/usr/bin/env bash
set -e

cd ~/A1

# Activate venv
source /opt/shiny-venv/bin/activate

# If something is already using 8080, kill it (safe for your use-case)
PID=$(sudo lsof -t -iTCP:8080 -sTCP:LISTEN -n -P 2>/dev/null || true)
if [ -n "$PID" ]; then
  echo "Port 8080 is in use by PID $PID — killing it..."
  sudo kill -9 $PID || true
fi

# Print the external URL
IP=$(curl -4 -s ifconfig.me)
echo ""
echo "Open this in your browser:"
echo "http://$IP:8080"
echo ""

# Run the app
exec shiny run app.py --host 0.0.0.0 --port 8080
