# Skill: Skill Scout — Trend Watcher for Claude Skills, MCPs & AI Tools

## Trigger
"Scan for new skills" / "What's trending" / "Skill scout report" / "Evaluate {skill-name}" / "New MCPs" / "What tools are people building"

## Purpose

Continuously discover, classify, and evaluate trending Claude Code skills, MCP servers,
prompt frameworks, and AI-assisted tools from across the ecosystem — including indie builders,
agencies, open-source contributors, and companies — so you always stay ahead of new superpowers.

---

## Sources

Load `sources.json` for the full registry. Sources are organized in 4 tiers:

| Tier | Sources | Signal Type |
|------|---------|-------------|
| **1 - Registries** | Smithery.ai, Glama.ai, mcp.so, npm, PyPI | Structured listings, install-ready |
| **2 - GitHub** | Trending repos, awesome lists, topic searches | Code quality, stars, activity |
| **3 - Community** | Reddit, X/Twitter, Discord, Dev.to, YouTube, Product Hunt | Buzz, builder launches, tutorials |
| **4 - Local** | `goose-skills/skills-index.json`, installed MCPs | Baseline to avoid duplicates |

---

## Discovery Keywords (6 clusters)

### Claude Ecosystem
`claude skill`, `claude code skill`, `claude mcp`, `claude agent`, `claude hook`,
`claude slash command`, `CLAUDE.md`, `.claude/commands`, `claude code tips`,
`claude code workflow`, `claude custom skill`

### MCP Universal
`mcp server`, `model context protocol`, `mcp tool`, `mcp resource`, `mcp-server-*`,
`@modelcontextprotocol`, `mcp client`, `mcp gateway`, `mcp plugin`, `mcp connector`,
`mcp integration`, `mcp bridge`, `stdio mcp`, `sse mcp`

### AI Coding Tools
`ai coding assistant`, `cursor rules`, `windsurf rules`, `codex cli`, `copilot extension`,
`aider`, `cline plugin`, `continue.dev`, `ai dev tools`, `ai pair programming`,
`vscode ai extension`, `ai terminal tool`, `ai shell`, `ai code review`

### Prompt Engineering
`system prompt`, `prompt template`, `prompt chain`, `mega prompt`, `prompt framework`,
`custom instructions`, `prompt library`, `prompt pattern`, `chain of thought template`,
`few-shot template`, `persona prompt`

### Automation & Agents
`ai agent`, `ai workflow`, `agent framework`, `tool use`, `function calling`, `agentic`,
`multi-agent`, `orchestration`, `n8n ai`, `make.com ai`, `zapier ai`, `ai pipeline`,
`agent sdk`, `agent loop`, `computer use`, `browser agent`, `web agent`

### Domain-Specific (Your Stack)
`marketing ai`, `content engine`, `social media automation`, `lead gen ai`,
`copywriting ai`, `newsletter automation`, `obsidian plugin ai`, `knowledge graph`,
`PKM ai`, `seo ai`, `ad copy generator`, `linkedin automation`, `twitter bot ai`,
`email marketing ai`, `funnel builder ai`, `landing page ai`, `scraping ai`,
`research assistant ai`, `competitive intelligence ai`

---

## Process

### Step 1 — Scan

Run discovery queries across all source tiers using keywords from each cluster.

**For registries (Tier 1):**
- WebFetch Smithery.ai, Glama.ai, mcp.so for new/trending MCP servers
- Search npm for packages matching `mcp-server-*`, `@modelcontextprotocol/*`
- Search PyPI for packages matching `mcp-*`, `claude-*`

**For GitHub (Tier 2):**
- Search trending repos: `gh search repos --topic=mcp-server --sort=stars`
- Search trending repos: `gh search repos --topic=claude-code --sort=stars`
- Check curated lists: `awesome-mcp-servers`, `awesome-claude`, `awesome-ai-tools`
- Search recent repos: `gh search repos "mcp server" --sort=updated --limit=20`

**For community (Tier 3):**
- WebSearch for recent posts on Reddit r/ClaudeAI, r/LocalLLaMA, r/MachineLearning
- WebSearch for X/Twitter posts with #claudecode, #mcp, #buildinpublic + AI tools
- WebSearch for Product Hunt AI tool launches (last 7 days)
- WebSearch for Dev.to / Hashnode articles: "I built an MCP server", "claude code skill"
- WebSearch for YouTube: "claude code tutorial", "mcp server demo" (recent uploads)

**For local baseline (Tier 4):**
- Read `goose-skills/skills-index.json` to know what's already cataloged
- Check `~/.claude/` for currently installed MCPs and skills

### Step 2 — Classify

For each discovery, assign:

```
Category:    Skill | MCP Server | Prompt Template | Agent Pattern | CLI Tool | Extension
Domain:      Marketing | Content | Dev Tooling | Data | Research | Automation | PKM | Other
Builder:     { name, type (indie/agency/company/open-source-org), github, profile }
Platform:    Claude Code | Cursor | Universal | Multi-platform
```

### Step 3 — Score Relevance

Rate each find on a 1-5 relevance scale based on your stack:

| Score | Meaning | Criteria |
|-------|---------|----------|
| **5** | Must-have | Directly solves a current workflow gap (marketing, content, PMM) |
| **4** | High value | Strong fit for your projects, active development |
| **3** | Interesting | Useful but not urgent, worth watching |
| **2** | Peripheral | Adjacent domain, might be useful someday |
| **1** | Low relevance | Cool but outside your workflow |

**High-relevance boosters (+1):**
- Marketing, content, copywriting, social media, lead gen domain
- Obsidian / PKM / knowledge management integration
- Works with Claude Code natively
- Active builder with multiple popular tools
- Published in last 30 days

**Low-relevance signals (-1):**
- Last updated > 6 months ago
- No documentation or examples
- Duplicate of something already in goose-skills
- Platform-locked to a tool you don't use

### Step 4 — Evaluate (for scores 4-5 only)

Deep-dive into high-relevance finds:

- **Quality check:** README quality, code structure, tests, examples
- **Adoption signals:** Stars, forks, npm/PyPI downloads, community mentions
- **Compatibility:** Does it install cleanly? Any conflicts with current setup?
- **Builder profile:** Who built it? What else have they built? Active maintainer?
- **Use case mapping:** Specifically how would YOU use this in your projects?

### Step 5 — Generate Report

Create a timestamped report in `reports/YYYY-MM-DD-scan.md`:

```markdown
# Skill Scout Report — {date}

## Summary
- Sources scanned: {count}
- New discoveries: {count}
- High relevance (4-5): {count}
- Added to watchlist: {count}

## Hot Finds (Score 4-5)

### {skill-name} — {one-line description}
- **Category:** MCP Server | **Domain:** Marketing
- **Builder:** @jane-doe (indie) — github.com/jane-doe
- **Stars:** 1.2k | **Last updated:** 3 days ago | **Platform:** Claude Code
- **Why it matters:** {specific use case for your projects}
- **Install:** `npx @jane-doe/mcp-social-scheduler`

## Worth Watching (Score 3)

- **{name}** — {description} | {builder} | ⭐ {stars}

## Ecosystem Pulse

- Total MCP servers on Smithery: {count} (+{delta} this week)
- Trending category: {category}
- Notable builder to follow: @{handle} — shipped {count} tools this month

## Skipped (Score 1-2)

<collapsed list for reference>
```

### Step 6 — Update Watchlist

Update `watchlist.json` with every discovery:

```json
{
  "slug": "mcp-social-scheduler",
  "name": "Social Scheduler MCP",
  "category": "MCP Server",
  "domain": "Marketing",
  "builder": {
    "name": "jane-doe",
    "type": "indie",
    "github": "github.com/jane-doe",
    "profile": "https://x.com/janedoe"
  },
  "source": "smithery",
  "url": "https://github.com/jane-doe/mcp-social-scheduler",
  "found": "2026-03-11",
  "relevance": 5,
  "status": "new",
  "notes": "Could automate PMM Brain content distribution to LinkedIn/X",
  "install_cmd": "npx @jane-doe/mcp-social-scheduler"
}
```

**Status lifecycle:** `new` → `evaluated` → `installed` | `skipped` | `watching`

---

## Sub-Commands

### Full Scan
**Trigger:** "Scan for new skills" / "What's trending"
Run all 6 steps. Produces a full report.

### Quick Pulse
**Trigger:** "Quick skill pulse" / "Anything new?"
Scan Tier 1 + 2 only (registries + GitHub). Faster, less noise.

### Deep Evaluate
**Trigger:** "Evaluate {skill-name}" / "Tell me about {mcp-name}"
Skip scan. Go straight to Step 4 for a specific skill/MCP. Include install instructions.

### Show Report
**Trigger:** "Skill scout report" / "Latest scan"
Display the most recent report from `reports/`.

### Show Watchlist
**Trigger:** "Show watchlist" / "What am I tracking"
Display `watchlist.json` grouped by status and sorted by relevance.

### Follow Builder
**Trigger:** "Follow builder @{handle}" / "Track this builder"
Add a builder to a follow list. Future scans prioritize their repos.

### Automated Loop
**Trigger:** "Start daily skill scout" / "Auto-scan skills"
Set up `/loop 24h` to run the full scan daily.

---

## Output Rules

1. Always attribute the builder — never present a community tool as if it's an official Anthropic product.
2. Include install commands when available.
3. Flag breaking changes or security concerns in MCP servers.
4. When a discovery overlaps with a goose-skill you already have, note the overlap and whether the new one is better.
5. Keep reports scannable — busy people skim, so lead with the highest-value finds.
6. Track the date each item was found so you can spot trends over time.
