"""Membuat assets/hero.svg, assets/stats.svg, dan daftar proyek di README."""
import base64
import datetime as dt
import html
import json
import math
import os
import random
import re
import urllib.request

K, R, W, G = "#0B090A", "#E5101F", "#FFFFFF", "#2A2426"
FONT = "font-family:Impact,'Anton','Arial Black',sans-serif"
esc = html.escape
CSS = (".bob{animation:bob 2.8s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-6px)}}"
       ".eye{animation:blink 4s infinite;transform-box:fill-box;transform-origin:center}"
       "@keyframes blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}"
       ".pop{animation:pop .9s steps(2) infinite alternate;transform-box:fill-box;transform-origin:center}"
       "@keyframes pop{to{transform:rotate(14deg) scale(1.15)}}"
       ".jit{animation:jit 1.2s steps(2) infinite}@keyframes jit{50%{transform:translate(2px,-2px)}}"
       ".ray{animation:ray 40s linear infinite}@keyframes ray{to{transform:rotate(360deg)}}"
       ".lamp{animation:lamp 3s steps(1) infinite}@keyframes lamp{50%{opacity:.15}}"
       ".w{opacity:0;animation:s 9s infinite}.w2{animation-delay:3s}.w3{animation-delay:6s}"
       "@keyframes s{0%{opacity:0}3%,30%{opacity:1}33%,100%{opacity:0}}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important}.w1{opacity:1}}")


def svg(w, h, label, body, extra_css="", bg=None):
    back = f'<rect width="{w}" height="{h}" fill="{bg}"/><rect width="{w}" height="{h}" fill="url(#d)"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{esc(label)}"><style>text{{{FONT}}}{CSS}{extra_css}</style><defs>'
            '<pattern id="d" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">'
            f'<circle cx="3" cy="3" r="1.6" fill="{R}" opacity=".35"/></pattern>'
            '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B090A"/><stop offset=".65" stop-color="#4A050C"/><stop offset="1" stop-color="#E5101F"/></linearGradient>'
            '<radialGradient id="sun"><stop offset="0" stop-color="#FFF" stop-opacity=".95"/><stop offset=".35" stop-color="#FF5A64" stop-opacity=".6"/><stop offset="1" stop-color="#E5101F" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="fur" cx=".38" cy=".28" r=".8"><stop offset=".45" stop-color="#FFF"/><stop offset=".8" stop-color="#E4DEE0"/><stop offset="1" stop-color="#B8A9AE"/></radialGradient>'
            '<linearGradient id="gloss" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF8A90"/><stop offset=".35" stop-color="#E5101F"/><stop offset="1" stop-color="#6E0008"/></linearGradient>'
            '<filter id="torn" x="-10%" y="-20%" width="120%" height="140%">'
            '<feTurbulence type="fractalNoise" baseFrequency=".055" numOctaves="3" seed="7" result="n"/>'
            '<feDisplacementMap in="SourceGraphic" in2="n" scale="11" xChannelSelector="R" yChannelSelector="G"/></filter>'
            f'</defs>{back}{body}</svg>')


def t(x, y, s, size=14, fill=W, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{esc(str(s))}</text>'


def poly(points, fill, stroke=None, sw=4, extra=""):
    line = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="miter"' if stroke else ""
    return f'<polygon points="{points}" fill="{fill}"{line} {extra}/>'


def shard(x, y, w, h, fill=K, edge=W, shadow=R):
    """Label miring dengan bayangan keras."""
    pts = f"{x},{y+6} {x+w+14},{y-4} {x+w-6},{y+h} {x+12},{y+h-7}"
    return poly(pts, "#000", extra='transform="translate(15 15)" opacity=".45"') + poly(pts, shadow, extra='transform="translate(9 8)"') + poly(pts, fill, edge)


def ransom(x, y, word, size):
    """Huruf potongan: tiap huruf punya kertas, sudut, dan ukuran sendiri."""
    out, styles = "", [(W, K), (K, W), (W, K), (R, W), (K, W)]
    for i, ch in enumerate(word):
        if ch == " ":
            x += size * .35
            continue
        paper, ink = styles[i % len(styles)]
        sz = size * (1.14 if i % 4 == 0 else .96)
        w = sz * (.36 if ch in "I1!" else .80 if ch in "MW" else .62)
        ang = (-7, 5, -3, 8, -5, 3)[i % 6]
        cx, cy = x + w / 2, y - size * .36
        pts = f"{x-3},{y-sz*.86} {x+w+4},{y-sz*.93} {x+w+1},{y+sz*.12} {x-5},{y+sz*.07}"
        out += f'<g class="lt" style="animation-delay:{i*.11:.2f}s">'
        out += (f'<g transform="rotate({ang} {cx:.0f} {cy:.0f})">' + poly(pts, R if paper != R else W, extra='transform="translate(6 6)"')
                + poly(pts, paper, K, 3) + t(f"{cx:.0f}", y, ch, f"{sz:.0f}", ink, 'text-anchor="middle"') + '</g></g>')
        x += w + 9
    return out


def star(x, y, r, fill=W):
    pts = " ".join(f"{x + math.sin(i*math.pi/5) * (r if i % 2 == 0 else r*.45):.0f},"
                   f"{y - math.cos(i*math.pi/5) * (r if i % 2 == 0 else r*.45):.0f}" for i in range(10))
    return f'<g class="pop">{poly(pts, fill, K, 3)}</g>'


def rays(cx, cy, n=18, r=700):
    out = ""
    for i in range(n):
        a, b = i * 2 * math.pi / n, (i + .42) * 2 * math.pi / n
        out += poly(f"{cx},{cy} {cx+r*math.cos(a):.0f},{cy+r*math.sin(a):.0f} {cx+r*math.cos(b):.0f},{cy+r*math.sin(b):.0f}", R)
    return f'<g class="ray" style="transform-origin:{cx}px {cy}px">{out}</g>'


def city(y, seed=4):
    rnd, x, out = random.Random(seed), 0, ""
    while x < 840:
        w, h = rnd.randint(30, 68), rnd.randint(28, 96)
        out += f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{K}" stroke="{W}" stroke-width="2"/>'
        for wx in range(x + 6, x + w - 8, 10):
            for wy in range(y - h + 8, y - 6, 12):
                if rnd.random() < .38:
                    lamp = ' class="lamp"' if rnd.random() < .12 else ""
                    out += f'<rect{lamp} x="{wx}" y="{wy}" width="5" height="6" fill="{R if rnd.random() < .3 else W}"/>'
        x += w + 2
    return out


def foliage(y, seed=9):
    """Satu gumpalan daun, dipakai berulang dengan skala dan sudut acak."""
    rnd = random.Random(seed)
    leaf = f'<path id="lf" d="M0 0Q-9 -14 0 -30Q9 -14 0 0Z"/>'
    clump = "".join(f'<use href="#lf" transform="rotate({a})"/>' for a in (-75, -45, -18, 8, 35, 70))
    out = f'<defs>{leaf}<g id="cl">{clump}</g></defs>'
    for x in range(-10, 870, 19):
        out += (f'<use href="#cl" fill="{rnd.choice(("#0B090A", "#1C0508", "#3A0A10"))}" '
                f'transform="translate({x} {y + rnd.randint(-3, 6)}) scale({rnd.uniform(.55, 1.15):.2f})"/>')
    return out


def beams(x, y):
    out = ""
    for i, a in enumerate((100, 122, 146, 170, 196)):
        r = math.radians(a)
        out += (f'<polygon class="lamp" style="animation-delay:{i*.6}s" fill="#FFF" opacity=".09" points="{x},{y} '
                f'{x+720*math.cos(r-.05):.0f},{y+720*math.sin(r-.05):.0f} {x+720*math.cos(r+.05):.0f},{y+720*math.sin(r+.05):.0f}"/>')
    return out


def person():
    """Kucing pixel orisinal: tangan bersedekap, aura api dua frame."""
    W_, H_, px, ox, oy = 62, 62, 5, 522, 18

    def inside(x, y, pts):
        hit = False
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                hit = not hit
        return hit

    def fill(grid, pts, c):
        for y in range(H_):
            for x in range(W_):
                if inside(x + .5, y + .5, pts):
                    grid[(x, y)] = c

    def ring(grid, c):
        edge = {(x + dx, y + dy) for x, y in grid for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - set(grid)
        grid.update({k: c for k in edge})

    def draw(grid):
        out = ""
        for y in range(-4, H_ + 4):
            x = -4
            while x < W_ + 4:
                c, n = grid.get((x, y)), 1
                while c and grid.get((x + n, y)) == c:
                    n += 1
                if c:
                    out += f'<rect x="{ox+x*px}" y="{oy+y*px}" width="{n*px}" height="{px}" fill="{c}"/>'
                x += n
        return out

    def aura(tips):
        g = {}
        fill(g, [(8, 62), (2, 40), (8, 44), (3, tips[0]), (13, 28), (12, tips[1]), (22, 14), (31, tips[2]),
                 (40, 14), (50, tips[3]), (49, 28), (59, tips[4]), (54, 44), (60, 40), (54, 62)], R)
        ring(g, K)
        ring(g, W)
        return draw(g)

    g = {}
    fill(g, [(44, 56), (52, 52), (54, 42), (49, 36), (52, 31), (59, 38), (60, 50), (54, 59), (44, 62)], K)  # ekor
    fill(g, [(16, 62), (15, 46), (20, 36), (42, 36), (47, 46), (46, 62)], K)                              # badan
    fill(g, [(14, 22), (13, 4), (25, 13), (37, 13), (49, 4), (48, 22), (52, 30), (45, 33), (39, 39),
             (23, 39), (17, 33), (10, 30)], K)                                                             # kepala
    ring(g, W)
    ring(g, K)
    fill(g, [(16, 9), (16, 18), (22, 14)], R)
    fill(g, [(46, 9), (46, 18), (40, 14)], R)
    fill(g, [(18, 40), (25, 38), (31, 49), (37, 38), (44, 40), (46, 62), (16, 62)], R)                    # jaket
    fill(g, [(26, 39), (36, 39), (31, 48)], W)
    fill(g, [(12, 47), (20, 44), (45, 52), (43, 58), (17, 55)], K)                                        # lengan bersilang
    fill(g, [(50, 47), (42, 44), (17, 52), (19, 58), (45, 55)], K)
    fill(g, [(19, 45), (27, 48), (26, 49), (18, 47)], R)
    fill(g, [(43, 45), (35, 48), (36, 49), (44, 47)], R)
    fill(g, [(12, 47), (18, 45), (19, 50), (14, 51)], W)
    fill(g, [(50, 47), (44, 45), (43, 50), (48, 51)], W)
    fill(g, [(17, 21), (29, 25), (27, 29), (20, 28)], W)                                                   # mata
    fill(g, [(45, 21), (33, 25), (35, 29), (42, 28)], W)
    fill(g, [(23, 24), (26, 24), (26, 28), (23, 28)], R)
    fill(g, [(36, 24), (39, 24), (39, 28), (36, 28)], R)
    fill(g, [(29, 31), (33, 31), (31, 33)], R)
    for c in [(26, 34), (27, 35), (28, 35), (29, 35), (30, 34), (31, 34), (32, 35), (33, 35), (34, 34), (35, 33), (36, 32)]:
        g[c] = W
    g[(34, 35)] = W                                                                                        # taring
    for x in range(8, 16):
        g[(x, 31)] = g[(61 - x, 31)] = W

    css = "<style>.f2{opacity:0;animation:fl .5s steps(1) infinite}.f1{animation:fl .5s steps(1) -.25s infinite}@keyframes fl{0%{opacity:1}50%,100%{opacity:0}}</style>"
    a = aura((20, 8, 2, 8, 20))
    b = aura((26, 14, 0, 4, 16))
    return (css + f'<g shape-rendering="crispEdges"><g class="f1">{a}</g><g class="f2">{b}</g>'
            f'<g class="bob">{draw(g)}</g></g>')


def hero():
    b = ('<rect width="840" height="330" fill="url(#sky)"/>' + rays(675, 150) + '<circle cx="675" cy="130" r="220" fill="url(#sun)"/>'
         + beams(675, 40) + city(322) + foliage(332))
    b += f'<g filter="url(#torn)">{poly("-20,0 500,0 420,150 505,205 -20,300", K)}{poly("-20,235 540,188 470,230 -20,315", R)}</g>'
    b += shard(34, 24, 150, 40, W, K) + t(52, 55, "HALO, SAYA", 27, K)
    b += ransom(40, 140, "DELANO ZECO", 50) + ransom(120, 214, "JAVIER", 56)
    b += shard(36, 244, 380, 50)
    b += typing(62, 279, ["C++ ENTHUSIAST", "BELAJAR CYBERSECURITY", "REVERSE ENGINEERING"])
    b += shard(44, 301, 392, 28, W, K) + t(62, 322, "PELAJAR SMAN 1 PEKALONGAN, NGODING SEJAK 2025", 17, K)
    for i, (y, d) in enumerate(((30, 0), (110, 1.7), (205, 3.1))):
        b += f'<g class="zip" style="animation-delay:{d}s">{poly(f"-260,{y+8} -20,{y} -40,{y+7}", W)}</g>'
    b += '<ellipse cx="682" cy="310" rx="120" ry="13" fill="#000" opacity=".55"/>'
    b += star(505, 62, 24) + star(530, 262, 17, R) + star(800, 38, 20) + person()
    return svg(840, 330, "Delano Zeco Javier, C++ enthusiast", b)


def title(text):
    b = f'<g filter="url(#torn)">{poly("0,44 800,8 690,44 840,40 20,76", R)}</g>'
    b += ransom(28, 56, text, 36) + star(800, 40, 18)
    return svg(840, 82, text, b, bg=None)


def panels(label, items):
    b = ''
    for i, (head_, a, c) in enumerate(items):
        x, y = 18 + i * 204, 40 if i % 2 == 0 else 26
        paper, ink = (W, K) if i % 2 == 0 else (R, W)
        b += f'<g class="flo" style="animation-delay:{i*.35}s">'
        b += shard(x, y, 176, 132, paper, K if i % 2 == 0 else W, R if i % 2 == 0 else W)
        b += shard(x + 8, y + 12, 148, 42, K, W, K) + t(x + 90, y + 43, head_, 23, W, 'text-anchor="middle"')
        b += t(x + 92, y + 86, a, 18, ink, 'text-anchor="middle"') + t(x + 92, y + 111, c, 18, ink, 'text-anchor="middle"') + '</g>'
    b += f'<path d="M20 186H820" stroke="{R}" stroke-width="5" stroke-dasharray="18 10" class="dash"/>' + f'<g class="run">{star(20, 186, 13)}</g>'
    return svg(840, 204, label, b)


def tags(label, words):
    b, x, y = f'<g filter="url(#torn)">{poly("-20,150 860,40 860,110 -20,215", R)}</g>', 20, 18
    for i, word in enumerate(words):
        w = 34 + len(word) * 12
        if x + w > 815:
            x, y = 20, y + 62
        paper, ink = [(W, K), (K, W), (R, W)][i % 3]
        b += shard(x, y, w, 42, paper, W if paper == K else K, W if paper == R else R) + t(x + w / 2 + 5, y + 30, word, 21, ink, 'text-anchor="middle"')
        x += w + 28
    return svg(840, y + 66, label + ": " + ", ".join(words), b)


def footer():
    b = city(112, 11) + foliage(122, 3)
    b += star(120, 30, 16) + star(420, 22, 24, R) + star(720, 34, 16)
    return svg(840, 124, "Kota malam", b)


TITLES = {"fokus": "FOKUS SAYA", "tools": "TOOLS",
          "aktivitas": "REKAM JEJAK", "cerita": "PERJALANAN"}


def typing(x, y, words):
    """Teks diketik lalu dihapus, bergantian, dengan kursor."""
    out, css, total = "", "", 12
    part = 100 / len(words)
    for i, word in enumerate(words):
        n, width = len(word), len(word) * 12.5
        a = i * part
        keys = (f"0%,{a:.2f}%{{K0;animation-timing-function:steps({n})}}{a+part*.4:.2f}%,{a+part*.78:.2f}%{{K1;animation-timing-function:steps({n})}}"
                f"{a+part*.98:.2f}%,100%{{K0}}")
        css += f"@keyframes ty{i}{{" + keys.replace("K0", "transform:scaleX(0)").replace("K1", "transform:scaleX(1)") + "}"
        css += f"@keyframes cu{i}{{" + keys.replace("K0", "transform:translateX(0)").replace("K1", f"transform:translateX({width}px)") + "}"
        css += f"@keyframes on{i}{{0%{{opacity:{1 if i == 0 else 0}}}{a:.2f}%{{opacity:1}}{a+part-.01:.2f}%{{opacity:0}}}}"
        base = 1 if i == 0 else 0
        css += (f".ty{i}{{transform:scaleX({base});transform-box:fill-box;transform-origin:left;animation:ty{i} {total}s infinite}}"
                f".cu{i}{{animation:cu{i} {total}s infinite}}.on{i}{{opacity:{base};animation:on{i} {total}s steps(1) infinite}}")
        out += f'<clipPath id="tc{i}"><rect class="ty{i}" x="{x}" y="{y-28}" width="{width}" height="38"/></clipPath>'
        out += f'<g clip-path="url(#tc{i})">{t(x, y, word, 25, W, f'textLength="{width}" lengthAdjust="spacingAndGlyphs"')}</g>'
        out += f'<g class="on{i}"><g class="cu{i}"><rect class="lamp2" x="{x+2}" y="{y-23}" width="11" height="28" fill="{R}"/></g></g>'
    return f"<style>{css}</style>" + out


def marquee(words):
    """Dua baris label tools yang berjalan berlawanan arah."""
    b, css = "", ""
    for row, group in enumerate((words[:10], words[10:])):
        x, items = 0, ""
        for i, word in enumerate(group):
            w = 40 + len(word) * 12
            paper, ink = [(W, K), (K, W), (R, W)][(i + row) % 3]
            items += shard(x, 14 + row * 66, w, 44, paper, W if paper == K else K, W if paper == R else R)
            items += t(x + w / 2 + 5, 45 + row * 66, word, 22, ink, 'text-anchor="middle"')
            x += w + 34
        span = max(x, 880)
        copies = items + f'<g transform="translate({span} 0)">{items}</g>'
        ends = (f"0px", f"-{span}px") if row == 0 else (f"-{span}px", "0px")
        css += f"@keyframes mq{row}{{from{{transform:translateX({ends[0]})}}to{{transform:translateX({ends[1]})}}}}.mq{row}{{animation:mq{row} 22s linear infinite}}"
        b += f'<g class="mq{row}">{copies}</g>'
    return svg(840, 148, "Tools", b, css)


def snake(owner):
    """Ambil animasi ular: hasil workflow sendiri, atau dari cabang output."""
    if os.path.exists("assets/snake.svg"):
        with open("assets/snake.svg", "rb") as f:
            data = f.read()
    else:
        url = f"https://raw.githubusercontent.com/{owner}/{owner}/output/github-contribution-grid-snake-dark.svg"
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                data = r.read()
        except OSError:
            return None
    text = data.decode()
    for name, color in (("cs", "#FFFFFF"), ("cb", "#000000"), ("ce", G), ("c0", G), ("c1", "#7A0C15"),
                        ("c2", "#B00E1A"), ("c3", "#E5101F"), ("c4", "#FF5A64")):
        text = re.sub(rf"--{name}:[^;}}]+", f"--{name}:{color}", text)
    data = text.encode()
    uri = "data:image/svg+xml;base64," + base64.b64encode(data).decode()
    return svg(840, 150, "Ular memakan grafik kontribusi", f'<image href="{uri}" x="10" y="5" width="820" height="140"/>')


def public_user(owner):
    """Data publik tanpa token, dipakai saat dijalankan di luar Actions."""
    with urllib.request.urlopen(f"https://github.com/users/{owner}/contributions", timeout=30) as r:
        page = r.read().decode()
    ids = {i: d for d, i in re.findall(r'data-date="([\d-]+)" id="([\w-]+)"', page)}
    counts = {ids[i]: 0 if n == "No" else int(n.replace(",", ""))
              for i, n in re.findall(r'for="(contribution-day-component-[\d-]+)"[^>]*>(No|[\d,]+) contribution', page)}
    weeks = {}
    for day in sorted(counts):
        date = dt.date.fromisoformat(day)
        weeks.setdefault(date - dt.timedelta(date.isoweekday() % 7), []).append({"date": day, "contributionCount": counts[day]})
    return {"contributionsCollection": {"contributionCalendar": {
        "totalContributions": sum(counts.values()), "weeks": [{"contributionDays": v} for v in weeks.values()]}}}


MOTION = (".lt{animation:lt 4s infinite}@keyframes lt{6%{transform:translateY(-11px)}12%{transform:translateY(0)}}"
          ".flo{animation:flo 2.4s ease-in-out infinite alternate}@keyframes flo{to{transform:translateY(-7px)}}"
          ".zip{animation:zip 4.5s linear infinite}@keyframes zip{0%{transform:translateX(0)}22%,100%{transform:translateX(1150px)}}"
          ".run{animation:run 7s ease-in-out infinite alternate}@keyframes run{to{transform:translateX(800px)}}"
          ".dash{animation:dash 1s linear infinite}@keyframes dash{to{stroke-dashoffset:-28}}"
          ".lamp2{animation:lamp2 .7s steps(1) infinite}@keyframes lamp2{50%{opacity:0}}"
          "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")


def poster(user, repos, owner):
    """Gabungkan semua bagian menjadi satu kanvas menyambung."""
    tools = ["C++", "NEXT.JS", "REACT", "NODE.JS", "TYPESCRIPT", "JAVASCRIPT", "TAILWIND", "HTML", "CSS", "FIREBASE",
             "SUPABASE", "MONGODB", "MYSQL", "PYTHON", "LINUX", "GIT", "GITHUB", "VS CODE", "FIGMA"]
    parts = [hero(), title("FOKUS SAYA"), panels("Fokus", [
        ("WEB", "Next.js fullstack", "dan React"), ("KEAMANAN", "Belajar", "cybersecurity"),
        ("DESAIN", "UI/UX dan", "design system"), ("BONGKAR", "Reverse", "engineering")]),
        title("TOOLS"), marquee(tools), title("REKAM JEJAK"), stats(user, repos), snake(owner),
        title("PERJALANAN"), panels("Perjalanan", [
        ("2025", "Mulai ngoding,", "HTML CSS JS"), ("2025", "Kenalan", "dengan React"),
        ("2026", "Next.js, Firebase,", "desain, security"), ("SEKARANG", "Membangun", "proyek nyata")]), footer()]
    body, y = "", 0
    for part in filter(None, parts):
        h = int(re.search(r'height="(\d+)"', part).group(1))
        body += part.replace("<svg ", f'<svg y="{y}" overflow="hidden" ', 1)
        y += h
    ribbon = " ".join(f"{120 if i % 2 else 720},{300 + i * 260}" for i in range((y - 300) // 260))
    back = (f'<polyline points="{ribbon}" fill="none" stroke="{R}" stroke-width="90" opacity=".16"/>'
            f'<rect width="840" height="{y}" fill="url(#d)" opacity=".6"/>')
    label = ("Delano Zeco Javier, pelajar SMAN 1 Pekalongan, C++ enthusiast. Fokus: Next.js, React, cybersecurity, "
             "UI/UX, reverse engineering. Tools: " + ", ".join(tools))
    out = svg(840, y, label, back + body, MOTION, bg=None)
    return out.replace("</style>", f'</style><rect width="840" height="{y}" rx="14" fill="{K}"/>', 1)


def api(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if out.get("errors"):
        raise SystemExit(out["errors"])
    return out["data"]["user"]


QUERY = """query($u:String!){user(login:$u){
 contributionsCollection{contributionCalendar{totalContributions
   weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,
   orderBy:{field:PUSHED_AT,direction:DESC}){nodes{name url description
   languages(first:10){edges{size node{name}}}}}}}"""


def streaks(days):
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    # hari ini yang masih kosong belum memutus streak
    past = days[:-1] if days and not days[-1]["contributionCount"] else days
    cur = 0
    for d in reversed(past):
        if not d["contributionCount"]:
            break
        cur += 1
    return cur, best


def odometer(cx, y, value, key):
    """Angka bergulir dari 0 ke nilai asli."""
    s, out, css = str(min(value, 99)), "", ""
    x = cx - len(s) * 13
    for i, ch in enumerate(s):
        n, k = int(ch) + 10, f"{key}{i}"
        col = "".join(t(x + i * 26 + 13, y + j * 52, j % 10, 46, W, 'text-anchor="middle"') for j in range(20))
        out += f'<clipPath id="c{k}"><rect x="{x+i*26}" y="{y-44}" width="26" height="52"/></clipPath>'
        out += f'<g clip-path="url(#c{k})"><g class="{k}">{col}</g></g>'
        css += (f".{k}{{transform:translateY(-{n*52}px);animation:{k} 7s cubic-bezier(.2,.8,.2,1) infinite}}"
                f"@keyframes {k}{{0%{{transform:translateY(0)}}{28+i*5}%,100%{{transform:translateY(-{n*52}px)}}}}")
    if value > 99:
        out += t(x + len(s) * 26 + 10, y, "+", 40, W, 'text-anchor="middle"')
    return out, css


def stats(user, repos):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    cur, best = streaks([d for w in weeks for d in w["contributionDays"]])
    b, css = "", ".cell{animation:cell 4s infinite}@keyframes cell{8%{opacity:.25}16%{opacity:1}}"
    for i, (n, label) in enumerate([(cal["totalContributions"], "KONTRIBUSI SETAHUN"), (cur, "STREAK SEKARANG"),
                                    (best, "STREAK TERPANJANG"), (len(repos), "PROYEK PUBLIK")]):
        x = 20 + i * 204
        b += shard(x, 24, 174, 100, R if i % 2 == 0 else K, W, W if i % 2 == 0 else R)
        num, c = odometer(x + 92, 80, n, f"n{i}")
        b, css = b + num + t(x + 92, 108, label, 15, W, 'text-anchor="middle"'), css + c
    for x, w in enumerate(weeks[-53:]):
        for d in w["contributionDays"]:
            c = d["contributionCount"]
            color = G if c == 0 else "#7A0C15" if c < 4 else R if c < 8 else W
            y = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            b += (f'<rect class="cell" style="animation-delay:{x*.06:.2f}s" x="{34 + x * 14.6:.1f}" y="{146 + y * 14.6:.1f}" '
                  f'width="11" height="11" fill="{color}"/>')
    b += t(34, 278, "C++ ENTHUSIAST", 16)
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime("%d/%m/%Y %H:%M")
    b += t(806, 278, f"DIPERBARUI {now} WIB", 14, W, 'text-anchor="end"')
    return svg(840, 296, f'{cal["totalContributions"]} kontribusi dalam setahun', b, css)


def projects(repos):
    if not repos:
        return ""
    rows = [f'- [{r["name"]}]({r["url"]})' + (f': {esc(r["description"])}' if r["description"] else "")
            for r in repos[:4]]
    return "## Proyek terbaru\n\n" + "\n".join(rows)


def write(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "zec-blip")
    if os.environ.get("GITHUB_TOKEN"):
        user = api(QUERY, {"u": owner})
        repos = [r for r in user["repositories"]["nodes"] if r["name"].lower() != owner.lower()]
    else:
        user, repos = public_user(owner), []
    write("assets/profile.svg", poster(user, repos, owner))
    with open("README.md", encoding="utf-8") as f:
        readme = f.read()
    block = f"<!--proyek:mulai-->\n{projects(repos)}\n<!--proyek:selesai-->"
    write("README.md", re.sub(r"<!--proyek:mulai-->.*?<!--proyek:selesai-->", lambda _: block, readme, flags=re.S))
