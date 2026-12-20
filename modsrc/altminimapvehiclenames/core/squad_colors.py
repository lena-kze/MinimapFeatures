# Minimap Features - Zugfarben fuer gegnerische Zuege
#
# Jeder gegnerische Zug bekommt anhand seiner Zugnummer (dieselbe Nummer wie
# in der Teamliste) eine eigene, gut lesbare Farbe. Auf der Minimap wird die
# Beschriftung (Fahrzeugname + Zugnummer) in dieser Farbe angezeigt.
#
# Technik (wie bei den blauen Zug-Pings, kein neu kompiliertes ActionScript):
#   tools/build_ping_swfs.py gibt dem Minimap-Symbol "VehicleEntry" je Farbe
#   ein weiteres Bild, in dem die beiden Beschriftungs-Textfelder einen
#   ColorMatrixFilter in dieser Farbe tragen. Bild 1 ist das Original. Die Mod
#   schaltet mit der eingebauten Flash-Methode gotoAndStop auf das passende
#   Bild. Da das Symbol jetzt mehrere Bilder hat, MUSS jedes Fahrzeug-Symbol
#   gestoppt werden (sonst wuerde es durch die Farben laufen) - deshalb ruft
#   applyLabelColor() immer gotoAndStop auf, auch wenn die Funktion aus ist.
#
# Die Farbliste ist die einzige Quelle: build_ping_swfs.py liest sie von hier.

import logging

from altminimapvehiclenames.settings.config_param import g_configParams

_logger = logging.getLogger(__name__)

_TAG = '[AltMinimapVehiclenames] '

_FLASH_METHOD = 'gotoAndStop'
NORMAL_FRAME = 1

# Reihenfolge = Zugnummer 1, 2, 3, ... (danach wieder von vorn)
SQUAD_COLORS = [
    '#FFD740',  # 1 Gelb
    '#40C4FF',  # 2 Hellblau
    '#FF80AB',  # 3 Rosa
    '#B2FF59',  # 4 Hellgruen
    '#FFAB40',  # 5 Orange
    '#EA80FC',  # 6 Violett
    '#64FFDA',  # 7 Tuerkis
]

# vehicleID -> zuletzt gesetztes Bild (nur fuer das Log, ein Eintrag pro Wechsel)
_lastFrame = {}


def featureEnabled():
    try:
        return bool(g_configParams.enabled() and g_configParams.enemySquadColors())
    except Exception:
        _logger.exception('%s Einstellung enemy-squad-colors nicht lesbar', _TAG)
        return False


def colorIndex(squadIndex):
    try:
        number = int(squadIndex)
    except (TypeError, ValueError):
        return None
    if number <= 0:
        return None
    return (number - 1) % len(SQUAD_COLORS)


def colorFor(squadIndex):
    index = colorIndex(squadIndex)
    return None if index is None else SQUAD_COLORS[index]


def labelFrameFor(info):
    """Bild fuer die Minimap-Beschriftung: 1 = Original, 2.. = Zugfarbe."""
    if info is None or not featureEnabled():
        return NORMAL_FRAME
    if not (info.get('isEnemy') and info.get('isSquad')):
        return NORMAL_FRAME
    index = colorIndex(info.get('squadIndex', 0))
    if index is None:
        return NORMAL_FRAME
    return NORMAL_FRAME + 1 + index


def applyLabelColor(plugin, entry, vehicleID, info):
    frame = labelFrameFor(info)
    try:
        plugin._invoke(entry.getID(), _FLASH_METHOD, frame)
    except Exception:
        _logger.exception('%s Zugfarbe: Bild %s nicht setzbar', _TAG, frame)
        return
    if _lastFrame.get(vehicleID) != frame:
        _lastFrame[vehicleID] = frame
        if frame != NORMAL_FRAME:
            _logger.info(_TAG + 'Zugfarbe: Fahrzeug %s, Zug %s -> %s (Bild %d)'
                         % (vehicleID, info.get('squadIndex'), colorFor(info.get('squadIndex')), frame))


def panelColors(arenaDP):
    """Farben fuer die Spielerliste: {'vehicleID': 0xRRGGBB} fuer alle
    Spieler gegnerischer Zuege (gleiche Zuordnung wie auf der Minimap)."""
    result = {}
    if arenaDP is None or not featureEnabled():
        return result
    for vInfo in arenaDP.getVehiclesInfoIterator():
        try:
            if not arenaDP.isEnemyTeam(vInfo.team) or not vInfo.isSquadMan():
                continue
            color = colorFor(getattr(vInfo, 'squadIndex', 0))
            if color:
                result[str(vInfo.vehicleID)] = int(color[1:], 16)
        except Exception:
            _logger.exception('%s Zugfarbe Spielerliste: Fahrzeug nicht lesbar', _TAG)
    return result


def reset():
    _lastFrame.clear()
