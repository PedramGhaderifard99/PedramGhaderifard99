#!/usr/bin/env python3
"""Build the SVG cards shown in the profile README.

With GITHUB_TOKEN set, live data comes from the GitHub GraphQL API.
Without it (or if the API call fails), the data in cards/data.json is used.
Only the Python standard library is needed.
"""
import datetime as dt
import html
import json
import os
import pathlib
import urllib.request

USER = os.environ.get("PROFILE_USER", "PedramGhaderifard99")
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "cards"
W = 840

# Palette
BG, BG2, LINE = "#0b0f14", "#111821", "#1f2a37"
TXT, MUTED = "#e6edf3", "#7d8b99"
GREEN, CYAN, VIOLET, AMBER = "#39d353", "#22d3ee", "#a78bfa", "#f0b429"
FONT = "'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "'Segoe UI',Inter,system-ui,-apple-system,Helvetica,Arial,sans-serif"

PROFILE = {
    "name": "Pedram Ghaderifard",
    "role": "Linux System Administrator",
    "tagline": "Bash automation · systemd · security · monitoring",
    "highlights": [
        ("LPIC-1", "Certified"),
        ("Bash", "Automation"),
        ("systemd", "Services & timers"),
        ("Security", "Hardening & audit"),
    ],
    "stack": [
        ("Linux", "#fcc624"), ("Bash", "#4eaa25"), ("systemd", "#30d158"),
        ("Ubuntu", "#e95420"), ("Debian", "#d70a53"), ("Rocky Linux", "#10b981"),
        ("SSH", "#22d3ee"), ("cron", "#a78bfa"), ("journald", "#60a5fa"),
        ("awk / sed", "#f0b429"), ("Git", "#f05032"), ("GitHub Actions", "#2088ff"),
        ("Vim", "#019733"), ("ShellCheck", "#94a3b8"),
    ],
}

QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes { name description url stargazerCount forkCount isFork
              primaryLanguage { name color } }
    }
    contributionsCollection {
      totalCommitContributions totalPullRequestContributions
      totalIssueContributions restrictedContributionsCount
      contributionCalendar { totalContributions
        weeks { contributionDays { contributionCount date } } }
    }
  }
}"""


def fetch_live():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        u = json.load(r)["data"]["user"]
    cc = u["contributionsCollection"]
    repos = [n for n in u["repositories"]["nodes"] if not n["isFork"] and n["name"].lower() != USER.lower()]
    return {
        "followers": u["followers"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "total": cc["contributionCalendar"]["totalContributions"],
        "days": [[d["date"], d["contributionCount"]]
                 for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]],
        "projects": [{
            "name": r["name"], "description": r["description"] or "", "url": r["url"],
            "stars": r["stargazerCount"], "forks": r["forkCount"],
            "lang": (r["primaryLanguage"] or {}).get("name", ""),
            "color": (r["primaryLanguage"] or {}).get("color") or MUTED,
        } for r in repos],
        "updated": dt.date.today().isoformat(),
    }


def esc(s):
    return html.escape(str(s), quote=True)


def frame(h, body, title, extra_defs=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{GREEN}"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/>
  </linearGradient>
  <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
    <path d="M24 0H0V24" fill="none" stroke="{LINE}" stroke-width=".6" opacity=".55"/>
  </pattern>
  {extra_defs}
</defs>
<rect x="1" y="1" width="{W-2}" height="{h-2}" rx="14" fill="{BG}"/>
<rect x="1" y="1" width="{W-2}" height="{h-2}" rx="14" fill="url(#grid)"/>
<rect x="1" y="1" width="{W-2}" height="{h-2}" rx="14" fill="none" stroke="url(#edge)" stroke-width="1.5" opacity=".8"/>
{body}
</svg>
"""


def header(label, y=34):
    return (f'<text x="28" y="{y}" font-family="{FONT}" font-size="13" fill="{GREEN}">$</text>'
            f'<text x="44" y="{y}" font-family="{FONT}" font-size="13" fill="{MUTED}">{esc(label)}</text>')


def hero(d):
    p = PROFILE
    cmd = "whoami --verbose"
    style = f"""<style>
  .type {{ clip-path: inset(0 100% 0 0); animation: type 1.6s steps({len(cmd)}) .4s forwards; }}
  .fade {{ opacity: 0; animation: fade .8s ease forwards; }}
  .f1 {{ animation-delay: 2.1s; }} .f2 {{ animation-delay: 2.5s; }} .f3 {{ animation-delay: 2.9s; }}
  .cur {{ animation: blink 1s steps(1) infinite; }}
  .scan {{ animation: scan 6s linear infinite; }}
  @keyframes type {{ to {{ clip-path: inset(0 0 0 0); }} }}
  @keyframes fade {{ to {{ opacity: 1; }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @keyframes scan {{ from {{ transform: translateY(-40px); }} to {{ transform: translateY(260px); }} }}
  @media (prefers-reduced-motion: reduce) {{ .type, .fade {{ animation: none; clip-path: none; opacity: 1; }} .cur, .scan {{ animation: none; }} }}
</style>"""
    glow = f"""<radialGradient id="glow" cx=".85" cy=".2" r=".6"><stop offset="0" stop-color="{CYAN}" stop-opacity=".22"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
  <linearGradient id="scanl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/><stop offset="1" stop-color="{GREEN}" stop-opacity=".10"/></linearGradient>
  <linearGradient id="name" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{TXT}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>"""
    h = 250
    # Penguin-free logo: a terminal glyph in a hexagon
    logo = f"""<g transform="translate(700 125)">
  <polygon points="0,-70 61,-35 61,35 0,70 -61,35 -61,-35" fill="{BG2}" stroke="url(#edge)" stroke-width="2"/>
  <polygon points="0,-56 48,-28 48,28 0,56 -48,28 -48,-28" fill="none" stroke="{LINE}" stroke-width="1"/>
  <text x="0" y="12" text-anchor="middle" font-family="{FONT}" font-size="38" font-weight="700" fill="{GREEN}">&gt;_</text>
</g>"""
    body = f"""{style}
<rect x="1" y="1" width="{W-2}" height="{h-2}" rx="14" fill="url(#glow)"/>
<rect class="scan" x="2" y="0" width="{W-4}" height="40" fill="url(#scanl)"/>
<circle cx="30" cy="28" r="5" fill="#ff5f56"/><circle cx="48" cy="28" r="5" fill="#ffbd2e"/><circle cx="66" cy="28" r="5" fill="#27c93f"/>
<text x="88" y="32" font-family="{FONT}" font-size="12" fill="{MUTED}">pedram@linux:~</text>
<text x="28" y="76" font-family="{FONT}" font-size="15" fill="{GREEN}">$</text>
<text class="type" x="46" y="76" font-family="{FONT}" font-size="15" fill="{TXT}">{cmd}</text>
<text class="fade f1" x="28" y="128" font-family="{SANS}" font-size="40" font-weight="800" fill="url(#name)">{esc(p['name'])}</text>
<text class="fade f2" x="28" y="164" font-family="{FONT}" font-size="17" fill="{CYAN}">{esc(p['role'])} <tspan fill="{MUTED}">·</tspan> <tspan fill="{GREEN}">LPIC-1</tspan></text>
<text class="fade f3" x="28" y="196" font-family="{FONT}" font-size="13.5" fill="{MUTED}">{esc(p['tagline'])}</text>
<text class="fade f3" x="28" y="226" font-family="{FONT}" font-size="15" fill="{GREEN}">$ <tspan class="cur">█</tspan></text>
{logo}"""
    return frame(h, body, f"{p['name']}, {p['role']}", glow)


def highlights(d):
    items = PROFILE["highlights"]
    cols, gap, pad = len(items), 14, 24
    cw = (W - 2 * pad - gap * (cols - 1)) / cols
    colors = [GREEN, CYAN, VIOLET, AMBER]
    out = []
    for i, (big, small) in enumerate(items):
        x = pad + i * (cw + gap)
        c = colors[i % len(colors)]
        out.append(f"""<g>
  <rect x="{x:.1f}" y="22" width="{cw:.1f}" height="76" rx="10" fill="{BG2}" stroke="{LINE}"/>
  <rect x="{x:.1f}" y="22" width="4" height="76" rx="2" fill="{c}"/>
  <text x="{x+20:.1f}" y="55" font-family="{SANS}" font-size="21" font-weight="700" fill="{TXT}">{esc(big)}</text>
  <text x="{x+20:.1f}" y="80" font-family="{FONT}" font-size="12" fill="{c}">{esc(small)}</text>
</g>""")
    return frame(120, "\n".join(out), "Highlights")


def stats(d):
    items = [
        ("Contributions", d["total"], "last 12 months", GREEN),
        ("Commits", d["commits"], "last 12 months", CYAN),
        ("Pull requests", d["prs"], "last 12 months", VIOLET),
        ("Public repos", d["repos"], "owned", AMBER),
        ("Stars earned", d["stars"], "all repos", "#f472b6"),
        ("Followers", d["followers"], "on GitHub", "#60a5fa"),
    ]
    cols, pad, gap = 3, 24, 14
    cw = (W - 2 * pad - gap * (cols - 1)) / cols
    out = [header(f"github-stats --user {USER}")]
    for i, (lab, val, sub, c) in enumerate(items):
        x = pad + (i % cols) * (cw + gap)
        y = 54 + (i // cols) * 92
        out.append(f"""<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="78" rx="10" fill="{BG2}" stroke="{LINE}"/>
<text x="{x+18:.1f}" y="{y+26}" font-family="{FONT}" font-size="12" fill="{MUTED}">{esc(lab.upper())}</text>
<text x="{x+18:.1f}" y="{y+60}" font-family="{SANS}" font-size="30" font-weight="800" fill="{c}">{val:,}</text>
<text x="{x+cw-16:.1f}" y="{y+60}" text-anchor="end" font-family="{FONT}" font-size="11" fill="{MUTED}">{esc(sub)}</text>""")
    out.append(f'<text x="{W-24}" y="34" text-anchor="end" font-family="{FONT}" font-size="11" fill="{MUTED}">updated {esc(d["updated"])}</text>')
    return frame(250, "\n".join(out), "GitHub stats")


def stack(d):
    out = [header("ls ~/toolbox")]
    x, y, pad = 24, 54, 24
    for name, c in PROFILE["stack"]:
        w = 30 + len(name) * 8.4
        if x + w > W - pad:
            x, y = 24, y + 46
        out.append(f"""<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="34" rx="17" fill="{BG2}" stroke="{LINE}"/>
<circle cx="{x+16:.1f}" cy="{y+17}" r="4.5" fill="{c}"/>
<text x="{x+27:.1f}" y="{y+22}" font-family="{FONT}" font-size="13" fill="{TXT}">{esc(name)}</text>""")
        x += w + 10
    return frame(y + 58, "\n".join(out), "Tech stack")


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        lines = lines[:2]
        lines[1] = lines[1][: n - 1].rstrip() + "…"
    return lines


def projects(d):
    repos = sorted(d["projects"], key=lambda r: (-r["stars"], r["name"].lower() != "sysguard"))[:4]
    repos.sort(key=lambda r: r["name"].lower() != "sysguard")
    out = [header("ls -t ~/projects")]
    pad, gap, cw, ch = 24, 14, (W - 48 - 14) / 2, 112
    for i, r in enumerate(repos):
        x = pad + (i % 2) * (cw + gap)
        y = 54 + (i // 2) * (ch + gap)
        lines = wrap(r["description"] or "No description yet.", 44)
        desc = "".join(f'<tspan x="{x+18:.1f}" dy="{0 if k == 0 else 17}">{esc(t)}</tspan>' for k, t in enumerate(lines))
        out.append(f"""<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="10" fill="{BG2}" stroke="{LINE}"/>
<text x="{x+18:.1f}" y="{y+30}" font-family="{FONT}" font-size="16" font-weight="700" fill="{CYAN}">{esc(r['name'])}</text>
<text x="{x+18:.1f}" y="{y+54}" font-family="{SANS}" font-size="13" fill="{MUTED}">{desc}</text>
<circle cx="{x+24:.1f}" cy="{y+ch-18}" r="5" fill="{esc(r['color'])}"/>
<text x="{x+34:.1f}" y="{y+ch-14}" font-family="{FONT}" font-size="12" fill="{TXT}">{esc(r['lang'] or '—')}</text>
<text x="{x+cw-18:.1f}" y="{y+ch-14}" text-anchor="end" font-family="{FONT}" font-size="12" fill="{AMBER}">★ {r['stars']}  <tspan fill="{MUTED}">⑂ {r['forks']}</tspan></text>""")
    rows = (len(repos) + 1) // 2
    return frame(54 + rows * (ch + gap) + 10, "\n".join(out), "Projects")


def heatmap(d):
    days = d["days"][-371:]
    levels = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
    mx = max([c for _, c in days] + [1])

    def lvl(c):
        if c == 0:
            return 0
        return min(4, 1 + int(3 * c / mx)) if mx > 3 else min(4, c)

    cell, gap, x0, y0 = 11, 3, 56, 62
    first = dt.date.fromisoformat(days[0][0])
    pad = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
    out = [header(f"git log --since='1 year ago' --author={USER} | heatmap"),
           f'<text x="{W-24}" y="34" text-anchor="end" font-family="{FONT}" font-size="12" fill="{GREEN}">{d["total"]:,} contributions</text>']
    last_month = None
    for i, (date, c) in enumerate(days):
        k = i + pad
        col, row = k // 7, k % 7
        x, y = x0 + col * (cell + gap), y0 + row * (cell + gap)
        dd = dt.date.fromisoformat(date)
        if row == 0 or i == 0:
            if dd.month != last_month and dd.day <= 7:
                out.append(f'<text x="{x}" y="{y0-10}" font-family="{FONT}" font-size="10" fill="{MUTED}">{dd.strftime("%b")}</text>')
                last_month = dd.month
        delay = (col * 0.02)
        out.append(f'<rect class="c" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{levels[lvl(c)]}"><title>{date}: {c}</title></rect>')
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text x="22" y="{y0 + r*(cell+gap) + 10}" font-family="{FONT}" font-size="10" fill="{MUTED}">{lab}</text>')
    ly = y0 + 7 * (cell + gap) + 18
    out.append(f'<text x="{W-170}" y="{ly+10}" font-family="{FONT}" font-size="10" fill="{MUTED}">less</text>')
    for i, c in enumerate(levels):
        out.append(f'<rect x="{W-140 + i*(cell+gap)}" y="{ly}" width="{cell}" height="{cell}" rx="2.5" fill="{c}"/>')
    out.append(f'<text x="{W-140 + 5*(cell+gap) + 4}" y="{ly+10}" font-family="{FONT}" font-size="10" fill="{MUTED}">more</text>')
    style = """<style>.c{opacity:0;animation:in .4s ease forwards}@keyframes in{to{opacity:1}}
@media (prefers-reduced-motion: reduce){.c{animation:none;opacity:1}}</style>"""
    return frame(ly + 30, style + "\n".join(out), "Contribution heatmap")


def main():
    data_file = OUT / "data.json"
    data = None
    try:
        data = fetch_live()
    except Exception as e:  # keep the last good data if the API fails
        print(f"live fetch failed: {e}")
    if data:
        data_file.write_text(json.dumps(data, indent=1))
    else:
        data = json.loads(data_file.read_text())
    for name, fn in [("hero", hero), ("highlights", highlights), ("stats", stats),
                     ("stack", stack), ("projects", projects), ("heatmap", heatmap)]:
        (OUT / f"{name}.svg").write_text(fn(data))
        print(f"wrote cards/{name}.svg")


if __name__ == "__main__":
    main()
