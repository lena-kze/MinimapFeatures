# Minimap Features - Zugfarben fuer gegnerische Zuege (Spielerliste)
#
# Jeder gegnerische Zug bekommt anhand seiner Zugnummer (dieselbe Nummer wie
# in der Teamliste) eine eigene Farbe. In der Spielerliste wird der
# Zeilen-Hintergrund lebender Spieler dieses Zuges darin getoent; die
# Technik steht in panel_colors.py.
#
# Die Standardfarben stehen in config_param.DEFAULT_SQUAD_COLORS, die
# eingestellten Farben in enemy-squad-color-1..7.

import logging

from altminimapvehiclenames.settings.config_param import g_configParams, DEFAULT_SQUAD_COLORS

_logger = logging.getLogger(__name__)

_TAG = '[AltMinimapVehiclenames] '

# Reihenfolge = Zugnummer 1, 2, 3, ... (danach wieder von vorn).
SQUAD_COLORS = DEFAULT_SQUAD_COLORS


def _param(name):
    try:
        return bool(g_configParams.enabled() and getattr(g_configParams, name)())
    except Exception:
        _logger.exception('%s Einstellung %s nicht lesbar', _TAG, name)
        return False


def panelEnabled():
    return _param('enemySquadColorsPanel')


def lastAlivePlain():
    return _param('enemySquadColorsLastAlivePlain')


def _isAlive(vInfo):
    try:
        return bool(vInfo.isAlive())
    except Exception:
        return True


def platoonAliveCount(arenaDP, team, squadIndex):
    """Anzahl lebender Spieler eines Zuges (fuer Minimap und Overhead-Marker)."""
    count = 0
    for vInfo in arenaDP.getVehiclesInfoIterator():
        if (vInfo.team == team and vInfo.isSquadMan()
                and getattr(vInfo, 'squadIndex', 0) == squadIndex and _isAlive(vInfo)):
            count += 1
    return count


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


def panelColors(arenaDP):
    """Farben fuer die Spielerliste: {'vehicleID': 0xRRGGBB} fuer alle
    Spieler gegnerischer Zuege."""
    result = {}
    if arenaDP is None or not panelEnabled():
        return result
    members = []
    alive = {}  # (Team, Zugnummer) -> Anzahl lebender Spieler
    for vInfo in arenaDP.getVehiclesInfoIterator():
        try:
            if not arenaDP.isEnemyTeam(vInfo.team) or not vInfo.isSquadMan():
                continue
            key = (vInfo.team, getattr(vInfo, 'squadIndex', 0))
            members.append((vInfo, key))
            if _isAlive(vInfo):
                alive[key] = alive.get(key, 0) + 1
        except Exception:
            _logger.exception('%s Zugfarbe Spielerliste: Fahrzeug nicht lesbar', _TAG)
    plainLast = lastAlivePlain()
    for vInfo, key in members:
        # Lebt nur noch einer aus dem Zug, gibt es kein Zusammenspiel mehr:
        # dann (wenn eingestellt) ganz normal anzeigen.
        if plainLast and alive.get(key, 0) < 2:
            continue
        color = colorFor(key[1])
        if color:
            result[str(vInfo.vehicleID)] = int(color[1:], 16)
    return result
