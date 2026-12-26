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

import logging

import BigWorld

from altminimapvehiclenames.settings.config_param import g_configParams

_logger = logging.getLogger(__name__)

_TAG = '[AltMinimapVehiclenames] '

ALIAS = 'battlePlayerMessages'
_WANTED = '_minimapFeaturesKillLogWanted'

_orig = {}
_page = [None]
_altDown = [False]
# von dieser Mod versteckt (dann muss sie auch wieder einblenden)
_hiddenByMod = [False]


def active():
    return bool(g_configParams.enabled() and g_configParams.killLogOnAlt())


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
    return _orig['as_setComponentsVisibilityS'](self, visible, hidden)


def _patched_get(self):
    result = _orig['as_getComponentsVisibilityS'](self)
    try:
        if result is not None and _hiddenByMod[0] and _isWanted(self) and ALIAS not in result:
            result = list(result) + [ALIAS]
    except Exception:
        _logger.exception('%s Toetungslog: Sichtbarkeit nicht ermittelbar', _TAG)
    return result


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
    _logger.info('%sToetungslog: %s', _TAG, 'nur bei ALT' if active() else 'normal')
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


def _pageClass():
    from gui.Scaleform.daapi.view.battle.shared.page import SharedPage
    return SharedPage


def init():
    try:
        cls = _pageClass()
        for name, func in _PATCHES:
            if name not in _orig:
                _orig[name] = getattr(cls, name)
                setattr(cls, name, func)
        _logger.info(_TAG + 'Toetungslog bei ALT: bereit')
    except Exception:
        _logger.exception('%s Toetungslog: Initialisierung fehlgeschlagen', _TAG)


def fini():
    try:
        cls = _pageClass()
        for name, _ in _PATCHES:
            if name in _orig:
                setattr(cls, name, _orig.pop(name))
    except Exception:
        _logger.exception('%s Toetungslog: Beenden fehlgeschlagen', _TAG)
