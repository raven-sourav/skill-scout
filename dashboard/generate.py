#!/usr/bin/env python3
"""
Skill Scout Dashboard Generator — Decision-First Design

Built on first principles:
1. The dashboard exists to help you DECIDE (install/skip/watch), not just browse
2. Every view answers a specific question you have during your Monday review
3. Information hierarchy follows your decision flow:
   Action needed → What's new → Patterns → Deep dive

Run after each scan: python3 dashboard/generate.py
"""

import json
import os
import re
import glob
from datetime import datetime
from pathlib import Path
from collections import defaultdict

SCRIPT_DIR = Path(__file__).parent
SKILL_SCOUT_DIR = SCRIPT_DIR.parent
WATCHLIST_PATH = SKILL_SCOUT_DIR / "watchlist.json"
REPORTS_DIR = SKILL_SCOUT_DIR / "reports"
OUTPUT_PATH = SCRIPT_DIR / "index.html"


def load_watchlist():
    with open(WATCHLIST_PATH) as f:
        return json.load(f)


def get_all_reports():
    """Get all reports sorted newest first."""
    reports = sorted(glob.glob(str(REPORTS_DIR / "*.md")), reverse=True)
    result = []
    for r in reports:
        with open(r) as f:
            content = f.read()
        result.append({"name": os.path.basename(r), "content": content})
    return result


def escape_html(text):
    if not text:
        return ""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def md_to_html(md_text):
    """Convert markdown report to HTML."""
    lines = md_text.split("\n")
    html_lines = []
    in_table = False
    in_code = False

    for line in lines:
        if line.strip().startswith("```"):
            if in_code:
                html_lines.append("</code></pre>")
                in_code = False
            else:
                html_lines.append("<pre><code>")
                in_code = True
            continue
        if in_code:
            html_lines.append(escape_html(line))
            continue

        if line.startswith("### "):
            html_lines.append(f'<h4>{process_inline(line[4:])}</h4>')
            continue
        if line.startswith("## "):
            html_lines.append(f'<h3>{process_inline(line[3:])}</h3>')
            continue
        if line.startswith("# "):
            html_lines.append(f'<h2>{process_inline(line[2:])}</h2>')
            continue

        if line.strip() == "---":
            html_lines.append("<hr>")
            if in_table:
                html_lines.append("</table></div>")
                in_table = False
            continue

        if "|" in line and line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if all(set(c) <= set("- :") for c in cells):
                continue
            if not in_table:
                html_lines.append('<div class="table-wrap"><table>')
                in_table = True
                tag = "th"
            else:
                tag = "td"
            row = "".join(f"<{tag}>{process_inline(c)}</{tag}>" for c in cells)
            html_lines.append(f"<tr>{row}</tr>")
            continue
        elif in_table:
            html_lines.append("</table></div>")
            in_table = False

        line_html = process_inline(line)

        if line.strip().startswith("- "):
            html_lines.append(f'<li>{line_html.strip()[2:]}</li>')
            continue

        if line.strip():
            html_lines.append(f"<p>{line_html}</p>")

    if in_table:
        html_lines.append("</table></div>")

    return "\n".join(html_lines)


def process_inline(text):
    """Process bold, links, and code in inline text."""
    text = escape_html(text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'`(.+?)`', r'<code class="inline">\1</code>', text)
    return text


def generate_html(data, reports):
    items = data.get("items", [])
    builders = data.get("followed_builders", [])
    last_scan = data.get("last_scan", "N/A")
    scan_count = data.get("scan_count", 0)

    # Decision buckets
    action_needed = [i for i in items if i["relevance"] >= 4 and i["status"] == "new"]
    recently_found = sorted(items, key=lambda x: x.get("found", ""), reverse=True)
    installed = [i for i in items if i["status"] == "installed"]
    watching = [i for i in items if i["status"] == "watching"]

    # Stats
    total = len(items)
    by_category = defaultdict(int)
    by_domain = defaultdict(int)
    by_source = defaultdict(int)
    by_status = defaultdict(int)
    by_relevance = defaultdict(int)
    builder_items = defaultdict(list)

    for item in items:
        by_category[item.get("category", "Unknown")] += 1
        by_domain[item.get("domain", "Unknown")] += 1
        by_source[item.get("source", "Unknown")] += 1
        by_status[item.get("status", "unknown")] += 1
        by_relevance[item.get("relevance", 0)] += 1
        bname = item.get("builder", {}).get("name", "Unknown")
        builder_items[bname].append(item)

    # Top domains (sorted by count)
    top_domains = sorted(by_domain.items(), key=lambda x: -x[1])
    top_categories = sorted(by_category.items(), key=lambda x: -x[1])
    top_sources = sorted(by_source.items(), key=lambda x: -x[1])

    # Items and filter data as JSON for JS
    items_json = json.dumps(items)
    categories_list = json.dumps(sorted(by_category.keys()))
    domains_list = json.dumps(sorted(by_domain.keys()))
    statuses_list = json.dumps(sorted(by_status.keys()))
    sources_list = json.dumps(sorted(by_source.keys()))

    # Report HTML
    latest_report_html = ""
    if reports:
        latest_report_html = md_to_html(reports[0]["content"])

    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Build action cards HTML
    action_cards_html = ""
    for item in action_needed:
        b = item.get("builder", {})
        bname = escape_html(b.get("name", "Unknown"))
        btype = escape_html(b.get("type", ""))
        url = escape_html(item.get("url", ""))
        install = escape_html(item.get("install_cmd", ""))
        action_cards_html += f"""
        <div class="action-card rel-{item['relevance']}">
          <div class="action-header">
            <div class="action-score">{item['relevance']}</div>
            <div class="action-title-group">
              <h3>{'<a href="' + url + '" target="_blank">' if url else ''}{escape_html(item['name'])}{'</a>' if url else ''}</h3>
              <span class="action-builder">by {bname} ({btype})</span>
            </div>
            <div class="action-tags">
              <span class="pill cat">{escape_html(item.get('category', ''))}</span>
              <span class="pill dom">{escape_html(item.get('domain', ''))}</span>
            </div>
          </div>
          <p class="action-notes">{escape_html(item.get('notes', ''))}</p>
          {f'<div class="action-install"><code>{install}</code></div>' if install else ''}
          <div class="action-buttons">
            <span class="action-source">via {escape_html(item.get('source', ''))}</span>
            <span class="action-date">{escape_html(item.get('found', ''))}</span>
          </div>
        </div>"""

    # Builder cards
    builder_cards_html = ""
    for b in builders:
        # Find items by this builder
        b_items = builder_items.get(b["name"], [])
        items_html = "".join(
            f'<li><strong>{escape_html(i["name"])}</strong> <span class="pill-sm rel-{i["relevance"]}">{i["relevance"]}</span></li>'
            for i in b_items
        )
        builder_cards_html += f"""
        <div class="builder-card">
          <div class="builder-header">
            <h3>@{escape_html(b['name'])}</h3>
            <span class="builder-meta">{escape_html(b.get('type', ''))} &middot; {escape_html(b.get('platform', ''))}</span>
          </div>
          <p class="builder-reason">{escape_html(b.get('reason', ''))}</p>
          {'<ul class="builder-items">' + items_html + '</ul>' if items_html else ''}
        </div>"""

    # Domain breakdown bars
    def make_bars(entries, color_start):
        colors = ['#6c5ce7','#00b894','#74b9ff','#fdcb6e','#e17055','#fd79a8','#a29bfe','#55efc4','#81ecec','#fab1a0','#00cec9','#ff7675']
        max_val = max((v for _, v in entries), default=1)
        html = ""
        for i, (label, count) in enumerate(entries):
            pct = (count / max_val) * 100
            c = colors[(color_start + i) % len(colors)]
            html += f"""
            <div class="bar-row">
              <span class="bar-label" title="{escape_html(label)}">{escape_html(label)}</span>
              <div class="bar-track">
                <div class="bar-fill" style="width:{pct}%;background:{c}">{count}</div>
              </div>
            </div>"""
        return html

    cat_bars = make_bars(top_categories, 0)
    dom_bars = make_bars(top_domains, 3)
    src_bars = make_bars(top_sources, 6)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Skill Scout — Weekly Intelligence Dashboard</title>
<style>
/* ===== DESIGN SYSTEM =====
   Built on first principles:
   - Dark UI reduces eye strain for weekly review sessions
   - Color encodes decision urgency (green=act, blue=consider, amber=watch)
   - Cards group by decision context, not data structure
   - Progressive disclosure: summary → detail → raw report
*/

:root {{
  --bg: #0c0e14;
  --surface: #151821;
  --surface-raised: #1c2030;
  --surface-hover: #222640;
  --border: #262a3d;
  --border-focus: #4a3f8f;
  --text: #e8eaf0;
  --text-secondary: #9197ab;
  --text-tertiary: #636980;
  --accent: #7c6cf0;
  --accent-soft: #a39af5;
  --green: #34d399;
  --green-bg: rgba(52,211,153,0.08);
  --green-border: rgba(52,211,153,0.2);
  --blue: #60a5fa;
  --blue-bg: rgba(96,165,250,0.08);
  --blue-border: rgba(96,165,250,0.2);
  --amber: #fbbf24;
  --amber-bg: rgba(251,191,36,0.08);
  --amber-border: rgba(251,191,36,0.2);
  --red: #f87171;
  --pink: #f472b6;
  --radius: 10px;
  --radius-lg: 14px;
  --shadow: 0 1px 3px rgba(0,0,0,0.3);
  --font: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', system-ui, sans-serif;
  --mono: 'SF Mono', 'JetBrains Mono', 'Fira Code', monospace;
}}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: var(--font); background: var(--bg); color: var(--text); line-height: 1.6; }}

/* ===== HEADER ===== */
.header {{
  padding: 28px 40px 20px;
  border-bottom: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}}

.header-left h1 {{
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.3px;
  display: flex;
  align-items: center;
  gap: 10px;
}}

.header-left h1 .icon {{
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, var(--accent), #a78bfa);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
}}

.header-left .subtitle {{
  color: var(--text-tertiary);
  font-size: 13px;
  margin-top: 2px;
}}

.header-right {{
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: var(--text-secondary);
}}

.header-right .meta-item {{
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}}

.header-right .meta-value {{
  font-weight: 600;
  color: var(--text);
}}

/* ===== LAYOUT ===== */
.container {{ max-width: 1440px; margin: 0 auto; padding: 24px 40px; }}

/* ===== DECISION SECTION: What needs your attention ===== */
.section {{ margin-bottom: 36px; }}
.section-header {{
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 16px;
}}

.section-title {{
  font-size: 15px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  color: var(--text-secondary);
}}

.section-count {{
  font-size: 13px;
  color: var(--text-tertiary);
}}

/* Quick stats row */
.quick-stats {{
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
  margin-bottom: 28px;
}}

.qs-card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px 20px;
  position: relative;
  overflow: hidden;
}}

.qs-card::before {{
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
}}

.qs-card.act::before {{ background: var(--green); }}
.qs-card.consider::before {{ background: var(--blue); }}
.qs-card.watch::before {{ background: var(--amber); }}
.qs-card.total::before {{ background: var(--accent); }}
.qs-card.builders::before {{ background: var(--pink); }}

.qs-number {{
  font-size: 32px;
  font-weight: 700;
  line-height: 1;
}}

.qs-card.act .qs-number {{ color: var(--green); }}
.qs-card.consider .qs-number {{ color: var(--blue); }}
.qs-card.watch .qs-number {{ color: var(--amber); }}
.qs-card.total .qs-number {{ color: var(--accent-soft); }}
.qs-card.builders .qs-number {{ color: var(--pink); }}

.qs-label {{
  font-size: 12px;
  color: var(--text-tertiary);
  margin-top: 4px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}}

.qs-desc {{
  font-size: 11px;
  color: var(--text-tertiary);
  margin-top: 2px;
  font-style: italic;
}}

/* ===== NAVIGATION TABS ===== */
.nav {{
  display: flex;
  gap: 2px;
  margin-bottom: 24px;
  background: var(--surface);
  border-radius: var(--radius);
  padding: 4px;
  border: 1px solid var(--border);
  width: fit-content;
}}

.nav-btn {{
  padding: 8px 20px;
  border: none;
  background: none;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  border-radius: 7px;
  transition: all 0.15s;
  font-family: var(--font);
}}

.nav-btn:hover {{ color: var(--text); background: var(--surface-hover); }}
.nav-btn.active {{ color: var(--text); background: var(--surface-raised); box-shadow: var(--shadow); }}

/* ===== TAB PANELS ===== */
.panel {{ display: none; }}
.panel.active {{ display: block; }}

/* ===== ACTION CARDS (Decision-first) ===== */
.action-grid {{ display: grid; gap: 12px; }}

.action-card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px 24px;
  transition: border-color 0.2s;
}}

.action-card:hover {{ border-color: var(--border-focus); }}

.action-card.rel-5 {{ border-left: 3px solid var(--green); }}
.action-card.rel-4 {{ border-left: 3px solid var(--blue); }}

.action-header {{
  display: flex;
  align-items: flex-start;
  gap: 14px;
  flex-wrap: wrap;
}}

.action-score {{
  width: 38px;
  height: 38px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 16px;
  flex-shrink: 0;
}}

.rel-5 .action-score {{ background: var(--green-bg); color: var(--green); border: 1px solid var(--green-border); }}
.rel-4 .action-score {{ background: var(--blue-bg); color: var(--blue); border: 1px solid var(--blue-border); }}

.action-title-group {{ flex: 1; min-width: 200px; }}
.action-title-group h3 {{ font-size: 16px; font-weight: 600; }}
.action-title-group h3 a {{ color: var(--text); text-decoration: none; }}
.action-title-group h3 a:hover {{ color: var(--accent-soft); }}
.action-builder {{ font-size: 12px; color: var(--text-tertiary); }}

.action-tags {{ display: flex; gap: 6px; flex-wrap: wrap; align-self: center; }}

.pill {{
  font-size: 11px;
  padding: 3px 10px;
  border-radius: 20px;
  font-weight: 500;
  white-space: nowrap;
}}

.pill.cat {{ background: rgba(124,108,240,0.12); color: var(--accent-soft); }}
.pill.dom {{ background: rgba(244,114,182,0.1); color: var(--pink); }}
.pill.src {{ background: rgba(96,165,250,0.1); color: var(--blue); }}
.pill.status {{ padding: 2px 8px; font-size: 10px; }}
.pill.status-new {{ background: var(--green-bg); color: var(--green); }}
.pill.status-watching {{ background: var(--amber-bg); color: var(--amber); }}
.pill.status-installed {{ background: rgba(124,108,240,0.15); color: var(--accent-soft); }}
.pill.status-evaluated {{ background: var(--blue-bg); color: var(--blue); }}
.pill.status-skipped {{ background: rgba(99,105,128,0.2); color: var(--text-tertiary); }}

.pill-sm {{
  font-size: 10px;
  padding: 1px 6px;
  border-radius: 10px;
  font-weight: 600;
}}

.pill-sm.rel-5 {{ background: var(--green-bg); color: var(--green); }}
.pill-sm.rel-4 {{ background: var(--blue-bg); color: var(--blue); }}
.pill-sm.rel-3 {{ background: var(--amber-bg); color: var(--amber); }}

.action-notes {{
  font-size: 14px;
  color: var(--text-secondary);
  margin: 10px 0 0 52px;
  line-height: 1.5;
}}

.action-install {{
  margin: 10px 0 0 52px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 8px 12px;
  overflow-x: auto;
}}

.action-install code {{
  font-family: var(--mono);
  font-size: 12px;
  color: var(--green);
}}

.action-buttons {{
  display: flex;
  justify-content: space-between;
  margin-top: 10px;
  padding-left: 52px;
  font-size: 12px;
  color: var(--text-tertiary);
}}

/* ===== PATTERNS (Breakdown charts) ===== */
.patterns-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
  gap: 16px;
}}

.chart-card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px 24px;
}}

.chart-card h3 {{
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.6px;
  color: var(--text-tertiary);
  margin-bottom: 16px;
}}

.bar-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }}
.bar-label {{
  width: 130px;
  font-size: 13px;
  text-align: right;
  color: var(--text-secondary);
  flex-shrink: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}}

.bar-track {{
  flex: 1;
  height: 22px;
  background: var(--bg);
  border-radius: 4px;
  overflow: hidden;
}}

.bar-fill {{
  height: 100%;
  border-radius: 4px;
  display: flex;
  align-items: center;
  padding-left: 8px;
  font-size: 11px;
  font-weight: 600;
  min-width: 24px;
  color: var(--text);
  transition: width 0.5s ease;
}}

/* ===== BUILDERS ===== */
.builders-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 16px;
}}

.builder-card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px 24px;
  transition: border-color 0.2s;
}}

.builder-card:hover {{ border-color: var(--border-focus); }}

.builder-header {{
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 8px;
}}

.builder-header h3 {{
  font-size: 16px;
  font-weight: 600;
  color: var(--accent-soft);
}}

.builder-meta {{
  font-size: 12px;
  color: var(--text-tertiary);
}}

.builder-reason {{
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 10px;
}}

.builder-items {{
  list-style: none;
  padding: 0;
}}

.builder-items li {{
  font-size: 13px;
  padding: 4px 0;
  border-top: 1px solid var(--border);
  display: flex;
  align-items: center;
  gap: 8px;
}}

/* ===== FULL WATCHLIST ===== */
.filters {{
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
  flex-wrap: wrap;
  align-items: center;
}}

.filter-input, .filter-select {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 14px;
  color: var(--text);
  font-size: 13px;
  font-family: var(--font);
  outline: none;
  transition: border-color 0.2s;
}}

.filter-input:focus, .filter-select:focus {{ border-color: var(--accent); }}
.filter-input {{ width: 240px; }}

.items-count {{
  font-size: 12px;
  color: var(--text-tertiary);
  margin-bottom: 12px;
}}

/* ===== REPORT ===== */
.report-container {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 32px 36px;
  line-height: 1.8;
}}

.report-container h2 {{ font-size: 20px; color: var(--accent-soft); margin: 24px 0 10px; }}
.report-container h3 {{ font-size: 17px; margin: 18px 0 8px; }}
.report-container h4 {{ font-size: 14px; margin: 14px 0 6px; }}
.report-container hr {{ border: none; border-top: 1px solid var(--border); margin: 20px 0; }}
.report-container li {{ margin-left: 20px; margin-bottom: 4px; font-size: 14px; }}
.report-container strong {{ color: var(--text); }}
.report-container p {{ margin-bottom: 6px; font-size: 14px; }}
.report-container pre {{ background: var(--bg); padding: 12px; border-radius: 8px; overflow-x: auto; margin: 10px 0; }}
.report-container code {{ font-family: var(--mono); font-size: 13px; }}
.report-container code.inline {{ background: var(--bg); padding: 1px 5px; border-radius: 3px; font-size: 12px; }}
.report-container .table-wrap {{ overflow-x: auto; margin: 10px 0; }}
.report-container table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
.report-container th, .report-container td {{ padding: 8px 12px; border: 1px solid var(--border); text-align: left; }}
.report-container th {{ background: var(--bg); font-weight: 600; }}
.report-container a {{ color: var(--blue); text-decoration: none; }}

.empty-state {{
  text-align: center;
  padding: 60px;
  color: var(--text-tertiary);
  font-size: 14px;
}}

/* ===== RESPONSIVE ===== */
@media (max-width: 768px) {{
  .container {{ padding: 16px; }}
  .header {{ padding: 16px; flex-direction: column; gap: 12px; }}
  .header-right {{ justify-content: flex-start; }}
  .quick-stats {{ grid-template-columns: repeat(2, 1fr); }}
  .action-header {{ flex-direction: column; }}
  .action-notes, .action-install, .action-buttons {{ margin-left: 0; }}
  .filters {{ flex-direction: column; }}
  .filter-input {{ width: 100%; }}
  .patterns-grid {{ grid-template-columns: 1fr; }}
}}
</style>
</head>
<body>

<!-- ===== HEADER ===== -->
<div class="header">
  <div class="header-left">
    <h1>
      <span class="icon">S</span>
      Skill Scout
    </h1>
    <div class="subtitle">Weekly intelligence on skills, MCPs & AI tools for your stack</div>
  </div>
  <div class="header-right">
    <div class="meta-item">
      <span class="meta-value">{last_scan}</span>
      <span>Last Scan</span>
    </div>
    <div class="meta-item">
      <span class="meta-value">{scan_count}</span>
      <span>Total Scans</span>
    </div>
    <div class="meta-item">
      <span class="meta-value">{generated_at}</span>
      <span>Generated</span>
    </div>
  </div>
</div>

<div class="container">

  <!-- ===== QUICK STATS — "What's the state of my watchlist?" ===== -->
  <div class="quick-stats">
    <div class="qs-card act">
      <div class="qs-number">{len(action_needed)}</div>
      <div class="qs-label">Action Needed</div>
      <div class="qs-desc">Score 4-5, status new</div>
    </div>
    <div class="qs-card total">
      <div class="qs-number">{total}</div>
      <div class="qs-label">Total Tracked</div>
      <div class="qs-desc">All discoveries</div>
    </div>
    <div class="qs-card consider">
      <div class="qs-number">{by_relevance.get(5, 0)}</div>
      <div class="qs-label">Must-Have (5)</div>
      <div class="qs-desc">Directly solves gaps</div>
    </div>
    <div class="qs-card watch">
      <div class="qs-number">{by_relevance.get(3, 0) + by_relevance.get(2, 0)}</div>
      <div class="qs-label">Watching</div>
      <div class="qs-desc">Interesting, not urgent</div>
    </div>
    <div class="qs-card builders">
      <div class="qs-number">{len(builders)}</div>
      <div class="qs-label">Builders Followed</div>
      <div class="qs-desc">Indie & orgs</div>
    </div>
  </div>

  <!-- ===== NAVIGATION ===== -->
  <div class="nav">
    <button class="nav-btn active" data-tab="action">Action Needed</button>
    <button class="nav-btn" data-tab="watchlist">Full Watchlist</button>
    <button class="nav-btn" data-tab="patterns">Patterns</button>
    <button class="nav-btn" data-tab="builders">Builders</button>
    <button class="nav-btn" data-tab="report">Latest Report</button>
  </div>

  <!-- ===== TAB: ACTION NEEDED — "What should I install/evaluate this week?" ===== -->
  <div id="panel-action" class="panel active">
    <div class="section">
      <div class="section-header">
        <span class="section-title">Decisions awaiting your review</span>
        <span class="section-count">{len(action_needed)} items scored 4+ with status "new"</span>
      </div>
      {f'<div class="action-grid">{action_cards_html}</div>' if action_cards_html else '<div class="empty-state">Nothing needs action right now. All high-relevance items have been triaged.</div>'}
    </div>
  </div>

  <!-- ===== TAB: FULL WATCHLIST — "Let me browse everything" ===== -->
  <div id="panel-watchlist" class="panel">
    <div class="filters">
      <input type="text" class="filter-input" id="search" placeholder="Search name, domain, builder..." oninput="filterItems()">
      <select class="filter-select" id="f-relevance" onchange="filterItems()">
        <option value="">All Relevance</option>
        <option value="5">5 — Must-Have</option>
        <option value="4">4 — High Value</option>
        <option value="3">3 — Watching</option>
        <option value="2">2 — Peripheral</option>
      </select>
      <select class="filter-select" id="f-category" onchange="filterItems()">
        <option value="">All Categories</option>
      </select>
      <select class="filter-select" id="f-status" onchange="filterItems()">
        <option value="">All Statuses</option>
      </select>
      <select class="filter-select" id="f-source" onchange="filterItems()">
        <option value="">All Sources</option>
      </select>
      <select class="filter-select" id="f-sort" onchange="filterItems()">
        <option value="relevance-desc">Relevance (high first)</option>
        <option value="name-asc">Name (A-Z)</option>
        <option value="date-desc">Date (newest)</option>
      </select>
    </div>
    <div id="items-count" class="items-count"></div>
    <div id="items-grid" class="action-grid"></div>
  </div>

  <!-- ===== TAB: PATTERNS — "What trends am I seeing?" ===== -->
  <div id="panel-patterns" class="panel">
    <div class="patterns-grid">
      <div class="chart-card">
        <h3>By Category</h3>
        <div class="bar-chart">{cat_bars}</div>
      </div>
      <div class="chart-card">
        <h3>By Domain</h3>
        <div class="bar-chart">{dom_bars}</div>
      </div>
      <div class="chart-card">
        <h3>By Discovery Source</h3>
        <div class="bar-chart">{src_bars}</div>
      </div>
    </div>
  </div>

  <!-- ===== TAB: BUILDERS — "Who's building things I care about?" ===== -->
  <div id="panel-builders" class="panel">
    <div class="builders-grid">
      {builder_cards_html if builder_cards_html else '<div class="empty-state">No builders followed yet.</div>'}
    </div>
  </div>

  <!-- ===== TAB: REPORT — "Show me the raw scan output" ===== -->
  <div id="panel-report" class="panel">
    {f'<div class="report-container">{latest_report_html}</div>' if latest_report_html else '<div class="empty-state">No reports generated yet. Run a scan first.</div>'}
  </div>

</div>

<script>
/* ===== DATA ===== */
const items = {items_json};
const categories = {categories_list};
const domains = {domains_list};
const statuses = {statuses_list};
const sources = {sources_list};

/* ===== POPULATE FILTERS ===== */
function populateSelect(id, values) {{
  const el = document.getElementById(id);
  values.forEach(v => {{
    const o = document.createElement('option');
    o.value = v;
    o.textContent = v;
    el.appendChild(o);
  }});
}}
populateSelect('f-category', categories);
populateSelect('f-status', statuses);
populateSelect('f-source', sources);

/* ===== TAB SWITCHING ===== */
document.querySelectorAll('.nav-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('panel-' + btn.dataset.tab).classList.add('active');
  }});
}});

/* ===== RENDER WATCHLIST ITEM ===== */
function esc(str) {{
  if (!str) return '';
  return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}}

function renderItem(item) {{
  const b = item.builder || {{}};
  const bName = b.name || 'Unknown';
  const bLink = b.github ? 'https://' + b.github : (b.profile || '');
  const url = item.url || '';
  const install = item.install_cmd || '';

  return `
    <div class="action-card rel-${{item.relevance}}">
      <div class="action-header">
        <div class="action-score">${{item.relevance}}</div>
        <div class="action-title-group">
          <h3>${{url ? `<a href="${{esc(url)}}" target="_blank">${{esc(item.name)}}</a>` : esc(item.name)}}</h3>
          <span class="action-builder">by ${{bLink ? `<a href="${{esc(bLink)}}" target="_blank" style="color:var(--accent-soft);text-decoration:none">${{esc(bName)}}</a>` : esc(bName)}} (${{esc(b.type || '')}})</span>
        </div>
        <div class="action-tags">
          <span class="pill cat">${{esc(item.category)}}</span>
          <span class="pill dom">${{esc(item.domain)}}</span>
          <span class="pill status status-${{item.status || 'new'}}">${{esc(item.status || 'new')}}</span>
        </div>
      </div>
      <p class="action-notes">${{esc(item.notes)}}</p>
      ${{install ? `<div class="action-install"><code>${{esc(install)}}</code></div>` : ''}}
      <div class="action-buttons">
        <span class="action-source">via ${{esc(item.source)}}</span>
        <span class="action-date">${{esc(item.found)}}</span>
      </div>
    </div>`;
}}

/* ===== FILTER & RENDER ===== */
function filterItems() {{
  const search = document.getElementById('search').value.toLowerCase();
  const rel = document.getElementById('f-relevance').value;
  const cat = document.getElementById('f-category').value;
  const stat = document.getElementById('f-status').value;
  const src = document.getElementById('f-source').value;
  const sort = document.getElementById('f-sort').value;

  let filtered = items.filter(item => {{
    if (rel && item.relevance != rel) return false;
    if (cat && item.category !== cat) return false;
    if (stat && item.status !== stat) return false;
    if (src && item.source !== src) return false;
    if (search) {{
      const hay = [item.name, item.domain, item.category, item.notes, item.builder?.name, item.source].join(' ').toLowerCase();
      if (!hay.includes(search)) return false;
    }}
    return true;
  }});

  if (sort === 'relevance-desc') filtered.sort((a,b) => b.relevance - a.relevance);
  else if (sort === 'name-asc') filtered.sort((a,b) => a.name.localeCompare(b.name));
  else if (sort === 'date-desc') filtered.sort((a,b) => (b.found||'').localeCompare(a.found||''));

  document.getElementById('items-count').textContent = `${{filtered.length}} of ${{items.length}} items`;
  document.getElementById('items-grid').innerHTML = filtered.length
    ? filtered.map(renderItem).join('')
    : '<div class="empty-state">No items match your filters.</div>';
}}

// Initial render
filterItems();
</script>

</body>
</html>"""
    return html


def main():
    print("Skill Scout Dashboard Generator")
    print("================================")

    print("Loading watchlist...")
    data = load_watchlist()
    print(f"  {len(data.get('items', []))} items tracked")

    print("Loading reports...")
    reports = get_all_reports()
    print(f"  {len(reports)} report(s) found")

    print("Generating dashboard...")
    html = generate_html(data, reports)

    os.makedirs(SCRIPT_DIR, exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        f.write(html)

    print(f"\nDashboard ready: {OUTPUT_PATH}")
    print(f"Open: file://{OUTPUT_PATH}")


if __name__ == "__main__":
    main()
