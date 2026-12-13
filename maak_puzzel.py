"""Maakt een snijbestand (SVG, in mm) voor een legpuzzel.

Gebruik:  dubbelklik op maak_puzzel.bat      -> vraagt om breedte en hoogte
          python maak_puzzel.py            -> puzzel.svg met de standaardwaarden hieronder
          python maak_puzzel.py 400 310    -> breedte en hoogte in mm opgeven
Het SVG-bestand komt altijd in dezelfde map als dit script.

Elke snijlijn komt precies één keer voor (geen dubbele lijnen), zodat de laser
niet twee keer over dezelfde plek gaat. Binnenlijnen (rood) en kader (blauw)
staan in aparte groepen: snijd eerst rood, daarna blauw.

Elk stukje is anders: elke rand krijgt een eigen nokvorm (grootte, plaats,
scheefstand, golving) en de richting van elk nokje (in/uit) wordt geloot.
Het script controleert daarna of er nergens twee snijlijnen te dicht bij
elkaar komen. Lukt dat niet, dan probeert het zelf het volgende ZAAD.
"""
import math
import os
import random
import sys

# ---- instellingen ----
BREEDTE = 250.0      # mm
HOOGTE = 250.0       # mm
KOLOMMEN = 10
RIJEN = 10
HOEKSTRAAL = 4.0     # mm, afronding van het kader
NOK = 0.10           # grootte van het nokje (deel van de stukbreedte)
NOK_VARIATIE = 0.15  # nokjes zijn tot 15% groter of kleiner dan NOK
ONREGELMAAT = 0.06   # verschuiving/scheefstand van nokjes en golving van randen (0 = strak)
RICHTING = "willekeurig"  # "willekeurig" = elk nokje geloot in/uit; "dambord" = vast patroon
MIN_AFSTAND = 1.0    # mm, kleinste toegestane afstand tussen twee verschillende snijlijnen
LIJNDIKTE = 0.1      # mm
ZAAD = 7             # zelfde getal = zelfde puzzel
# ----------------------

if len(sys.argv) >= 3:
    BREEDTE, HOOGTE = float(sys.argv[1]), float(sys.argv[2])

bw, bh = BREEDTE / KOLOMMEN, HOOGTE / RIJEN


def bezier(p0, p1, p2, p3, n=24):
    pts = []
    for s in range(1, n + 1):
        t = s / n
        m = 1 - t
        pts.append((m**3 * p0[0] + 3 * m * m * t * p1[0] + 3 * m * t * t * p2[0] + t**3 * p3[0],
                    m**3 * p0[1] + 3 * m * m * t * p1[1] + 3 * m * t * t * p2[1] + t**3 * p3[1]))
    return pts


# Nokvorm (Bézier-punten en onregelmaat) gebaseerd op Draradech's jigsaw generator,
# https://github.com/Draradech/jigsaw (CC0).
def lijn(rnd, verticaal, index, n_seg, stuk_l, stuk_w, flip_van):
    """Eén volledige binnenlijn als één pad. Geeft (svg-pad, punten op de lijn)."""
    u = lambda: rnd.uniform(-ONREGELMAAT, ONREGELMAAT)
    pos = index * stuk_w
    e = 0.0
    flip = None
    delen, punten = [], []
    for i in range(n_seg):
        oud = flip
        flip = flip_van(i)
        a = 0.0 if oud is None else (-e if flip == oud else e)
        t = NOK * (1 + rnd.uniform(-NOK_VARIATIE, NOK_VARIATIE))
        b, c, d, e = u(), u(), u(), u()
        if i == n_seg - 1:
            e = 0.0
        sgn = -1.0 if flip else 1.0

        def P(lv, wv):
            L = (i + lv) * stuk_l
            W = pos + stuk_w * wv * sgn
            return (W, L) if verticaal else (L, W)

        ctrl = [P(0, 0),
                P(0.2, a), P(0.5 + b + d, -t + c), P(0.5 - t + b, t + c),
                P(0.5 - 2 * t + b - d, 3 * t + c), P(0.5 + 2 * t + b - d, 3 * t + c), P(0.5 + t + b, t + c),
                P(0.5 + b + d, -t + c), P(0.8, e), P(1.0, 0)]
        f = lambda p: f"{p[0]:.3f},{p[1]:.3f}"
        if i == 0:
            delen.append("M" + f(ctrl[0]))
            punten.append(ctrl[0])
        for k in (1, 4, 7):
            delen.append("C" + " ".join(f(p) for p in ctrl[k:k + 3]))
            punten += bezier(ctrl[k - 1], *ctrl[k:k + 3])
    return " ".join(delen), punten


def kaderpunten():
    """Punten langs het afgeronde kader, voor de afstandscontrole."""
    r, W, H = HOEKSTRAAL, BREEDTE, HOOGTE
    pts = []
    stap = 0.5
    for (x0, y0, x1, y1) in [(r, 0, W - r, 0), (W, r, W, H - r), (W - r, H, r, H), (0, H - r, 0, r)]:
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / stap))
        pts += [(x0 + (x1 - x0) * s / n, y0 + (y1 - y0) * s / n) for s in range(n + 1)]
    return pts


def controleer(lijnen):
    """Zoekt plekken waar twee snijlijnen (of twee delen van één lijn) te dicht bij elkaar komen.
    Bij de kruispunten van het raster raken lijnen elkaar natuurlijk; die tellen niet."""
    vrij = 0.12 * min(bw, bh)
    kruis = [(k * bw, r * bh) for k in range(KOLOMMEN + 1) for r in range(RIJEN + 1)]

    def bij_kruispunt(p):
        k, r = round(p[0] / bw), round(p[1] / bh)
        return math.hypot(p[0] - k * bw, p[1] - r * bh) < vrij

    # punten met (lijnnummer, booglengte langs de lijn)
    alle = []
    for nr, pts in enumerate(lijnen):
        s = 0.0
        for j, p in enumerate(pts):
            if j:
                s += math.hypot(p[0] - pts[j - 1][0], p[1] - pts[j - 1][1])
            alle.append((p, nr, s))
    cel = MIN_AFSTAND
    rooster = {}
    for idx, (p, nr, s) in enumerate(alle):
        rooster.setdefault((int(p[0] // cel), int(p[1] // cel)), []).append(idx)
    problemen = []
    for idx, (p, nr, s) in enumerate(alle):
        cx, cy = int(p[0] // cel), int(p[1] // cel)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in rooster.get((cx + dx, cy + dy), ()):
                    if j <= idx:
                        continue
                    q, nr2, s2 = alle[j]
                    if math.hypot(p[0] - q[0], p[1] - q[1]) >= MIN_AFSTAND:
                        continue
                    if nr == nr2 and abs(s - s2) < 3 * MIN_AFSTAND:
                        continue  # buurpunten op dezelfde lijn
                    if nr != nr2 and bij_kruispunt(p):
                        continue
                    problemen.append(p)
    return problemen


def maak(zaad):
    rnd = random.Random(zaad)
    paden, lijnen = [], []
    if RICHTING == "dambord":
        # zoals het oorspronkelijke voorbeeld: stukken met (rij+kolom) even hebben nokjes naar boven/onder
        hor = lambda r: (lambda k: (r - 1 + k) % 2 == 1)
        ver = lambda k: (lambda r: (r + k - 1) % 2 == 0)
    else:
        hor = lambda r: (lambda k: rnd.random() < 0.5)
        ver = lambda k: (lambda r: rnd.random() < 0.5)
    for r in range(1, RIJEN):          # horizontale lijnen
        d, pts = lijn(rnd, False, r, KOLOMMEN, bw, bh, hor(r))
        paden.append(d); lijnen.append(pts)
    for k in range(1, KOLOMMEN):       # verticale lijnen
        d, pts = lijn(rnd, True, k, RIJEN, bh, bw, ver(k))
        paden.append(d); lijnen.append(pts)
    return paden, controleer(lijnen + [kaderpunten()])


for poging in range(50):
    zaad = ZAAD + poging
    paden, problemen = maak(zaad)
    if not problemen:
        break
    print(f"ZAAD {zaad}: lijnen komen te dicht bij elkaar (o.a. bij {problemen[0][0]:.1f}, {problemen[0][1]:.1f} mm), volgende proberen...")
else:
    sys.exit("Geen geldige puzzel gevonden. Verklein ONREGELMAAT, NOK_VARIATIE of MIN_AFSTAND.")

stijl = f'fill="none" stroke-width="{LIJNDIKTE}" stroke-linecap="round" stroke-linejoin="round"'
svg = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{BREEDTE}mm" height="{HOOGTE}mm" '
    f'viewBox="0 0 {BREEDTE} {HOOGTE}">',
    f'  <!-- Puzzel {KOLOMMEN} x {RIJEN} = {KOLOMMEN * RIJEN} stukjes, {BREEDTE} x {HOOGTE} mm, ZAAD {zaad} -->',
    f'  <g id="binnenlijnen" stroke="#ff0000" {stijl}>',
]
svg += [f'    <path d="{p}"/>' for p in paden]
svg += [
    '  </g>',
    f'  <g id="kader" stroke="#0000ff" {stijl}>',
    f'    <rect x="0" y="0" width="{BREEDTE}" height="{HOOGTE}" rx="{HOEKSTRAAL}" ry="{HOEKSTRAAL}"/>',
    '  </g>',
    '</svg>',
]
naam = "puzzel.svg" if len(sys.argv) < 3 else f"puzzel_{BREEDTE:g}x{HOOGTE:g}mm.svg"
uit = os.path.join(os.path.dirname(os.path.abspath(__file__)), naam)  # altijd naast dit script
with open(uit, "w", encoding="utf-8") as f:
    f.write("\n".join(svg) + "\n")
print(f"Geschreven: {uit}  ({KOLOMMEN}x{RIJEN} stukjes, {BREEDTE}x{HOOGTE} mm, ZAAD {zaad}, controle in orde)")
