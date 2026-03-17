# Skill Scout — AI Tool Discovery Engine

An automated radar that scans 30+ sources every Monday and tells you which AI tools actually matter for your work — before everyone else finds them.

Built with [Claude Code](https://docs.anthropic.com/en/docs/claude-code). No code written manually.

## How it works

```
SCAN → CLASSIFY → SCORE → EVALUATE → REPORT → DECIDE
 30+ sources   category    1-5 relevance   deep-dive    timestamped    act / watch
 4 tiers       + domain    to your stack    scores 4-5   + prioritized  / skip
               + builder                    only         + install-ready
```

### The 6-step pipeline

1. **Scan** — Hit 30+ sources across registries, GitHub, community platforms, and local setup
2. **Classify** — Tag each find by category (MCP Server, Skill, CLI Tool) and domain (Marketing, Reasoning, Research)
3. **Score** — Rate relevance 1-5 against your specific workflows with automated boosters and penalties
4. **Evaluate** — Deep-dive anything scoring 4-5: README quality, code structure, adoption signals, builder history
5. **Report** — Generate a timestamped markdown report with hot finds, ecosystem pulse, and install commands
6. **Update** — Add everything to a persistent watchlist that tracks status over time

## Source architecture

Sources are organized into four tiers by signal quality:

| Tier | Sources | Strength | Weakness |
|------|---------|----------|----------|
| **1 — Registries** | Smithery, Glama, mcp.so, npm, PyPI | Structured data, install commands | Lags behind cutting-edge |
| **2 — GitHub** | Trending repos, topic searches, awesome-lists | Catches tools in week 1 | Higher noise |
| **3 — Community** | Reddit, X, Hacker News, Dev.to, Discord | Early intent signals | Highest noise |
| **4 — Local** | Installed tools, current watchlist | Deduplication | — |

All sources configured in [`sources.json`](sources.json). Add a source = add one JSON object.

## Scoring system

| Score | Meaning | Action |
|-------|---------|--------|
| **5** | Must-have. Directly solves a workflow gap. | Install this week |
| **4** | High value. Strong fit, active development. | Evaluate and decide |
| **3** | Interesting. Worth tracking, not urgent. | Add to watchlist |
| **2** | Adjacent. Might be useful someday. | Note and move on |
| **1** | Outside your workflow. | Awareness only |

**Boosters (+1):** Marketing/content domain, Obsidian integration, Claude Code native, published < 30 days

**Penalties (-1):** Last updated > 6 months, no documentation, duplicate of installed tool

## Builder tracking

Skill Scout follows individual developers who ship high-scoring tools. When the weekly scan runs, it checks followed builders' GitHub profiles first.

Currently tracking 4 indie builders who account for 5 of 8 must-have discoveries from the first scan.

## Dashboard

A self-contained HTML dashboard with five tabs:

- **Action Needed** — Items scoring 4+, sorted by relevance, with install commands
- **Full Watchlist** — Filterable grid by search, relevance, category, status
- **Patterns** — Bar charts showing discoveries by category, domain, and source
- **Builders** — Cards for followed builders with shipped tools
- **Latest Report** — Full scan report rendered inline

Dark UI. Color-coded urgency (green = act, blue = consider, amber = watch). No dependencies.

## Automation

Runs every Monday at 9am via macOS launchd:

```bash
# Manual run
claude --print "Run skill-scout full scan" > reports/$(date +%Y-%m-%d)-scan.md
python3 dashboard/generate.py
open dashboard/index.html
```

The [`run-weekly-scan.sh`](dashboard/run-weekly-scan.sh) script handles the full cycle and sends a macOS notification on completion.

### Setting up the weekly schedule

```bash
# Create launchd plist (runs every Monday at 9am)
cat > ~/Library/LaunchAgents/com.skillscout.weekly.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.skillscout.weekly</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>/path/to/skill-scout/dashboard/run-weekly-scan.sh</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Weekday</key>
        <integer>1</integer>
        <key>Hour</key>
        <integer>9</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
</dict>
</plist>
EOF

# Load it
launchctl load ~/Library/LaunchAgents/com.skillscout.weekly.plist
```

## Project structure

```
skill-scout/
├── SKILL.md              ← Full process documentation (scan, classify, score, evaluate, report)
├── sources.json          ← 4-tier source registry (30+ sources with methods and scan paths)
├── watchlist.json        ← Tracked items with scores, status, builder attribution
├── reports/
│   └── 2026-03-11-scan.md  ← Latest scan: 28 discoveries, 16 action items, 8 must-haves
└── dashboard/
    ├── generate.py       ← Parses watchlist + reports → generates HTML dashboard
    ├── run-weekly-scan.sh  ← Automation script (scan + dashboard + notification)
    └── index.html        ← Generated dashboard (gitignored)
```

## First scan results (March 11, 2026)

- **28 total discoveries** across 30+ sources
- **16 scored 4-5** (action needed)
- **8 must-haves** (score 5) — dominated by reasoning and research tools
- **4 builders followed** (all indie)
- **Top find:** Sequential Thinking MCP (5,550+ installations, #1 most-used MCP server)
- **Ecosystem signal:** MCP servers (19) outnumber all other categories combined. Reasoning tools (6) are the dominant domain.
- **Security note:** 43% of community-built MCPs analyzed had critical flaws — always review code before installing

## Requirements

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) CLI
- Python 3.10+ (for dashboard generation)
- `gh` CLI (for GitHub source scanning in Tier 2)

## Part of a series

This is tool #4 in **Build with Claude Code for PMMs** — a series on building your own marketing tools without an engineering team:

1. [The Newsletter Knowledge Brain](https://github.com/raven-sourav/pmm-content-engine) — 861 posts, searchable and connected
2. [The PMM Improvement Model](https://github.com/raven-sourav/master-reviewer) — 29-dimension performance framework
3. Making the Growth Story Visible — Dashboards for coaching conversations
4. **The Skill Scout** — Automated AI tool discovery (this repo)

## License

MIT
