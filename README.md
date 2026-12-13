<img src="images/logo.svg" alt="" width="72" align="left">

# MaakPuzzelSjabloon · Jigsaw puzzle cut file

**Online maken, zonder installatie:** https://keesjalink.github.io/MaakPuzzelSjabloon/
**Make one online, nothing to install:** same link, switch to English in the top right corner.
<br clear="left">

<img src="images/voorbeeld.svg" alt="Voorbeeld van een gegenereerd puzzelpatroon, 10 x 10 stukjes" width="360" align="right">

Een klein Python-script dat een snijbestand (SVG, in millimeters) maakt voor een legpuzzel, klaar voor de lasersnijder. Gemaakt voor fineer, maar het werkt voor elk dun plaatmateriaal.

- **Elk stukje is anders.** Per rand wordt de richting van het nokje (in of uit) geloot, en elk nokje krijgt een eigen grootte, plaats en scheefstand. Je kunt dus aan de vorm zien waar een stukje hoort.
- **Elke snijlijn één keer.** Er zijn geen dubbele lijnen, dus de laser gaat nergens twee keer over dezelfde plek.
- **Veilige snede.** Het script controleert of er nergens twee snijlijnen dichter dan 1 mm bij elkaar komen. Lukt dat niet, dan probeert het zelf een andere variant.
- **Snijvolgorde.** De binnenlijnen zijn rood en het kader is blauw, in aparte groepen. Snijd eerst rood en daarna blauw.

## Gebruik

Je hebt alleen [Python 3](https://www.python.org/downloads/) nodig, zonder extra pakketten.

- **Windows:** dubbelklik op `maak_puzzel.bat`. Het vraagt om breedte en hoogte in mm. Laat je ze leeg, dan worden de standaardwaarden gebruikt.
- **Elk platform:**
  ```
  python maak_puzzel.py            # standaardmaat -> puzzel.svg
  python maak_puzzel.py 400 310    # 400 x 310 mm   -> puzzel_400x310mm.svg
  ```

Het SVG-bestand komt altijd in dezelfde map als het script.

## Instellingen

Bovenin `maak_puzzel.py`:

| Instelling | Betekenis |
|---|---|
| `BREEDTE`, `HOOGTE` | maat in mm |
| `KOLOMMEN`, `RIJEN` | aantal stukjes |
| `HOEKSTRAAL` | afronding van het kader (mm) |
| `NOK`, `NOK_VARIATIE` | grootte van de nokjes en hoeveel die verschilt |
| `ONREGELMAAT` | verschuiving en scheefstand van nokjes, golving van randen (0 = strak) |
| `RICHTING` | `"willekeurig"` of `"dambord"` (vast patroon, alle stukjes van hetzelfde type) |
| `MIN_AFSTAND` | kleinste toegestane afstand tussen twee snijlijnen (mm) |
| `ZAAD` | hetzelfde getal geeft dezelfde puzzel; een ander getal geeft een nieuwe |

---

## English

A small Python script that writes a laser-ready jigsaw cut file (SVG, in mm). Every piece has a unique shape: tab direction is random per edge, and each tab gets its own size, position and skew. Every cut line appears once, and the script checks that no two cut lines come closer than 1 mm. Inner lines are red and the frame is blue, so you can cut the frame last.

Run `python maak_puzzel.py` (default size) or `python maak_puzzel.py <width_mm> <height_mm>`. On Windows you can also double-click `maak_puzzel.bat`. The settings at the top of the script are in Dutch; the table above explains them (breedte = width, hoogte = height, kolommen/rijen = columns/rows, nok = tab, zaad = random seed).

## Met dank aan / Credits

De vorm van de nokjes (de Bézier-curves en de onregelmaat) is gebaseerd op [Draradech's jigsaw generator](https://github.com/Draradech/jigsaw), die de auteur als CC0 (publiek domein) heeft vrijgegeven. Nieuw in deze versie: de afstandscontrole voor de lasersnede, de kleuren voor de snijvolgorde, het voorbeeld over een eigen foto en de Nederlandse interface.

The tab shape (Bézier curves and jitter) is based on [Draradech's jigsaw generator](https://github.com/Draradech/jigsaw), released by its author as CC0. Added here: the minimum-gap check for laser cutting, cut-order colours, the photo preview and the Dutch interface.

## Licentie / License

(c) KeesJalink and Claude. Vrij te gebruiken voor niet-commerciële doeleinden, onder de [PolyForm Noncommercial License 1.0.0](LICENSE). Voor commercieel gebruik: neem contact op via [github.com/keesjalink](https://github.com/keesjalink).

Free for noncommercial use under the [PolyForm Noncommercial License 1.0.0](LICENSE). For commercial use, please get in touch via [github.com/keesjalink](https://github.com/keesjalink).
