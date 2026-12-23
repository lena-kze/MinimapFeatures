# Minimap Features - Zugnummer gegnerischer Zuege in den Overhead-Markern
#
# Das Spiel schickt Fahrzeugname und Spielername als Text an jeden
# Fahrzeug-Marker (VehicleMarkerPlugin._setVehicleInfoMarker). Welcher Text
# sichtbar ist, entscheidet der Marker selbst anhand der Marker-Einstellungen
# des Spiels (getrennt fuer lebende Gegner "enemy" und Zerstoerte "dead",
# jeweils normal "Base" und mit Alt "Alt").
#
# Diese Mod haengt die Zugnummer (formatiert wie auf der Minimap) an genau
# einen der beiden Texte:
#   - Fahrzeugname sichtbar  -> an den Fahrzeugnamen (auch wenn der
#                               Spielername zusaetzlich sichtbar ist)
#   - nur Spielername        -> an den Spielernamen
#   - nichts sichtbar        -> nichts (bleibt ausgeblendet)
# Aendert sich das durch Alt, einen Abschuss oder geaenderte
# Marker-Einstellungen, werden die Infos des betroffenen Markers neu gesendet
# (das macht das Spiel selbst bei jeder Aktualisierung der Spielerdaten).
#
# Lebt aus einem Zug nur noch einer, verschwindet die Markierung des Zuges
# (abschaltbar: marker-last-alive-plain). Auch das laeuft ueber das Neusenden.
#
# Nur gegnerische Zugmitglieder. Es werden keine Spieldateien veraendert.

import logging

import BigWorld

from altminimapvehiclenames.settings.config_param import g_configParams

_logger = logging.getLogger(__name__)

_TAG = '[AltMinimapVehiclenames] '

VEHICLE = 'vehicle'
PLAYER = 'player'
PLAIN = 'plain'        # Zug hat keine zwei Lebenden mehr: keine Markierung

# Positionen in den Argumenten von _setVehicleInfoMarker(vehicleID, handle, *args):
# classTag, iconPath, vehicleName, level, playerFullName, playerName, ...
_ARG_INDEX = {VEHICLE: 2, PLAYER: 5}

_orig = {}
_plugins = []          # laufende VehicleMarkerPlugin-Instanzen
_altDown = [False]
_targets = {}          # vehicleID -> zuletzt gesendeter Stand (VEHICLE/PLAYER/PLAIN/None)
_logged = set()
_listening = [False]


def _log(message):
    _logger.info(_TAG + 'Overhead-Marker: ' + message)


def active():
    try:
        return bool(g_configParams.enabled() and g_configParams.markerMarkEnemySquads())
    except Exception:
        _logger.exception('%s Overhead-Marker: Einstellung nicht lesbar', _TAG)
        return False


def labelTarget(settings, altDown):
    """Welches Feld beschriftet wird: VEHICLE, PLAYER oder None (nichts sichtbar)."""
    if not settings:
        return None
    prefix = 'markerAlt' if altDown else 'markerBase'
    if settings.get(prefix + 'VehicleName'):
        return VEHICLE
    if settings.get(prefix + 'PlayerName'):
        return PLAYER
    return None


def _toUnicode(text):
    if isinstance(text, unicode):
        return text
    try:
        return str(text).decode('utf-8', 'replace')
    except Exception:
        return u''


def decorateArgs(args, target, squadIndex):
    from altminimapvehiclenames import core
    args = list(args)
    index = _ARG_INDEX[target]
    args[index] = core.markerLabel(_toUnicode(args[index]), squadIndex)
    return args


def _enemySquadIndex(plugin, vInfo):
    """Zugnummer, wenn vInfo ein gegnerisches Zugmitglied ist, sonst 0."""
    try:
        if vInfo is None or not vInfo.isSquadMan():
            return 0
        if not plugin.sessionProvider.getArenaDP().isEnemyTeam(vInfo.team):
            return 0
        return int(getattr(vInfo, 'squadIndex', 0) or 0)
    except Exception:
        return 0


def _isAlive(vInfo):
    try:
        return bool(vInfo.isAlive())
    except Exception:
        return True


def _lastAlivePlain():
    try:
        return bool(g_configParams.markerLastAlivePlain())
    except Exception:
        _logger.exception('%s Overhead-Marker: Einstellung nicht lesbar', _TAG)
        return False


def _platoonAliveCount(arenaDP, team, squadIndex):
    count = 0
    for vInfo in arenaDP.getVehiclesInfoIterator():
        if (vInfo.team == team and vInfo.isSquadMan()
                and getattr(vInfo, 'squadIndex', 0) == squadIndex and _isAlive(vInfo)):
            count += 1
    return count


def _targetFor(plugin, vInfo):
    if _lastAlivePlain() and _platoonAliveCount(
            plugin.sessionProvider.getArenaDP(), vInfo.team, vInfo.squadIndex) < 2:
        return PLAIN
    settings = plugin.settingsCore.getSetting('enemy' if _isAlive(vInfo) else 'dead')
    return labelTarget(settings, _altDown[0])


def _patched_setVehicleInfoMarker(self, vehicleID, handle, *args):
    try:
        if active() and len(args) > max(_ARG_INDEX.values()):
            vInfo = self.sessionProvider.getArenaDP().getVehicleInfo(vehicleID)
            squadIndex = _enemySquadIndex(self, vInfo)
            if squadIndex > 0:
                target = _targetFor(self, vInfo)
                # merken, welches Feld die Nummer jetzt traegt (None = keins)
                _targets[vehicleID] = target
                if target in _ARG_INDEX:
                    args = decorateArgs(args, target, squadIndex)
                    key = (vehicleID, target)
                    if key not in _logged:
                        _logged.add(key)
                        _log('Fahrzeug %s, Zug %s -> %s: %r'
                             % (vehicleID, squadIndex, target, args[_ARG_INDEX[target]]))
                elif target == PLAIN and (vehicleID, PLAIN) not in _logged:
                    _logged.add((vehicleID, PLAIN))
                    _log('Fahrzeug %s, Zug %s -> keine Markierung (weniger als zwei leben)'
                         % (vehicleID, squadIndex))
            else:
                _targets.pop(vehicleID, None)
    except Exception:
        _logger.exception('%s Overhead-Marker: Zugnummer nicht gesetzt', _TAG)
    return _orig['_setVehicleInfoMarker'](self, vehicleID, handle, *args)


def refresh():
    """Sendet die Infos der Marker neu, deren Beschriftung sich geaendert hat
    (Alt, Abschuss, Einstellungen)."""
    if not active():
        return
    for plugin in list(_plugins):
        try:
            arenaDP = plugin.sessionProvider.getArenaDP()
            ctx = plugin.sessionProvider.getCtx()
            for vehicleID, marker in list(plugin._markers.items()):
                vInfo = arenaDP.getVehicleInfo(vehicleID)
                if _enemySquadIndex(plugin, vInfo) <= 0:
                    continue
                target = _targetFor(plugin, vInfo)
                # nichts sichtbar: Text bleibt wie er ist (ausgeblendet)
                if target is None or _targets.get(vehicleID) == target:
                    continue
                plugin._setVehicleInfo(marker, vInfo, arenaDP.getPlayerGuiProps(vehicleID, vInfo.team),
                                       ctx.getPlayerFullNameParts(vehicleID))
        except Exception:
            _logger.exception('%s Overhead-Marker: Auffrischen fehlgeschlagen', _TAG)


def _onShowExtendedInfo(event):
    try:
        _altDown[0] = bool(event.ctx['isDown'])
    except Exception:
        return
    refresh()


def _onVehicleKilled(targetID, *args):
    # Der Status "zerstoert" kommt erst kurz danach in den Arena-Daten an.
    # Alle pruefen: der Abschuss kann auch die Zugkollegen betreffen.
    BigWorld.callback(0.1, refresh)
    BigWorld.callback(1.0, refresh)


def _onSettingsChanged(diff):
    try:
        if 'enemy' in diff or 'dead' in diff:
            BigWorld.callback(0.0, refresh)
    except Exception:
        _logger.exception('%s Overhead-Marker: Einstellungs-Aenderung nicht verarbeitet', _TAG)


def _subscribe(plugin):
    from gui.shared import g_eventBus, EVENT_BUS_SCOPE
    from gui.shared.events import GameEvent
    if not _listening[0]:
        g_eventBus.addListener(GameEvent.SHOW_EXTENDED_INFO, _onShowExtendedInfo, scope=EVENT_BUS_SCOPE.BATTLE)
        _listening[0] = True
    arena = getattr(BigWorld.player(), 'arena', None)
    if arena is not None:
        arena.onVehicleKilled += _onVehicleKilled
    plugin.settingsCore.onSettingsChanged += _onSettingsChanged


def _unsubscribe(plugin):
    from gui.shared import g_eventBus, EVENT_BUS_SCOPE
    from gui.shared.events import GameEvent
    if _listening[0] and not _plugins:
        g_eventBus.removeListener(GameEvent.SHOW_EXTENDED_INFO, _onShowExtendedInfo, scope=EVENT_BUS_SCOPE.BATTLE)
        _listening[0] = False
    arena = getattr(BigWorld.player(), 'arena', None)
    if arena is not None:
        try:
            arena.onVehicleKilled -= _onVehicleKilled
        except Exception:
            pass
    try:
        plugin.settingsCore.onSettingsChanged -= _onSettingsChanged
    except Exception:
        pass


def _patched_start(self, *args, **kwargs):
    result = _orig['start'](self, *args, **kwargs)
    try:
        if not _plugins:
            _altDown[0] = False
            _targets.clear()
            _logged.clear()
        if self not in _plugins:
            _plugins.append(self)
            _subscribe(self)
        _log('bereit (%s)' % ('an' if active() else 'aus'))
    except Exception:
        _logger.exception('%s Overhead-Marker: Start fehlgeschlagen', _TAG)
    return result


def _patched_stop(self, *args, **kwargs):
    try:
        if self in _plugins:
            _plugins.remove(self)
            _unsubscribe(self)
        if not _plugins:
            _targets.clear()
            _altDown[0] = False
    except Exception:
        _logger.exception('%s Overhead-Marker: Stopp fehlgeschlagen', _TAG)
    return _orig['stop'](self, *args, **kwargs)


_PATCHES = (('_setVehicleInfoMarker', _patched_setVehicleInfoMarker),
            ('start', _patched_start),
            ('stop', _patched_stop))


def _pluginClass():
    from gui.Scaleform.daapi.view.battle.shared.markers2d.vehicle_plugins import VehicleMarkerPlugin
    return VehicleMarkerPlugin


def init():
    try:
        cls = _pluginClass()
        for name, func in _PATCHES:
            if name not in _orig:
                _orig[name] = getattr(cls, name)
                setattr(cls, name, func)
        _logger.info(_TAG + 'Zugnummer in Overhead-Markern: bereit')
    except Exception:
        _logger.exception('%s Zugnummer in Overhead-Markern: Initialisierung fehlgeschlagen', _TAG)


def fini():
    try:
        cls = _pluginClass()
        for name, _ in _PATCHES:
            if name in _orig:
                setattr(cls, name, _orig.pop(name))
    except Exception:
        _logger.exception('%s Zugnummer in Overhead-Markern: Beenden fehlgeschlagen', _TAG)
