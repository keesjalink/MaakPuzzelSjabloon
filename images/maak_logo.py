"""Logo: uitsnede uit puzzel.svg met één ingekleurd stukje.

Gebruik: python images/maak_logo.py puzzel.svg images <rij> <kolom>   (logo.svg + favicon.svg; verplaats favicon.svg daarna naar de hoofdmap)
"""
import re
import sys

bron, uitmap, R, C = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
s = open(bron, encoding="utf-8").read()
W, H = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups())
n_kol, n_rij = map(int, re.search(r'Puzzel (\d+) x (\d+)', s).groups())
bw, bh = W / n_kol, H / n_rij
paden = re.findall(r'<path d="([^"]+)"', s)
assert len(paden) == (n_rij - 1) + (n_kol - 1)


def segmenten(d):
    nums = [tuple(map(float, p.split(","))) for p in re.findall(r"-?[\d.]+,-?[\d.]+", d)]
    start, rest = nums[0], nums[1:]
    curves, p = [], start
    for i in range(0, len(rest), 3):
        curves.append((p, rest[i], rest[i + 1], rest[i + 2]))
        p = rest[i + 2]
    return [curves[i:i + 3] for i in range(0, len(curves), 3)]  # 3 bochten per stukrand


hor = {r: segmenten(paden[r - 1]) for r in range(1, n_rij)}
ver = {k: segmenten(paden[n_rij - 1 + k - 1]) for k in range(1, n_kol)}
omgekeerd = lambda seg: [(c[3], c[2], c[1], c[0]) for c in reversed(seg)]
rand = (hor[R][C] + ver[C + 1][R] + omgekeerd(hor[R + 1][C]) + omgekeerd(ver[C][R]))
f = lambda p: f"{p[0]:.2f},{p[1]:.2f}"
stuk = "M" + f(rand[0][0]) + " " + " ".join("C" + " ".join(f(q) for q in c[1:]) for c in rand) + " Z"

lijnen = " ".join(paden)


def logo(naam, marge, dikte):
    x0, y0 = (C - marge) * bw, (R - marge) * bh
    b, h = (1 + 2 * marge) * bw, (1 + 2 * marge) * bh
    rx = 0.16 * b
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.2f} {y0:.2f} {b:.2f} {h:.2f}" width="256" height="256">
  <title>MaakPuzzelSjabloon</title>
  <defs><clipPath id="k"><rect x="{x0:.2f}" y="{y0:.2f}" width="{b:.2f}" height="{h:.2f}" rx="{rx:.2f}"/></clipPath></defs>
  <g clip-path="url(#k)">
    <rect x="{x0:.2f}" y="{y0:.2f}" width="{b:.2f}" height="{h:.2f}" fill="#f3e8de"/>
    <path d="{stuk}" fill="#9a5b2e"/>
    <path d="{lijnen}" fill="none" stroke="#3b2a1d" stroke-width="{dikte}" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</svg>
'''
    open(f"{uitmap}/{naam}", "w", encoding="utf-8").write(svg)


logo("logo.svg", 0.75, 1.3)       # kopregel en README
logo("favicon.svg", 0.42, 1.6)    # tabbladicoon: strakker, dikkere lijn
print("ok", R, C)
