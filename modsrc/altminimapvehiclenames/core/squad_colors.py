# Minimap Features - Zugfarben fuer gegnerische Zuege
#
# Jeder gegnerische Zug bekommt anhand seiner Zugnummer (dieselbe Nummer wie
# in der Teamliste) eine eigene, gut lesbare Farbe. Auf der Minimap wird die
# Beschriftung (Fahrzeugname + Zugnummer) in dieser Farbe angezeigt.
#
# Technik Minimap:
#   tools/build_ping_swfs.py gibt dem Minimap-Symbol "VehicleEntry" 8 Bilder
#   (1 = Original, 2.. = Zugfarbe). Die Mod schaltet jedes Fahrzeug-Symbol mit
#   gotoAndStop auf sein Bild. Weil das Spiel die Textfelder per Skript
#   veraendert, ignoriert Flash die Filter der Zusatzbilder (im Spiel
#   bestaetigt). Die Bildnummer dient daher nur als Markierung: das eigene
#   Flash-Modul (panel_colors.py, flashsrc/) liest currentFrame jedes
#   Fahrzeug-Symbols und setzt den Farbfilter auf die Textfelder selbst.
#   Weil das Symbol mehrere Bilder hat, MUSS jedes Fahrzeug-Symbol gestoppt
#   werden - deshalb ruft applyLabelColor() immer gotoAndStop auf.
#
# Technik Spielerliste: siehe panel_colors.py.
#
# Die Farbliste ist die einzige Quelle: build_ping_swfs.py und das
# Flash-Modul bekommen sie von hier.

import logging

from altminimapvehiclenames.settings.config_param import g_configParams, DEFAULT_SQUAD_COLORS

_logger = logging.getLogger(__name__)

_TAG = '[AltMinimapVehiclenames] '

_FLASH_METHOD = 'gotoAndStop'
NORMAL_FRAME = 1

# Reihenfolge = Zugnummer 1, 2, 3, ... (danach wieder von vorn). Die Anzahl
# ist fest (7, entspricht den Zusatzbildern im Minimap-Symbol); die Farben
# selbst sind in den Einstellungen waehlbar (enemy-squad-color-1..7).
SQUAD_COLORS = DEFAULT_SQUAD_COLORS

# vehicleID -> zuletzt gesetztes Bild (nur fuer das Log, ein Eintrag pro Wechsel)
_lastFrame = {}

# Wird von panel_colors gesetzt: Flash-Modul ueber geaenderte Bilder informieren
onLabelFrameChanged = None


def _param(name):
    try:
        return bool(g_configParams.enabled() and getattr(g_configParams, name)())
    except Exception:
        _logger.exception('%s Einstellung %s nicht lesbar', _TAG, name)
        return False


def minimapEnabled():
    return _param('enemySquadColorsMinimap')


def panelEnabled():
    return _param('enemySquadColorsPanel')


def anyEnabled():
    return minimapEnabled() or panelEnabled()


def currentColors():
    """Eingestellte Zugfarben als '#RRGGBB' (Index 0 = Zug 1)."""
    result = []
    for number, default in enumerate(SQUAD_COLORS, 1):
        try:
            red, green, blue = getattr(g_configParams, 'enemySquadColor%d' % number)()
            result.append('#%02X%02X%02X' % (red, green, blue))
        except Exception:
            _logger.exception('%s Zugfarbe %d nicht lesbar, nehme Standard', _TAG, number)
            result.append(default)
    return result


def palette():
    """Farben als Zahlen 0xRRGGBB; Index 0 = Bild 2."""
    return [int(color[1:], 16) for color in currentColors()]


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
    return None if index is None else currentColors()[index]


def labelFrameFor(info):
    """Bild fuer die Minimap-Beschriftung: 1 = Original, 2.. = Zugfarbe."""
    if info is None or not minimapEnabled():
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
        if onLabelFrameChanged is not None:
            try:
                onLabelFrameChanged()
            except Exception:
                _logger.exception('%s Zugfarbe: Flash-Modul nicht benachrichtigt', _TAG)
        if frame != NORMAL_FRAME:
            _logger.info(_TAG + 'Zugfarbe: Fahrzeug %s, Zug %s -> %s (Bild %d)'
                         % (vehicleID, info.get('squadIndex'), colorFor(info.get('squadIndex')), frame))


def panelColors(arenaDP):
    """Farben fuer die Spielerliste: {'vehicleID': 0xRRGGBB} fuer alle
    Spieler gegnerischer Zuege (gleiche Zuordnung wie auf der Minimap)."""
    result = {}
    if arenaDP is None or not panelEnabled():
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
