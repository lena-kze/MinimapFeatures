# Minimap Features - Toetungslog (Abschussmeldungen ueber der Minimap) nur bei ALT
#
# Die Meldungen "X hat Y zerstoert" stehen in der Komponente
# battlePlayerMessages der Gefechtsseite. Blendet man sie aus, laufen neue und
# alte Meldungen in Flash unsichtbar mit ihrer normalen Zeit weiter. Deshalb
# reicht es, nur die Sichtbarkeit umzuschalten: Bei ALT steht genau das da,
# was im Originalspiel gerade zu sehen waere.
#
# Das Spiel blendet Komponenten auch selbst ein und aus (Ladebildschirm, Tab,
# Killcam) und merkt sich dafuer, was sichtbar war. Damit das zusammenpasst,
# wird an den beiden Flash-Aufrufen der Seite angesetzt:
#   - as_setComponentsVisibilityS: merkt sich, ob das Spiel den Log zeigen will,
#     und haelt ihn ohne ALT trotzdem versteckt.
#   - as_getComponentsVisibilityS: nennt den Log auch dann als sichtbar, wenn
#     nur diese Mod ihn versteckt. So holt das Spiel ihn nach Tab usw. zurueck.
# Andere Mods koennen dieselben Methoden ebenfalls umhuellen.
#
# Option "Eigene Kills und die deines Zuges trotzdem zeigen": Ohne ALT steht an derselben
# Stelle eine gefilterte Liste (Flash-Komponente SquadKillLog), in der nur
# eigene Kills und Kills der Zugmitglieder an Gegnern stehen. Mit ALT ist wieder die normale
# Liste zu sehen. Fuer die gefilterte Liste wird waehrend einer passenden
# Meldung mitgelesen, was das Spiel an seine eigene Liste schickt.

import logging

import BigWorld

from altminimapvehiclenames.settings.config_param import g_configParams

_logger = logging.getLogger(__name__)

_TAG = '[AltMinimapVehiclenames] '

ALIAS = 'battlePlayerMessages'
COMPONENT_ALIAS = 'MinimapFeaturesSquadKillLogUI'
_WANTED = '_minimapFeaturesKillLogWanted'

_orig = {}
_page = [None]
_altDown = [False]
# von dieser Mod versteckt (dann muss sie auch wieder einblenden)
_hiddenByMod = [False]
# angemeldete Flash-Komponente mit den eigenen und den Zug-Kills (oder None)
_component = [None]
# Einstellungen (Dauer, Farben ...), die das Spiel an seine Liste schickt;
# kommen in jedem Gefecht neu
_listSettings = [None]
# gerade wird die Meldung ueber einen eigenen oder Zug-Kill angezeigt
_capturing = [False]


def active():
    return bool(g_configParams.enabled() and g_configParams.killLogOnAlt())


def squadKillsEnabled():
    return bool(active() and g_configParams.killLogSquadKills())


def _suppressed():
    return active() and not _altDown[0]


def _isWanted(page):
    return getattr(page, _WANTED, True)


def _patched_set(self, visible, hidden):
    try:
        if hidden and ALIAS in hidden:
            setattr(self, _WANTED, False)
            _hiddenByMod[0] = False
        elif visible and ALIAS in visible:
            setattr(self, _WANTED, True)
            _hiddenByMod[0] = _suppressed()
            if _hiddenByMod[0]:
                visible = set(visible) - {ALIAS}
                hidden = set(hidden or ()) | {ALIAS}
    except Exception:
        _logger.exception('%s Toetungslog: Sichtbarkeit nicht angepasst', _TAG)
    result = _orig['as_setComponentsVisibilityS'](self, visible, hidden)
    _updateSquadList()
    return result


def _patched_get(self):
    result = _orig['as_getComponentsVisibilityS'](self)
    try:
        if result is not None and _hiddenByMod[0] and _isWanted(self) and ALIAS not in result:
            result = list(result) + [ALIAS]
    except Exception:
        _logger.exception('%s Toetungslog: Sichtbarkeit nicht ermittelbar', _TAG)
    return result


def _updateSquadList():
    # Die gefilterte Liste ist genau dann zu sehen, wenn das Spiel den Log
    # zeigen will und nur diese Mod ihn versteckt.
    component = _component[0]
    if component is not None:
        page = _page[0]
        component.setShown(bool(page is not None and _isWanted(page) and _suppressed() and squadKillsEnabled()))


def refresh():
    """Blendet den Toetungslog passend zu ALT und Einstellung ein oder aus."""
    page = _page[0]
    if page is None:
        return
    try:
        if not (active() or _hiddenByMod[0]):
            return
        # Vom Spiel selbst versteckt (Tab, Killcam) oder in diesem Modus nicht da
        if not _isWanted(page) or page.getComponent(ALIAS) is None:
            return
        hide = _suppressed()
        _hiddenByMod[0] = hide
        visible, hidden = (set(), {ALIAS}) if hide else ({ALIAS}, set())
        _orig['as_setComponentsVisibilityS'](page, visible, hidden)
        _updateSquadList()
    except Exception:
        _logger.exception('%s Toetungslog: Umschalten fehlgeschlagen', _TAG)


def _onShowExtendedInfo(event):
    try:
        _altDown[0] = bool(event.ctx['isDown'])
    except Exception:
        return
    refresh()


def _patched_populate(self, *args, **kwargs):
    try:
        from gui.shared import g_eventBus, EVENT_BUS_SCOPE
        from gui.shared.events import GameEvent
        if _page[0] is None:
            g_eventBus.addListener(GameEvent.SHOW_EXTENDED_INFO, _onShowExtendedInfo, scope=EVENT_BUS_SCOPE.BATTLE)
        _page[0] = self
        _altDown[0] = False
        _hiddenByMod[0] = False
    except Exception:
        _logger.exception('%s Toetungslog: Start fehlgeschlagen', _TAG)
    result = _orig['_populate'](self, *args, **kwargs)
    BigWorld.callback(0.0, refresh)
    _logger.info('%sToetungslog: %s%s', _TAG, 'nur bei ALT' if active() else 'normal',
                 ', eigene und Zug-Kills immer' if squadKillsEnabled() else '')
    return result


def _patched_dispose(self, *args, **kwargs):
    try:
        if _page[0] is self:
            from gui.shared import g_eventBus, EVENT_BUS_SCOPE
            from gui.shared.events import GameEvent
            g_eventBus.removeListener(GameEvent.SHOW_EXTENDED_INFO, _onShowExtendedInfo, scope=EVENT_BUS_SCOPE.BATTLE)
            _page[0] = None
            _altDown[0] = False
            _hiddenByMod[0] = False
    except Exception:
        _logger.exception('%s Toetungslog: Stopp fehlgeschlagen', _TAG)
    return _orig['_dispose'](self, *args, **kwargs)


_PATCHES = (('as_setComponentsVisibilityS', _patched_set),
            ('as_getComponentsVisibilityS', _patched_get),
            ('_populate', _patched_populate),
            ('_dispose', _patched_dispose))


def makeComponentClass():
    from gui.Scaleform.framework.entities.BaseDAAPIComponent import BaseDAAPIComponent

    class SquadKillLogComponent(BaseDAAPIComponent):

        def __init__(self):
            super(SquadKillLogComponent, self).__init__()
            self._ready = False

        def _populate(self):
            super(SquadKillLogComponent, self)._populate()
            _component[0] = self
            self.setup()
            _updateSquadList()

        def _dispose(self):
            if _component[0] is self:
                _component[0] = None
            super(SquadKillLogComponent, self)._dispose()

        def py_log(self, message):
            _logger.info('%sToetungslog, Flash: %s', _TAG, message)

        def setup(self):
            settings = _listSettings[0]
            if self._ready or settings is None or not squadKillsEnabled() or not self._isDAAPIInited():
                return
            try:
                self.flashObject.as_setup(settings)
                self._ready = True
            except Exception:
                _logger.exception('%s Toetungslog: Liste der Zug-Kills nicht angelegt', _TAG)

        def setShown(self, shown):
            try:
                if self._isDAAPIInited():
                    self.flashObject.as_setShown(shown)
            except Exception:
                _logger.exception('%s Toetungslog: Zug-Kills nicht umgeschaltet', _TAG)

        def showKill(self, methodName, key, text):
            self.setup()
            if self._ready and self._isDAAPIInited():
                self.flashObject.as_showKill(methodName, key, text)

    return SquadKillLogComponent


def _isSquadKill(panel, code, postfix, attackerID):
    """Hat man selbst oder ein Zugmitglied einen Gegner zerstoert?"""
    try:
        if not squadKillsEnabled() or not str(code).startswith('DEATH_'):
            return False
        # SELF = eigenes Fahrzeug, auch ganz ohne Zug
        if str(postfix).startswith('SELF_ENEMY'):
            return True
        return bool(str(postfix).startswith('ALLY_ENEMY')
                    and panel.sessionProvider.getCtx().isSquadMan(vID=attackerID))
    except Exception:
        _logger.exception('%s Toetungslog: Zugmitglied nicht erkannt', _TAG)
        return False


def _patched_byCode(self, code, postfix, targetID, attackerID, *args, **kwargs):
    _capturing[0] = _isSquadKill(self, code, postfix, attackerID)
    try:
        return _orig['_onShowPlayerMessageByCode'](self, code, postfix, targetID, attackerID, *args, **kwargs)
    finally:
        _capturing[0] = False


def _patched_setupList(self, data):
    try:
        _listSettings[0] = data
        if _component[0] is not None:
            _component[0].setup()
    except Exception:
        _logger.exception('%s Toetungslog: Einstellungen der Liste nicht gelesen', _TAG)
    return _orig['as_setupListS'](self, data)


def _makeShowPatch(name):

    def patched(self, key, text):
        result = _orig[name](self, key, text)
        if _capturing[0] and _component[0] is not None:
            try:
                _component[0].showKill(name[:-1], key, text)
                _logger.info('%sToetungslog: eigener oder Zug-Kill (%s)', _TAG, key)
            except Exception:
                _logger.exception('%s Toetungslog: Zug-Kill nicht angezeigt', _TAG)
        return result

    return patched


_PANEL_PATCHES = (('_onShowPlayerMessageByCode', _patched_byCode),
                  ('as_setupListS', _patched_setupList)) + tuple(
    (name, _makeShowPatch(name)) for name in (
        'as_showYellowMessageS', 'as_showRedMessageS', 'as_showPurpleMessageS',
        'as_showGreenMessageS', 'as_showGoldMessageS', 'as_showSelfMessageS'))

# in der Klasse selbst definierte Methoden (Rest ist geerbt)
_own = set()


def _pageClass():
    from gui.Scaleform.daapi.view.battle.shared.page import SharedPage
    return SharedPage


def _panelClass():
    from gui.Scaleform.daapi.view.battle.shared.messages.player_messages import PlayerMessages
    return PlayerMessages


def _patch(cls, patches):
    for name, func in patches:
        if name not in _orig:
            _orig[name] = getattr(cls, name)
            if name in cls.__dict__:
                _own.add(name)
            setattr(cls, name, func)


def _unpatch(cls, patches):
    for name, _ in patches:
        if name in _orig:
            original = _orig.pop(name)
            if name in _own:
                _own.discard(name)
                setattr(cls, name, original)
            else:
                delattr(cls, name)


def init():
    try:
        _patch(_pageClass(), _PATCHES)
        _patch(_panelClass(), _PANEL_PATCHES)
        _logger.info(_TAG + 'Toetungslog bei ALT: bereit')
    except Exception:
        _logger.exception('%s Toetungslog: Initialisierung fehlgeschlagen', _TAG)


def fini():
    try:
        _unpatch(_panelClass(), _PANEL_PATCHES)
        _unpatch(_pageClass(), _PATCHES)
    except Exception:
        _logger.exception('%s Toetungslog: Beenden fehlgeschlagen', _TAG)
