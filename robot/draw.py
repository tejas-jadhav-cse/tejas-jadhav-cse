"""Draws the contribution card in hello/ from GitHub's own numbers. Runs once a day from .github/workflows/contributions.yml"""
import datetime, glob, json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
USER = os.environ.get("GH_USER", "tejas-jadhav-cse")
G = json.load(open(os.path.join(HERE, "letters.json")))
INK, LIME, PINK, BACK = "#17151C", "#CDEB5B", "#FF6FA8", "#111113"

def fetch():
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": USER}}).encode(),
                               {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    if d.get("errors"): sys.exit("GitHub said: %s" % d["errors"])
    return [(x["date"], x["contributionCount"]) for w in d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"] for x in w["contributionDays"]]

def streaks(days):
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0; best = max(best, run)
    c = [n for _, n in days]
    if c and c[-1] == 0: c = c[:-1]          # today is not over yet, so an empty today does not break it
    now = 0
    while now < len(c) and c[-1 - now]: now += 1
    return now, best

def wide(s, z, ls=-.035): return sum(G[c][0] for c in s) * z + ls * z * (len(s) - 1)
def text(s, x, y, z, fill=INK, ls=-.035, end=False):
    if end: x -= wide(s, z, ls)
    o = ""
    for c in s:
        if G[c][1]: o += '<path transform="translate(%.1f %.1f) scale(%.4f)" d="%s"/>' % (x, y, z / 1000, G[c][1])
        x += G[c][0] * z + ls * z
    return '<g fill="%s">%s</g>' % (fill, o)

def render(days, phone=False):
    p = "gp" if phone else "gd"; W = 420 if phone else 846; m = 24 if phone else 28; x0 = 14 + m; right = W - 14 - m
    now, best = streaks(days); total = sum(n for _, n in days)
    first = datetime.date.fromisoformat(days[0][0]); lead = (first.weekday() + 1) % 7
    cells = [((lead + i) // 7, (lead + i) % 7, n, i) for i, (_, n) in enumerate(days)]
    weeks = cells[-1][0] + 1; show = 26 if phone else weeks; cut = weeks - show; st = (right - x0) / show
    top = 178 if phone else 134; H = round(top + st * 7 + m); b = '<rect width="%d" height="%d" fill="%s"/><rect x="14" width="%d" height="%d" rx="24" fill="%s"/>' % (W, H + 12, BACK, W - 28, H, LIME)
    b += text("Proof I show up", x0 - 1, 56, 27 if phone else 34, ls=-.045)
    b += text("{:,} contributions in the last year.".format(total), x0, 80 if phone else 86, 16 if phone else 18, ls=-.02)
    pill = "%d day streak" % now if now else "0 day streak"; note = "(do not disturb.)" if now else "(resting. not retired.)"
    z = 19 if phone else 24; pw = wide(pill, z) + (58 if phone else 70); ph = 42 if phone else 52; px, py = (x0, 98) if phone else (right - pw, 28)
    fx, fy, k = px + (14 if phone else 18), py + ph / 2, .8 if phone else 1
    b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%d" rx="%.1f" fill="%s"/>' % (px, py, pw, ph, ph / 2, INK)
    b += '<g transform="translate(%.1f %.1f) scale(%s)"><path class="%sf" d="M10 -15C18 -6 22 0 20 8C18 16 2 17 0 7C-1 1 3 -1 4 -6C7 -4 9 -8 10 -15Z" fill="%s"/></g>' % (fx, fy, k, p, PINK if now else "#6A675F")
    b += text(pill, fx + (24 if phone else 31), py + ph / 2 + z * .35, z, LIME)
    if phone: b += text(note, px + pw + 12, py + 19, 14.5, ls=-.02) + text("longest: %d days" % best, px + pw + 12, py + 38, 14.5, ls=-.02)
    else: b += text("longest: %d days  %s" % (best, note), right, 106, 16, ls=-.02, end=True)
    hot = {len(days) - 1 - i - (1 if days[-1][1] == 0 else 0) for i in range(now)}; cols = {}
    for c, r, n, i in cells:
        if c < cut: continue
        lv = 0 if n == 0 else 1 if n < 4 else 2 if n < 9 else 3
        f = PINK if i in hot else INK; op = [.11, .42, .7, 1][lv] if i not in hot else 1
        cols.setdefault(c - cut, []).append('<circle%s cx="%.1f" cy="%.1f" r="%.1f" fill="%s"%s/>' % (' class="%sh"' % p if i in hot else "", x0 + st * (c - cut + .5), top + st * (r + .5), st / 2 - (.9 if phone else 1.1), f, "" if op == 1 else ' opacity="%s"' % op))
    b += "".join('<g class="%sc" style="animation-delay:%.2fs">%s</g>' % (p, c * (.03 if phone else .016), "".join(v)) for c, v in cols.items())
    css = "@keyframes %sc{from{opacity:0;transform:translateY(8px)}}.%sc{animation:%sc .5s ease-out both}" % (p, p, p)
    css += "@keyframes %sh{50%%{opacity:.55}}.%sh{animation:%sh 1.8s ease-in-out infinite}@keyframes %sf{50%%{transform:scale(1.1,1.16)}}.%sf{animation:%sf .7s ease-in-out infinite;transform-origin:10px 14px}" % ((p,) * 6)
    return W, H + 12, b, css, "Proof I show up: %d contributions in the last year, %d day streak, longest %d days" % (total, now, best)

def svg(q):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s"><title>%s</title><style>%s@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>%s</svg>' % (q[0], q[1], q[0], q[1], q[4], q[4], q[3], q[2])

if __name__ == "__main__":
    days = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else fetch()
    files = glob.glob(os.path.join(HERE, "..", "hello", "*-contributions*.svg"))
    if not files: sys.exit("No contribution card found in hello/")
    for f in files: open(f, "w", encoding="utf-8").write(svg(render(days, f.endswith("-phone.svg"))))
    print("streak %d, longest %d, files %d" % (*streaks(days), len(files)))
