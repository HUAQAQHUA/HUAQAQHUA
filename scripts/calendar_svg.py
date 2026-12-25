"""Generate the profile's contribution snake from the public GitHub calendar."""
from __future__ import annotations

import math
from xml.sax.saxutils import escape


def route(weeks):
    # Move left to right. Visit every active day in each week, without backtracking.
    active = [{d["weekday"] for d in week if d["contributionCount"]} for week in weeks]

    def crossing(x):
        # At each boundary choose the same top/bottom as the neighboring column.
        days = set().union(*active[max(0, x-1):x+1])
        if not days:
            return round(3 + math.sin(x*.53)*2.1)
        return (max if x % 2 else min)(days)

    y = crossing(0)
    trail = [(-1, y)]
    for x in range(len(weeks)):
        goal = crossing(x+1)
        trail.append((x, y))
        while y != goal:
            y += 1 if goal > y else -1
            trail.append((x, y))
    trail.extend((len(weeks)+offset, y) for offset in range(11))
    return trail


def render(weeks):
    cols = len(weeks)
    if not 50 <= cols <= 55:
        raise ValueError("Expected a full year of contributions")
    step, size = 18, 14
    path = route(weeks)
    arrival = {p: i for i, p in reversed(list(enumerate(path)))}
    duration = len(path) * .135
    start = 12
    light = ["#e6edf5", "#a9cefa", "#649eee", "#356dd2", "#184487"]
    dark = ["#202c3c", "#24466b", "#326caf", "#659fea", "#b6dbff"]
    levels = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    body, styles = [], []

    def palette(colors):
        return "".join(f".l{i}{{fill:{color}}}" for i, color in enumerate(colors))

    def position(point):
        x, y = point
        return f"translate({x*step+2}px,{y*step+2}px)"

    styles.append(palette(light) + "@media(prefers-color-scheme:dark){" + palette(dark) + "}")
    frames = "".join(
        f"{i*100/len(path):.3f}%{{transform:{position(point)}}}" for i,point in enumerate(path)
    )
    styles.append("@keyframes swim{" + frames + "100%{transform:" + position(path[-1]) + "}}")
    styles.append(f".snake{{animation:swim {duration:.3f}s step-end infinite}}")
    for x, days in enumerate(weeks):
        for d in days:
            y = d["weekday"]
            level = levels.index(d["contributionLevel"])
            args = f'x="{x*step+2}" y="{y*step+2}" width="{size}" height="{size}" rx="3"'
            body.append(f'<rect class="l0" {args}/>')
            if not level:
                continue
            when = 100*arrival[x, y]/len(path)
            key = f"bite{x}_{y}"
            styles.append(f"@keyframes {key}{{0%,{when:.3f}%{{opacity:1}}{when+.05:.3f}%,97%{{opacity:0}}100%{{opacity:1}}}}")
            label = escape(f'{d["date"]} · {d["contributionCount"]} 次贡献')
            body.append(f'<rect {args} class="l{level}" style="animation:{key} {duration:.3f}s linear {-start*.135:.3f}s infinite"><title>{label}</title></rect>')
    colors = ["#123e83", "#2257ad", "#3270cf", "#3785e5", "#4c9fee", "#61b8f6", "#84cee9", "#a3ddec"]
    for i in reversed(range(len(colors))):
        eyes = ('<path d="M8 3h3v3H8zM8 9h3v3H8z" fill="white"/>'
                '<path d="M14 6h5V4h2v3h-2v1h2v3h-2V9h-5Z" fill="#ff8969"/>') if i == 0 else ""
        delay = (i-start)*.135
        width = 14 if i < 6 else 12 if i == 6 else 10
        margin = (14-width)//2
        body.append(f'<g class="snake" style="animation-delay:{delay:.3f}s;transform:{position(path[start-i])}">'
                    f'<rect x="{margin}" y="{margin}" width="{width}" height="{width}" rx="4" fill="{colors[i]}"/>{eyes}</g>')
    styles.append("@media(prefers-reduced-motion:reduce){*{animation:none!important}.snake{display:none}}")
    w, h = cols*step, 7*step
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
                      '<title>过去一年的公开贡献</title>', "<style>", *styles, "</style>", *body, "</svg>", ""])
