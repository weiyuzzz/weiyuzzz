"""Render a public-only snapshot of the five selected repositories."""
from collections import Counter
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
import json

OWNER = "weiyuzzz"
REPOS = ["MacWinSync", "word-island", "netscope", "mini-ai-hub", "filter-bubble"]
COLORS = {"Rust": "#dea584", "Python": "#3776ab", "TypeScript": "#3178c6",
          "C": "#555555", "C++": "#f34b7d", "JavaScript": "#f1e05a"}
counts = Counter()
for name in REPOS:
    req = Request(f"https://api.github.com/repos/{OWNER}/{name}",
                  headers={"User-Agent": "weiyuzzz-profile-metrics",
                           "Accept": "application/vnd.github+json"})
    with urlopen(req, timeout=25) as response:
        data = json.load(response)
    if data.get("private") or data.get("owner", {}).get("login", "").lower() != OWNER:
        continue
    counts[data.get("language") or "Unspecified"] += 1

total = sum(counts.values())
if total == 0:
    raise RuntimeError("No public project data; retaining the previous metrics.")
items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
height = max(190, 110 + len(items) * 26)
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="620" height="{height}" viewBox="0 0 620 {height}" role="img" aria-label="Public featured repository languages">',
         f'<rect x="1" y="1" width="618" height="{height-2}" rx="12" fill="#f6f8fa" stroke="#d0d7de"/>',
         f'<g font-family="system-ui, sans-serif" fill="#24292f"><text x="24" y="32" font-size="17" font-weight="600">Featured projects · {total} public repositories</text><text x="24" y="55" font-size="12" fill="#57606a">Primary language by repository count</text></g>']
x = 24.0
for lang, n in items:
    color = COLORS.get(lang, "#8793a0")
    width = 572 * n / total
    parts.append(f'<rect x="{x:.3f}" y="72" width="{width:.3f}" height="12" fill="{color}"/>')
    x += width
for i, (lang, n) in enumerate(items):
    y = 108 + i * 26
    color = COLORS.get(lang, "#8793a0")
    noun = "project" if n == 1 else "projects"
    parts.append(f'<g font-family="system-ui, sans-serif" font-size="14" fill="#24292f"><circle cx="31" cy="{y}" r="5" fill="{color}"/><text x="44" y="{y+5}">{escape(lang)} · {n} {noun}</text></g>')
parts.append("</svg>")
Path("github-metrics.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")
