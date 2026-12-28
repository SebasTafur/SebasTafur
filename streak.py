"""Reads the GitHub contribution calendar (GraphQL JSON) on stdin, writes an animated SVG card on stdout."""
import json
import sys


def streaks(counts):
    longest = run = 0
    for count in counts:
        run = run + 1 if count else 0
        longest = max(longest, run)
    # Today without contributions yet does not break the streak.
    finished = counts[:-1] if counts and not counts[-1] else counts
    current = 0
    for count in reversed(finished):
        if not count:
            break
        current += 1
    return current, longest


def render(calendar):
    weeks = calendar["weeks"]
    counts = [day["contributionCount"] for week in weeks for day in week["contributionDays"]]
    current, longest = streaks(counts)
    peak = max(counts, default=0) or 1
    colors = ["#2b2a27", "#5c3a2e", "#8f4f3a", "#b96549", "#d97757"]
    cells = []
    for column, week in enumerate(weeks):
        for day in week["contributionDays"]:
            count = day["contributionCount"]
            level = min(4, 1 + count * 4 // (peak + 1)) if count else 0
            cells.append(
                f'<rect class="cell" style="animation-delay:{column * 0.15:.2f}s" x="{30 + column * 14}" '
                f'y="{120 + day["weekday"] * 14}" width="11" height="11" rx="2" fill="{colors[level]}"/>'
            )
    rays = "".join(f'<rect x="-2" y="-15" width="4" height="13" rx="2" transform="rotate({angle})"/>' for angle in range(0, 360, 45))
    stats = "".join(
        f'<text x="{x}" y="62" class="number">{value}</text><text x="{x}" y="86" class="label">{label}</text>'
        for x, value, label in (
            (100, current, "días de racha"),
            (330, longest, "mejor racha del año"),
            (580, calendar["totalContributions"], "contribuciones en el año"),
        )
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 240" role="img" aria-label="Racha actual: {current} días. Mejor racha del año: {longest} días. Contribuciones en el año: {calendar['totalContributions']}.">
<style>
text {{ font-family: ui-monospace, Menlo, Consolas, monospace }}
.number {{ font-size: 34px; font-weight: 700; fill: #faf9f5 }}
.label {{ font-size: 13px; fill: #b0aea5 }}
.cell {{ animation: glow 10s infinite }}
.spin {{ animation: spin 6s linear infinite }}
.walk {{ animation: walk 10s linear infinite }}
@keyframes glow {{ 0%, 6% {{ opacity: 1 }} 2% {{ opacity: .25 }} }}
@keyframes spin {{ to {{ transform: rotate(360deg) }} }}
@keyframes walk {{ 0% {{ transform: translate(35px, 168px) }} 80%, 100% {{ transform: translate(765px, 168px) }} 82%, 98% {{ opacity: 0 }} }}
@media (prefers-reduced-motion: reduce) {{ .cell, .spin, .walk {{ animation: none }} .walk {{ display: none }} }}
</style>
<rect width="800" height="240" rx="14" fill="#1f1e1d"/>
<g transform="translate(58 58)"><g class="spin" fill="#d97757">{rays}</g></g>
{stats}
{"".join(cells)}
<g class="walk"><g class="spin" fill="#faf9f5">{rays}</g></g>
</svg>
"""


if __name__ == "__main__":
    assert streaks([1, 1, 1, 0, 2, 3, 0]) == (2, 3)
    assert streaks([1, 0, 0]) == (0, 1)
    assert streaks([]) == (0, 0)
    print(render(json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]), end="")
