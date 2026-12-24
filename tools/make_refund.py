"""Draws OrbitBook's cancellation fee as a small animated chart (light and dark versions)."""
from pathlib import Path
OUT = Path(__file__).parent.parent / "assets"
# From CancellationServiceImpl: 180+ days 10%, 90-179 days 30%, 30-89 days 60%, under 30 days 90%.
STEPS = [(240, 180, 10), (180, 90, 30), (90, 30, 60), (30, 0, 90)]
X0, X1, Y0, Y1 = 30, 690, 170, 30   # chart box
x = lambda day: X0 + (240 - day) / 240 * (X1 - X0)
y = lambda fee: Y0 - fee / 100 * (Y0 - Y1)

def draw(name, ink, soft, hot):
    path = "M" + " L".join(f"{x(a):.0f} {y(f):.0f} L{x(b):.0f} {y(f):.0f}" for a, b, f in STEPS)
    labels = "".join(f'<text x="{x(a) + 8:.0f}" y="{y(f) - 14:.0f}" fill="{ink}" font-weight="600">{f}%</text>' for a, b, f in STEPS)
    days = "".join(f'<text x="{x(d):.0f}" y="194" fill="{soft}" text-anchor="{a}">{t}</text>'
                   for d, t, a in [(240, "240 days out", "start"), (180, "180", "middle"), (90, "90", "middle"), (30, "30", "middle"), (0, "launch", "end")])
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 205" role="img" aria-label="Cancellation fee: 10% at 180 or more days before launch, 30% from 90 days, 60% from 30 days, 90% in the last month">
<style>@media (prefers-reduced-motion:reduce){{.dot{{display:none}}}}text{{font:15px -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}}</style>
<path d="M{X0} {Y0}H{X1}" stroke="{soft}" stroke-opacity=".4"/>
<path d="{path}" fill="none" stroke="{ink}" stroke-width="2.5" stroke-linejoin="round"/>
{labels}{days}
<circle class="dot" r="7" fill="{hot}"><animateMotion dur="9s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;0.85;1" calcMode="linear" path="{path}"/></circle></svg>'''
    (OUT / f"refund-{name}.svg").write_text(svg, encoding="utf-8")

draw("light", "#1f2328", "#59636e", "#c8693a")
draw("dark", "#e6edf3", "#9198a1", "#c8693a")
