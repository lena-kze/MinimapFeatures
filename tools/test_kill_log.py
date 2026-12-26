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


params = _t.SimpleNamespace(enabled=_Param(True), killLogOnAlt=_Param(True), killLogSquadKills=_Param(False))
_callbacks = []
BigWorld = _t.ModuleType("BigWorld")
BigWorld.callback = lambda delay, fn: _callbacks.append(fn)
sys.modules["BigWorld"] = BigWorld

for name in ("altminimapvehiclenames", "altminimapvehiclenames.settings", "gui", "gui.Scaleform", "gui.Scaleform.daapi",
             "gui.Scaleform.daapi.view", "gui.Scaleform.daapi.view.battle", "gui.Scaleform.daapi.view.battle.shared",
             "gui.Scaleform.daapi.view.battle.shared.messages", "gui.Scaleform.framework",
             "gui.Scaleform.framework.entities"):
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

MATE, OTHER, ME, ENEMY = 11, 12, 1, 20
SHOW = ["as_show%sMessageS" % c for c in ("Yellow", "Red", "Purple", "Green", "Gold", "Self")]


class BattleMessageListMeta(object):
    def as_setupListS(self, data):
        self.shown.append(("setup", data))


def _mkShow(name):
    def show(self, key, text):
        self.shown.append((name, key, text))
    return show


for _n in SHOW:
    setattr(BattleMessageListMeta, _n, _mkShow(_n))


class PlayerMessages(BattleMessageListMeta):
    sessionProvider = _t.SimpleNamespace(getCtx=lambda: _t.SimpleNamespace(isSquadMan=lambda vID: vID in (MATE, ME)))

    def __init__(self):
        self.shown = []

    def _populate(self):
        self.as_setupListS({"lifeTime": 12000})

    def _onShowPlayerMessageByCode(self, code, postfix, targetID, attackerID, equipmentID, ignoreMessages):
        if code == "DEATH_BOOM":
            raise ValueError("Spielfehler")
        if not ignoreMessages:
            self.as_showGreenMessageS(code + "_" + postfix, "%s -> %s" % (attackerID, targetID))


_pm = _t.ModuleType("gui.Scaleform.daapi.view.battle.shared.messages.player_messages")
_pm.PlayerMessages = PlayerMessages
sys.modules[_pm.__name__] = _pm


class BaseDAAPIComponent(object):
    def __init__(self):
        self.flashObject = FlashSquadList()

    def _populate(self):
        pass

    def _dispose(self):
        self.flashObject = None

    def _isDAAPIInited(self):
        return self.flashObject is not None


class FlashSquadList(object):
    def __init__(self):
        self.settings, self.kills, self.shown = None, [], False

    def as_setup(self, settings):
        self.settings = settings

    def as_showKill(self, name, key, text):
        assert name + "S" in SHOW
        self.kills.append((name, key, text))

    def as_setShown(self, shown):
        self.shown = shown


_bdc = _t.ModuleType("gui.Scaleform.framework.entities.BaseDAAPIComponent")
_bdc.BaseDAAPIComponent = BaseDAAPIComponent
sys.modules[_bdc.__name__] = _bdc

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

# --- Kills der Zugmitglieder ohne ALT ----------------------------------------
Component = ns["makeComponentClass"]()


def startSquad(squad=True, option=True):
    params.killLogSquadKills.value = squad
    page = start(option=option)
    panel = PlayerMessages()
    panel._populate()
    comp = Component()
    comp._populate()
    return page, panel, comp, comp.flashObject


page, panel, comp, sq = startSquad()
kill = panel._onShowPlayerMessageByCode
check("Zug-Kills: Liste mit den Einstellungen des Spiels", sq.settings == {"lifeTime": 12000})
check("Zug-Kills: ohne ALT gefilterte Liste statt Original", sq.shown and page.flash[LOG] is False)
kill("DEATH_FROM_SHOT", "ALLY_ENEMY", ENEMY, MATE, 0, False)
check("Kill vom Zugmitglied: Text und Farbe wie im Original",
      sq.kills == [("as_showGreenMessage", "DEATH_FROM_SHOT_ALLY_ENEMY", "11 -> 20")])
kill("DEATH_FROM_SHOT", "ALLY_ENEMY", ENEMY, OTHER, 0, False)
kill("DEATH_FROM_SHOT", "ENEMY_ALLY", MATE, ENEMY, 0, False)
kill("DEATH_FROM_SHOT", "ALLY_ALLY", OTHER, MATE, 0, False)
kill("DEATH_FROM_DROWNING", "ALLY_SUICIDE", MATE, MATE, 0, False)
kill("DEATH_FROM_SHOT", "SELF_ALLY", OTHER, ME, 0, False)
kill("DEATH_FROM_SHOT", "ALLY_ENEMY", ENEMY, MATE, 0, True)
panel.as_showRedMessageS("ALLY_HIT", "x")
check("Andere, Tod/Teamkill/Ertrinken, Treffer: gefiltert", len(sq.kills) == 1)
check("Normale Liste bekommt weiterhin alles", len(panel.shown) == 1 + 6 + 1)
alt(True)
check("ALT: normale Liste, gefilterte weg", page.flash[LOG] is True and sq.shown is False)
kill("DEATH_FROM_RAMMING", "ALLY_ENEMY", ENEMY, MATE, 0, False)
alt(False)
check("ALT los: gefilterte Liste wieder da, Kill bei ALT mitgezaehlt",
      page.flash[LOG] is False and sq.shown and len(sq.kills) == 2)
kill("DEATH_FROM_SHOT", "SELF_ENEMY", ENEMY, ME, 0, False)
check("Eigener Kill steht auch in der gefilterten Liste",
      sq.kills.pop() == ("as_showGreenMessage", "DEATH_FROM_SHOT_SELF_ENEMY", "1 -> 20"))
page.gameHide()
check("Tab: auch die gefilterte Liste weg", sq.shown is False)
page.gameRestore()
check("Tab los: gefilterte Liste wieder da", sq.shown and page.flash[LOG] is False)
try:
    kill("DEATH_BOOM", "ALLY_ENEMY", ENEMY, MATE, 0, False)
    check("Fehler des Spiels wird nicht verschluckt", False)
except ValueError:
    panel.as_showRedMessageS("ALLY_HIT", "x")
    check("Fehler des Spiels: danach wieder normal", len(sq.kills) == 2)
comp._dispose()
kill("DEATH_FROM_SHOT", "ALLY_ENEMY", ENEMY, MATE, 0, False)
page._dispose()
check("Ohne Flash-Komponente: kein Fehler", ns["_component"][0] is None)

for label, kw in (("Zug-Option aus", {"squad": False}), ("Log-Option aus", {"option": False})):
    page, panel, comp, sq = startSquad(**kw)
    panel._onShowPlayerMessageByCode("DEATH_FROM_SHOT", "ALLY_ENEMY", ENEMY, MATE, 0, False)
    panel._onShowPlayerMessageByCode("DEATH_FROM_SHOT", "SELF_ENEMY", ENEMY, ME, 0, False)
    alt(True)
    check("%s: mit ALT ganz normaler Log" % label, page.flash[LOG] is True and not sq.shown)
    alt(False)
    check("%s: ohne ALT Log %s" % (label, "sichtbar" if label.startswith("Log") else "ganz weg"),
          page.flash[LOG] is label.startswith("Log"))
    check("%s: gefilterte Liste bleibt leer und weg" % label,
          sq.settings is None and not sq.kills and not sq.shown and len(panel.shown) == 3)
    comp._dispose()
    page._dispose()

ns["fini"]()
check("Patches der Meldungsliste entfernt",
      not [n for n in SHOW + ["as_setupListS"] if n in PlayerMessages.__dict__]
      and PlayerMessages._onShowPlayerMessageByCode.__name__ == "_onShowPlayerMessageByCode")
check("Patch entfernt", SharedPage._populate is origPopulate)
p = start()
check("Nach dem Entfernen: Original", p.flash[LOG] is True)

print("")
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    sys.exit(1)
print("Alle Tests bestanden.")
