# Minimap Features - Zugfarben in Spielerliste und Minimap (Flash-Modul)
#
# Spielerliste und Minimap-Beschriftung lassen sich aus Python nicht
# einfaerben. Deshalb laedt die
# Mod im Gefecht ein eigenes, kleines Flash-Modul (minimapFeaturesBattle.swf,
# Quelltext in flashsrc/, gebaut mit tools/build_flash.py):
#
#   1. SharedPage._populate (Gefechtsseite fertig) -> unsichtbares Fenster
#      "MinimapFeaturesInjector" laden.
#   2. Das Fenster haengt die Komponente PanelColors an die Gefechtsseite und
#      meldet sie unter "MinimapFeaturesPanelColorsUI" an. Python erzeugt dazu
#      PanelColorsComponent (unten).
#   3. PanelColorsComponent schickt
#      - die Farben fuer die Spielerliste (vehicleID -> 0xRRGGBB). Flash
#        toent nur die Hintergruende lebender Spieler; Tote bleiben normal.
#      - die Farbliste fuer die Minimap. Flash liest die Bildnummer jedes
#        Fahrzeug-Symbols (von squad_colors per gotoAndStop gesetzt) und setzt
#        den Farbfilter auf dessen Beschriftung.
#
# Sind beide Schalter aus, wird nichts geladen.

import logging

import BigWorld

from altminimapvehiclenames.core import squad_colors

_logger = logging.getLogger(__name__)

_TAG = '[AltMinimapVehiclenames] '

INJECTOR_ALIAS = 'MinimapFeaturesInjector'
COMPONENT_ALIAS = 'MinimapFeaturesPanelColorsUI'
SWF = 'minimapFeaturesBattle.swf'
# Anteil der Zugfarbe am Zeilen-Hintergrund (0 = Original, 1 = volle Farbe)
STRENGTH = 0.5

_orig_populate = None
_registered = False
_active = None  # angemeldete PanelColorsComponent (oder None)
_refreshPending = False


def _log(message):
    _logger.info(_TAG + 'Spielerliste: ' + message)


def _entitiesFactory():
    try:
        from gui.Scaleform.framework import g_entitiesFactories
        return g_entitiesFactories
    except ImportError:
        from helpers import dependency
        from skeletons.gui.impl import IGuiLoader
        return dependency.instance(IGuiLoader).entitiesFactory


def _onLabelFrameChanged():
    # Mehrere Wechsel im selben Moment zu einem Auffrischen zusammenfassen
    global _refreshPending
    if _active is None or _refreshPending:
        return
    _refreshPending = True
    BigWorld.callback(0.0, _refreshMinimap)


def _refreshMinimap():
    global _refreshPending
    _refreshPending = False
    if _active is not None:
        _active.refreshMinimap()


def _makeComponentClass():
    from gui.Scaleform.framework.entities.BaseDAAPIComponent import BaseDAAPIComponent
    from helpers import dependency
    from skeletons.gui.battle_session import IBattleSessionProvider

    class PanelColorsComponent(BaseDAAPIComponent):
        sessionProvider = dependency.descriptor(IBattleSessionProvider)

        def __init__(self):
            super(PanelColorsComponent, self).__init__()
            self._arena = None
            self._disposed = False
            self._lastSent = None

        def _populate(self):
            global _active
            super(PanelColorsComponent, self)._populate()
            _active = self
            _log('Flash-Modul angemeldet (Minimap %s, Spielerliste %s)'
                 % ('an' if squad_colors.minimapEnabled() else 'aus',
                    'an' if squad_colors.panelEnabled() else 'aus'))
            try:
                self.flashObject.as_setMinimapPalette(squad_colors.palette(),
                                                      squad_colors.minimapEnabled())
            except Exception:
                _logger.exception('%s Minimap-Farben nicht gesendet', _TAG)
            arena = getattr(BigWorld.player(), 'arena', None)
            if arena is not None:
                arena.onVehicleAdded += self._onArenaChanged
                arena.onVehicleUpdated += self._onArenaChanged
                arena.onNewVehicleListReceived += self._onArenaChanged
                self._arena = arena
            self._send()

        def _dispose(self):
            global _active
            if _active is self:
                _active = None
            self._disposed = True
            arena, self._arena = self._arena, None
            if arena is not None:
                try:
                    arena.onVehicleAdded -= self._onArenaChanged
                    arena.onVehicleUpdated -= self._onArenaChanged
                    arena.onNewVehicleListReceived -= self._onArenaChanged
                except Exception:
                    _logger.exception('%s Spielerliste: Abmelden fehlgeschlagen', _TAG)
            super(PanelColorsComponent, self)._dispose()

        def _onArenaChanged(self, *args):
            # Die Arena-Daten werden erst nach diesem Ereignis aktualisiert.
            BigWorld.callback(0.0, self._send)

        def refreshMinimap(self):
            if self._disposed or not self._isDAAPIInited():
                return
            try:
                self.flashObject.as_refreshMinimap()
            except Exception:
                _logger.exception('%s Minimap-Farben nicht aufgefrischt', _TAG)

        def py_log(self, message):
            _log('Flash: %s' % message)

        def _send(self):
            if self._disposed or not self._isDAAPIInited():
                return
            try:
                colors = squad_colors.panelColors(self.sessionProvider.getArenaDP())
                self.flashObject.as_setColors(colors, STRENGTH)
                summary = sorted(colors.items())
                if summary != self._lastSent:
                    self._lastSent = summary
                    _log('%d Spieler gegnerischer Zuege in der Liste: %s'
                         % (len(colors), ', '.join('%s=#%06X' % (k, v) for k, v in summary)))
            except Exception:
                _logger.exception('%s Spielerliste: Farben nicht gesendet', _TAG)

    return PanelColorsComponent


def _register():
    global _registered
    if _registered:
        return
    from frameworks.wulf import WindowLayer
    from gui.Scaleform.framework import ComponentSettings, ScopeTemplates, ViewSettings
    from gui.Scaleform.framework.entities.View import View
    factory = _entitiesFactory()
    factory.addSettings(ViewSettings(INJECTOR_ALIAS, View, SWF, WindowLayer.WINDOW, None,
                                     ScopeTemplates.DEFAULT_SCOPE))
    factory.addSettings(ComponentSettings(COMPONENT_ALIAS, _makeComponentClass(),
                                          ScopeTemplates.DEFAULT_SCOPE))
    _registered = True


def _loadInjector():
    try:
        from gui.Scaleform.framework.managers.loaders import SFViewLoadParams
        from gui.shared.personality import ServicesLocator
        app = ServicesLocator.appLoader.getDefBattleApp()
        if app is None:
            _log('keine Gefechts-App, nichts geladen')
            return
        app.loadView(SFViewLoadParams(INJECTOR_ALIAS))
        _log('Flash-Modul wird geladen')
    except Exception:
        _logger.exception('%s Spielerliste: Flash-Modul nicht ladbar', _TAG)


def _patched_populate(self):
    _orig_populate(self)
    try:
        if squad_colors.anyEnabled():
            BigWorld.callback(0.0, _loadInjector)
    except Exception:
        _logger.exception('%s Spielerliste: Start fehlgeschlagen', _TAG)


def init():
    global _orig_populate
    try:
        _register()
        squad_colors.onLabelFrameChanged = _onLabelFrameChanged
        from gui.Scaleform.daapi.view.battle.shared.page import SharedPage
        if _orig_populate is None:
            _orig_populate = SharedPage._populate
            SharedPage._populate = _patched_populate
        _logger.info(_TAG + 'Zugfarben Spielerliste: bereit')
    except Exception:
        _logger.exception('%s Zugfarben Spielerliste: Initialisierung fehlgeschlagen', _TAG)


def fini():
    global _orig_populate
    squad_colors.onLabelFrameChanged = None
    try:
        if _orig_populate is not None:
            from gui.Scaleform.daapi.view.battle.shared.page import SharedPage
            SharedPage._populate = _orig_populate
            _orig_populate = None
    except Exception:
        _logger.exception('%s Zugfarben Spielerliste: Beenden fehlgeschlagen', _TAG)
