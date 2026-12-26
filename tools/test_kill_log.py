"""
Tests fuer den Toetungslog bei ALT (core/kill_log.py), Python 3 mit
simulierter Gefechtsseite.

FakeFlash haelt die echte Sichtbarkeit, SharedPage bildet die Umschaltung des
Spiels nach (Ladebildschirm, Tab, Killcam): sichtbare Komponenten merken,
verstecken, spaeter genau diese wieder zeigen.
"""
import sys
import types as _t

SRC = "modsrc/altminimapvehiclenames/core/kill_log.py"
LOG = "battlePlayerMessages"
fails = []


def check(name, cond):
    print("[%s] %s" % ("OK " if cond else "FEHLER", name))
    if not cond:
        fails.append(name)


class _Param(object):
    def __init__(self, value):
        self.value = value

    def __call__(self):
        return self.value


params = _t.SimpleNamespace(enabled=_Param(True), killLogOnAlt=_Param(True))
_callbacks = []
BigWorld = _t.ModuleType("BigWorld")
BigWorld.callback = lambda delay, fn: _callbacks.append(fn)
sys.modules["BigWorld"] = BigWorld

for name in ("altminimapvehiclenames", "altminimapvehiclenames.settings", "gui", "gui.Scaleform", "gui.Scaleform.daapi",
             "gui.Scaleform.daapi.view", "gui.Scaleform.daapi.view.battle", "gui.Scaleform.daapi.view.battle.shared"):
    m = _t.ModuleType(name)
    m.__path__ = []
    sys.modules[name] = m
_cp = _t.ModuleType("altminimapvehiclenames.settings.config_param")
_cp.g_configParams = params
sys.modules[_cp.__name__] = _cp

listeners = []
_shared = _t.ModuleType("gui.shared")
_shared.__path__ = []
_shared.EVENT_BUS_SCOPE = _t.SimpleNamespace(BATTLE="battle")
_shared.g_eventBus = _t.SimpleNamespace(addListener=lambda n, f, scope=None: listeners.append(f),
                                        removeListener=lambda n, f, scope=None: listeners.remove(f))
_events = _t.ModuleType("gui.shared.events")
_events.GameEvent = _t.SimpleNamespace(SHOW_EXTENDED_INFO="alt")
sys.modules["gui.shared"] = _shared
sys.modules["gui.shared.events"] = _events


class BattlePageMeta(object):
    def as_setComponentsVisibilityS(self, visible, hidden):
        self.calls += 1
        for alias in list(visible) + list(hidden):
            assert alias in self.flash, "Flash: %s can't be null" % alias
        self.flash.update(dict.fromkeys(visible, True))
        self.flash.update(dict.fromkeys(hidden, False))

    def as_getComponentsVisibilityS(self):
        return [a for a, v in self.flash.items() if v]


class SharedPage(BattlePageMeta):
    def __init__(self, aliases=(LOG, "minimap", "damagePanel")):
        self.flash = {}
        self.aliases = aliases
        self.calls = 0
        self.saved = set()

    def _populate(self):
        self.flash = dict.fromkeys(self.aliases, True)
        self.flash["fullStats"] = False

    def _dispose(self):
        self.flash = {}

    def getComponent(self, alias):
        return alias if alias in self.flash else None

    # Tab / Killcam / Ladebildschirm
    def gameHide(self, show=("fullStats",)):
        self.saved = set(self.as_getComponentsVisibilityS()) - set(show)
        self.as_setComponentsVisibilityS(set(show), self.saved)

    def gameRestore(self, hide=("fullStats",)):
        self.as_setComponentsVisibilityS(self.saved, set(hide))
        self.saved = set()


class ClassicPage(SharedPage):
    def _populate(self):
        super(ClassicPage, self)._populate()


_page = _t.ModuleType("gui.Scaleform.daapi.view.battle.shared.page")
_page.SharedPage = SharedPage
sys.modules[_page.__name__] = _page

ns = {"__name__": "kill_log_under_test"}
exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), ns)


def alt(down):
    for f in list(listeners):
        f(_t.SimpleNamespace(ctx={"isDown": down}))


def start(option=True, enabled=True, **kw):
    params.killLogOnAlt.value, params.enabled.value = option, enabled
    p = ClassicPage(**kw)
    p._populate()
    while _callbacks:
        _callbacks.pop(0)()
    return p


origPopulate = SharedPage._populate
ns["init"]()

p = start()
check("Ohne ALT versteckt", p.flash[LOG] is False)
check("Rest der Anzeige bleibt", p.flash["minimap"] and p.flash["damagePanel"])
alt(True)
check("ALT gedrueckt: sichtbar", p.flash[LOG] is True)
alt(False)
check("ALT losgelassen: versteckt", p.flash[LOG] is False)

p.gameHide()
p.gameRestore()
check("Nach Ladebildschirm/Tab ohne ALT: weiter versteckt", p.flash[LOG] is False and p.flash["minimap"])
alt(True)
check("Danach mit ALT: sichtbar", p.flash[LOG] is True)
alt(False)

p.gameHide()
alt(True)
check("ALT waehrend Tab: Log bleibt weg", p.flash[LOG] is False)
p.gameRestore()
check("Tab los, ALT noch gedrueckt: sichtbar", p.flash[LOG] is True)
p.gameHide()
alt(False)
p.gameRestore()
check("ALT waehrend Tab losgelassen: danach versteckt", p.flash[LOG] is False)

# Zwei Umschaltungen ineinander (Killcam, dann Tab)
p.gameHide()
first, p.saved = p.saved, set()
p.gameHide()
p.gameRestore()
check("Verschachtelt: innen vom Spiel versteckt, bleibt weg", p.flash[LOG] is False)
p.saved = first
p.gameRestore()
alt(True)
check("Verschachtelt: am Ende mit ALT sichtbar", p.flash[LOG] is True)
alt(False)

params.killLogOnAlt.value = False
alt(True)
alt(False)
check("Option im Gefecht ausgeschaltet: Log kommt zurueck", p.flash[LOG] is True)
params.killLogOnAlt.value = True

p._dispose()
check("Gefecht zu Ende: Alt-Ereignis abgemeldet", listeners == [])
ns["refresh"]()

p = start()
check("Naechstes Gefecht: wieder versteckt, ein Listener", p.flash[LOG] is False and len(listeners) == 1)
new = start()
p._dispose()
check("Alte Seite geht spaeter zu: neue bleibt aktiv", len(listeners) == 1 and ns["_page"][0] is new)
alt(True)
check("Neue Seite reagiert auf ALT", new.flash[LOG] is True)
new._dispose()

for label, kw in (("Option aus", {"option": False}), ("Mod aus", {"option": True, "enabled": False})):
    p = start(**kw)
    calls = p.calls
    alt(True)
    alt(False)
    check("%s: Log immer sichtbar, nichts gesendet" % label, p.flash[LOG] is True and p.calls == calls)
    p.gameHide()
    check("%s: Tab versteckt normal" % label, p.flash[LOG] is False)
    p.gameRestore()
    check("%s: Tab stellt normal wieder her" % label, p.flash[LOG] is True)
    p._dispose()

p = start(aliases=("minimap",))
alt(True)
alt(False)
p.gameHide()
p.gameRestore()
check("Modus ohne Toetungslog: kein Fehler, nie angesprochen", LOG not in p.flash and p.flash["minimap"])
p._dispose()

ns["fini"]()
check("Patch entfernt", SharedPage._populate is origPopulate)
p = start()
check("Nach dem Entfernen: Original", p.flash[LOG] is True)

print("")
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    sys.exit(1)
print("Alle Tests bestanden.")
