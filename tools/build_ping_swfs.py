# -*- coding: utf-8 -*-
"""Erzeugt die Ping-SWFs (blaue Zug-Pings) und die Zugfarben der Minimap-Beschriftung.

Aufruf (Python 3):  py -3 tools\\build_ping_swfs.py [WoT-Pfad]

Was passiert:
  1. minimapEntriesLibrary.swf und battleStaticMarkers.swf werden aus den
     gui-part*.pkg-Paketen des Clients gelesen (Spieldateien bleiben unberuehrt).
  2. Die Symbole MarkAttentionEntryUI (Minimap) und AttentionMarkerUI
     (Spielwelt) bekommen ein zweites Bild: dieselben Grafik-Objekte, nur mit
     einem ColorMatrixFilter (Orange -> Aqua-Blau, Weiss bleibt Weiss).
  3. Das Symbol VehicleEntry (Fahrzeug auf der Minimap) bekommt je Zugfarbe
     ein weiteres Bild: beide Beschriftungs-Textfelder mit einem
     ColorMatrixFilter, der die Schrift in die Zugfarbe setzt (vorhandene
     Schatten-Filter bleiben). Bild 1 = Original. Die Farben stehen in
     modsrc/altminimapvehiclenames/settings/config_param.py.
  4. Ergebnis nach modsrc/res/gui/flash/ (rebuild.py packt es in die .wotmod).

Es wird KEIN ActionScript geaendert oder neu kompiliert: Alle DoABC-Tags und
alle anderen Symbole bleiben byte-genau gleich (wird am Ende geprueft). Die
Mod schaltet zur Laufzeit mit der eingebauten Flash-Methode gotoAndStop auf
Bild 1 (Original-Gelb) oder Bild 2 (Zug-Blau).

Nach einem WoT-Update dieses Skript erneut ausfuehren und die Mod neu bauen.
"""
import os
import struct
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from swf_tags import (Swf, Sprite, TAG_SHOW_FRAME, TAG_END, TAG_PLACE_OBJECT2,  # noqa: E402
                      TAG_PLACE_OBJECT3, TAG_DEFINE_SPRITE, Tag, parsePlace, colorMatrixMove,
                      placeFilters)
import ast  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, 'modsrc', 'res', 'gui', 'flash')
DEFAULT_WOT = r'J:\Wargaming\World_of_Tanks_EU'

# Gemessene Grundfarbe des orangen Glows und die feste Zug-Farbe (Aqua-Blau).
BASE_PING_COLOR = (224, 118, 10)
SQUAD_PING_COLOR = (46, 196, 255)

# SWF-Datei -> (Symbolklasse, Namen der Kind-Objekte, die eingefaerbt werden)
TARGETS = [
    ('minimapEntriesLibrary.swf', 'MarkAttentionEntryUI', ('animation', 'reply')),
    ('battleStaticMarkers.swf', 'AttentionMarkerUI', ('marker', 'greenPoint')),
]

# Zugfarben der Minimap-Beschriftung (nur minimapEntriesLibrary.swf)
LABEL_SWF = 'minimapEntriesLibrary.swf'
LABEL_CLASS = 'VehicleEntry'
LABEL_CHILDREN = ('vehicleNameTextFieldClassic', 'vehicleNameTextFieldAlt')
SQUAD_COLORS_PY = os.path.join(ROOT, 'modsrc', 'altminimapvehiclenames', 'settings', 'config_param.py')


def loadSquadColors():
    """Liest DEFAULT_SQUAD_COLORS aus config_param.py (eine Quelle fuer Mod und Build)."""
    with open(SQUAD_COLORS_PY, encoding='utf-8') as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, 'id', None) == 'DEFAULT_SQUAD_COLORS' for t in node.targets):
            return [str(v) for v in ast.literal_eval(node.value)]
    raise RuntimeError('DEFAULT_SQUAD_COLORS nicht gefunden')


def solidColorMatrix(hexColor):
    """Setzt jede Farbe auf hexColor, Alpha bleibt (Kantenglaettung bleibt)."""
    r, g, b = (int(hexColor[i:i + 2], 16) for i in (1, 3, 5))
    return [0.0, 0.0, 0.0, 0.0, float(r),
            0.0, 0.0, 0.0, 0.0, float(g),
            0.0, 0.0, 0.0, 0.0, float(b),
            0.0, 0.0, 0.0, 1.0, 0.0]


# ---------------------------------------------------------------------------
# Farbmatrix
# ---------------------------------------------------------------------------
def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _columns(c0, c1, c2):
    return [[c0[i], c1[i], c2[i]] for i in range(3)]


def _inv3(m):
    det = (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
           - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
           + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    if abs(det) < 1e-9:
        raise ValueError('Matrix nicht invertierbar')
    return [[(m[(c + 1) % 3][(r + 1) % 3] * m[(c + 2) % 3][(r + 2) % 3]
              - m[(c + 1) % 3][(r + 2) % 3] * m[(c + 2) % 3][(r + 1) % 3]) / det
             for c in range(3)] for r in range(3)]


def _mul3(a, b):
    return [[sum(a[r][k] * b[k][c] for k in range(3)) for c in range(3)] for r in range(3)]


def buildPingColorMatrix(targetColor, sourceColor=BASE_PING_COLOR):
    """20 Werte fuer einen ColorMatrixFilter.

    Lineare Abbildung: Weiss -> Weiss, Quellfarbe -> Zielfarbe und
    Weiss x Quelle -> Weiss x Ziel (Graustufen bleiben, Schwarz bleibt Schwarz).
    """
    white = (1.0, 1.0, 1.0)
    source = tuple(c / 255.0 for c in sourceColor)
    target = tuple(c / 255.0 for c in targetColor)
    m = _mul3(_columns(white, target, _cross(white, target)),
              _inv3(_columns(white, source, _cross(white, source))))
    result = []
    for row in m:
        result.extend([round(v, 5) for v in row] + [0.0, 0.0])
    result.extend([0.0, 0.0, 0.0, 1.0, 0.0])
    return result


# ---------------------------------------------------------------------------
# SWF
# ---------------------------------------------------------------------------
def readFromPackages(wotPath, swfName):
    entry = 'gui/flash/' + swfName
    pkgDir = os.path.join(wotPath, 'res', 'packages')
    found = []
    for name in sorted(os.listdir(pkgDir)):
        if not (name.startswith('gui-part') and name.endswith('.pkg')):
            continue
        with zipfile.ZipFile(os.path.join(pkgDir, name)) as z:
            if entry in z.namelist():
                found.append((name, z.read(entry)))
    if len(found) != 1:
        raise RuntimeError('%s: erwartet genau ein Vorkommen, gefunden: %s' % (entry, [f[0] for f in found]))
    print('Gelesen: %s aus %s' % (entry, found[0][0]))
    return found[0][1]


def addSquadFrame(swf, className, childNames, matrix):
    ids = swf.symbolIds()
    if className not in ids:
        raise RuntimeError('Symbol %s nicht gefunden' % className)
    index = swf.findSprite(ids[className])
    sprite = Sprite(swf.tags[index])
    if sprite.frameCount != 1:
        raise RuntimeError('%s hat %d Bilder (erwartet 1) - Struktur geaendert?' % (className, sprite.frameCount))
    depths = {}
    for t in sprite.tags:
        if t.code in (TAG_PLACE_OBJECT2, TAG_PLACE_OBJECT3):
            info = parsePlace(t)
            if info['name'] in childNames:
                depths[info['name']] = info['depth']
    missing = [n for n in childNames if n not in depths]
    if missing:
        raise RuntimeError('%s: Kind-Objekte fehlen: %s' % (className, missing))
    if [t.code for t in sprite.tags[-2:]] != [TAG_SHOW_FRAME, TAG_END]:
        raise RuntimeError('%s: unerwartetes Ende der Zeitleiste' % className)
    frame2 = [colorMatrixMove(depths[n], matrix) for n in childNames] + [Tag(TAG_SHOW_FRAME, b'')]
    sprite.tags = sprite.tags[:-1] + frame2 + [sprite.tags[-1]]
    sprite.frameCount = 2
    swf.tags[index] = sprite.toTag()
    return ids[className], depths


def addLabelColorFrames(swf, className, childNames, colors):
    ids = swf.symbolIds()
    if className not in ids:
        raise RuntimeError('Symbol %s nicht gefunden' % className)
    index = swf.findSprite(ids[className])
    sprite = Sprite(swf.tags[index])
    if sprite.frameCount != 1:
        raise RuntimeError('%s hat %d Bilder (erwartet 1) - Struktur geaendert?' % (className, sprite.frameCount))
    places = {}
    for t in sprite.tags:
        if t.code in (TAG_PLACE_OBJECT2, TAG_PLACE_OBJECT3):
            info = parsePlace(t)
            if info['name'] in childNames:
                places[info['name']] = (info['depth'], placeFilters(t))
    missing = [n for n in childNames if n not in places]
    if missing:
        raise RuntimeError('%s: Kind-Objekte fehlen: %s' % (className, missing))
    if [t.code for t in sprite.tags[-2:]] != [TAG_SHOW_FRAME, TAG_END]:
        raise RuntimeError('%s: unerwartetes Ende der Zeitleiste' % className)
    # Die Zusatzbilder sind reine Markierungen (leere Bilder): Das Spiel
    # veraendert die Textfelder per Skript, daher wuerde Flash Filter aus der
    # Zeitleiste ohnehin ignorieren (im Spiel bestaetigt). Die Farbe setzt das
    # eigene Flash-Modul anhand von currentFrame.
    frames = [Tag(TAG_SHOW_FRAME, b'') for _ in colors]
    sprite.tags = sprite.tags[:-1] + frames + [sprite.tags[-1]]
    sprite.frameCount = 1 + len(colors)
    swf.tags[index] = sprite.toTag()
    return ids[className], dict((n, places[n][0]) for n in childNames)


def verify(originalRaw, patchedRaw, expected):
    """expected: {charId: (Klassenname, Bilderanzahl)} - nur diese Sprites
    duerfen sich aendern, und deren Bild 1 muss gleich bleiben."""
    a, b = Swf(originalRaw), Swf(patchedRaw)
    if len(a.tags) != len(b.tags):
        raise RuntimeError('Tag-Anzahl veraendert')
    changed = []
    for i, (ta, tb) in enumerate(zip(a.tags, b.tags)):
        if ta.code != tb.code:
            raise RuntimeError('Tag %d: Typ veraendert' % i)
        if ta.data != tb.data:
            changed.append(i)
    if len(changed) != len(expected):
        raise RuntimeError('Erwartet %d geaenderte Tags, gefunden: %s' % (len(expected), changed))
    for i in changed:
        tag = b.tags[i]
        charId = struct.unpack_from('<H', tag.data, 0)[0]
        if tag.code != TAG_DEFINE_SPRITE or charId not in expected:
            raise RuntimeError('Falscher Tag geaendert')
        className, frames = expected[charId]
        sa, sb = Sprite(a.tags[i]), Sprite(tag)
        if [t.data for t in sa.tags[:-1]] != [t.data for t in sb.tags[:len(sa.tags) - 1]]:
            raise RuntimeError('Bild 1 von %s wurde veraendert' % className)
        if sb.frameCount != frames:
            raise RuntimeError('%s hat %d statt %d Bilder' % (className, sb.frameCount, frames))
        print('  geprueft: %s (%d Bilder), Bild 1 unveraendert' % (className, frames))
    print('  geprueft: ActionScript und alle anderen Symbole unveraendert')


def main():
    wotPath = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_WOT
    matrix = buildPingColorMatrix(SQUAD_PING_COLOR)
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    colors = loadSquadColors()
    for swfName, className, childNames in TARGETS:
        raw = readFromPackages(wotPath, swfName)
        swf = Swf(raw)
        charId, depths = addSquadFrame(swf, className, childNames, matrix)
        expected = {charId: (className, 2)}
        print('  %s: Sprite %d, Ebenen %s' % (className, charId, depths))
        if swfName == LABEL_SWF:
            labelId, labelDepths = addLabelColorFrames(swf, LABEL_CLASS, LABEL_CHILDREN, colors)
            expected[labelId] = (LABEL_CLASS, 1 + len(colors))
            print('  %s: Sprite %d, Ebenen %s, %d Zugfarben' % (LABEL_CLASS, labelId, labelDepths, len(colors)))
        out = swf.toBytes()
        verify(raw, out, expected)
        path = os.path.join(OUT_DIR, swfName)
        with open(path, 'wb') as f:
            f.write(out)
        print('  geschrieben: %s (%d Bytes)' % (path, len(out)))
    print('Fertig. Danach tools\\rebuild.py ausfuehren.')


if __name__ == '__main__':
    main()
