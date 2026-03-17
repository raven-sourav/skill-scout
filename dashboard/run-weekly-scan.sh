#!/bin/bash
# Skill Scout — Weekly Monday Scan Runner
# Triggered by launchd every Monday at 9am
# 1. Runs a skill scout scan via Claude Code
# 2. Regenerates the dashboard HTML

set -euo pipefail

SCOUT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
DASHBOARD_DIR="$SCOUT_DIR/dashboard"
LOG_FILE="$DASHBOARD_DIR/scan.log"

echo "=== Skill Scout Weekly Scan ===" >> "$LOG_FILE"
echo "Started: $(date)" >> "$LOG_FILE"

# Step 1: Run the skill scout scan via Claude Code CLI
# Uses --print for non-interactive mode
claude --print "Run a full Skill Scout scan. Follow the process in skills/skill-scout/SKILL.md: scan all sources, classify, score, generate report, and update watchlist.json. Save the report to skills/skill-scout/reports/$(date +%Y-%m-%d)-scan.md" \
  --directory "$SCOUT_DIR/../.." \
  >> "$LOG_FILE" 2>&1 || echo "Scan had errors, check log" >> "$LOG_FILE"

# Step 2: Regenerate dashboard
python3 "$DASHBOARD_DIR/generate.py" >> "$LOG_FILE" 2>&1

echo "Completed: $(date)" >> "$LOG_FILE"
echo "---" >> "$LOG_FILE"

# Step 3: macOS notification
osascript -e 'display notification "Weekly scan complete. Dashboard updated." with title "Skill Scout"' 2>/dev/null || true
