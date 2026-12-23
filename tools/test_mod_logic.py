"""
Belastungstest fuer den AltMinimapVehiclenames-Mod (Python 3, simulierte Umgebung).

Simuliert die relevante ArenaVehiclesPlugin-API und treibt die gepatchten
Methoden aus altminimapvehiclenames/core. Prueft:
  - Default-Modi: Enemy-names (hide-on-alt), Ally (show-on-alt), Zug (default)
  - Konfigurierbare Modi: always / never pro Teamgruppe
  - setVehicleInfo: sofort team-abhaengig
  - handleShowExtendedInfo ruft Original und wendet team-abhaengig an
  - Patch install/remove inkl. name mangling
"""
import sys
import types as _t

_bigworld = _t.ModuleType("BigWorld")
_bigworld.callback = lambda delay, fn: fn()
_bigworld.cancelCallback = lambda callback: None
sys.modules["BigWorld"] = _bigworld

SRC = "modsrc/altminimapvehiclenames/core/__init__.py"
src = open(SRC).read()

# Python2->3 Shim: dict.itervalues()/iteritems() existieren in py3 nicht.
src = src.replace(".itervalues()", ".values()")
src = src.replace(".iteritems()", ".items()")


class _Handlers(object):
    def __init__(self):
        self._handlers = []
    def __iadd__(self, handler):
        self._handlers.append(handler)
        return self
    def __isub__(self, handler):
        self._handlers.remove(handler)
        return self


g_playerEvents = _t.SimpleNamespace(
    onAvatarBecomePlayer=_Handlers(),
    onAvatarBecomeNonPlayer=_Handlers(),
)

# Stub das Modul "PlayerEvents".
_pymod = _t.ModuleType("PlayerEvents")
_pymod.g_playerEvents = g_playerEvents
sys.modules["PlayerEvents"] = _pymod

# --- Stub der Settings-Params (config_param) ---
class _TeamNamesMode(object):
    SHOW_ON_ALT = 'show-on-alt'
    HIDE_ON_ALT = 'hide-on-alt'
    ALWAYS = 'always'
    NEVER = 'never'


class _SquadNameContent(object):
    USERNAME = 'username'
    VEHICLE = 'vehicle'


class _SquadMark(object):
    STAR = 'star'
    NUMBER = 'number'


class _SquadMarkPosition(object):
    AFTER = 'after'
    BEFORE = 'before'
    BOTH = 'both'


class _FakeParam(object):
    def __init__(self, value, disabledValue=None):
        self.value = value
        self.disabledValue = disabledValue if disabledValue is not None else value
    def __call__(self):
        if not g_configParams.enabled.value:
            return self.disabledValue
        return self.value


g_configParams = _t.SimpleNamespace(
    enabled=_FakeParam(True, disabledValue=False),
    enemyNames=_FakeParam(_TeamNamesMode.HIDE_ON_ALT),
    allyNames=_FakeParam(_TeamNamesMode.SHOW_ON_ALT),
    squadNames=_FakeParam(_TeamNamesMode.ALWAYS),
    squadNamesNoAlt=_FakeParam(_SquadNameContent.USERNAME),
    squadNamesAlt=_FakeParam(_SquadNameContent.VEHICLE),
    markEnemySquads=_FakeParam(True),
    minimapSquadMark=_FakeParam("star"),
    minimapSquadPosition=_FakeParam("after"),
    minimapSquadSpace=_FakeParam(False),
    minimapSquadNumberStyle=_FakeParam("mixed"),
    enemySquadStarOnly=_FakeParam(False),
    enemySquadKeepVisibleOnAlt=_FakeParam(False),
    minimapLastAlivePlain=_FakeParam(False, disabledValue=False),
    enemySquadColorsLastAlivePlain=_FakeParam(True),
    enemySquadColorsPanel=_FakeParam(True),
    markerMarkEnemySquads=_FakeParam(True, disabledValue=False),
    markerSquadMark=_FakeParam("number"),
    markerSquadPosition=_FakeParam("after"),
    markerSquadSpace=_FakeParam(False),
    markerSquadNumberStyle=_FakeParam("mixed-normal"),
)
for _n, _rgb in enumerate([(64, 196, 255), (178, 255, 89), (255, 215, 64), (255, 128, 171),
                           (255, 171, 64), (234, 128, 252), (100, 255, 218)], 1):
    setattr(g_configParams, "enemySquadColor%d" % _n, _FakeParam(_rgb))

_stubParams = _t.ModuleType("altminimapvehiclenames.settings.config_param")
_stubParams.g_configParams = g_configParams
_stubParams.TeamNamesMode = _TeamNamesMode
_stubParams.SquadNameContent = _SquadNameContent
_stubParams.SquadMark = _SquadMark
_stubParams.SquadMarkPosition = _SquadMarkPosition
_stubParams.DEFAULT_SQUAD_COLORS = ['#40C4FF', '#B2FF59', '#FFD740', '#FF80AB', '#FFAB40', '#EA80FC', '#64FFDA']
_stubParams.SquadNumberStyle = _t.SimpleNamespace(MIXED="mixed", SMALL="small", NORMAL="normal")
_stubParams.MarkerNumberFormat = _t.SimpleNamespace(MIXED_NORMAL="mixed-normal", MIXED_BRACKETS="mixed-brackets",
                                                    BRACKETS="brackets", MIXED_STAR="mixed-star",
                                                    NORMAL="normal")

# Paquet-Stubs, damit der Core die echte Settings-Datei NICHT laedt.
_pkg = _t.ModuleType("altminimapvehiclenames")
_pkg.__path__ = []
_sys = _t.ModuleType("altminimapvehiclenames.settings")
_sys.__path__ = []
sys.modules["altminimapvehiclenames"] = _pkg
sys.modules["altminimapvehiclenames.settings"] = _sys
sys.modules["altminimapvehiclenames.settings.config_param"] = _stubParams
# Echtes core/squad_colors.py (Zugfarben) als Untermodul laden.
_core = _t.ModuleType("altminimapvehiclenames.core")
_core.__path__ = []
_squadColors = _t.ModuleType("altminimapvehiclenames.core.squad_colors")
_scSrc = "modsrc/altminimapvehiclenames/core/squad_colors.py"
exec(compile(open(_scSrc, encoding="utf-8").read(), _scSrc, "exec"), _squadColors.__dict__)
_core.squad_colors = _squadColors
_pkg.core = _core
sys.modules["altminimapvehiclenames.core"] = _core
sys.modules["altminimapvehiclenames.core.squad_colors"] = _squadColors

ns = {"g_playerEvents": g_playerEvents}
exec(compile(src, SRC, "exec"), ns)


class Entry(object):
    def __init__(self, entry_id, is_enemy, in_aoi=True, was_spotted=False):
        self.id = entry_id
        self._enemy = is_enemy
        self._in_aoi = in_aoi
        self._was_spotted = was_spotted
    def getID(self):
        return self.id
    def isEnemy(self):
        return self._enemy
    def isAlive(self):
        return True
    def isInAoI(self):
        return self._in_aoi
    def wasSpotted(self):
        return self._was_spotted


class FakePlugin(object):
    def __init__(self):
        self._entries = {}
        self.invoked = []
        self.all_invokes = []
        self.active_calls = []
        self.ctrl_calls = []
        self.orig_handle_calls = 0
        self._arenaDP = _t.SimpleNamespace(
            isSquadMan=lambda vehicleID: vehicleID in (5, 6, 7))
        self._parentObj = _t.SimpleNamespace()
        def _as_show(v):
            self.ctrl_calls.append(v)
        self._parentObj.as_showVehiclesNameS = _as_show
    def _invoke(self, entry_id, name, *args):
        # Bildwechsel (Zugfarben) separat, damit Namens-Checks unberuehrt bleiben
        if name == "gotoAndStop":
            self.frames = getattr(self, "frames", {})
            self.frames[entry_id] = args[0]
            return
        self.invoked.append((entry_id, name))
        self.all_invokes.append((entry_id, name, args))
    def _ArenaVehiclesPlugin__setActive(self, entry, active):
        self.active_calls.append((entry.getID(), active))
    def _ArenaVehiclesPlugin__handleShowExtendedInfo(self, event):
        self.orig_handle_calls += 1
    def _getGuiPropsName(self, guiProps):
        return guiProps.name
    def _getDisplayedName(self, vInfo):
        return vInfo.vehicleName
    def setSettings(self):
        self.setSettings_calls = getattr(self, 'setSettings_calls', 0) + 1
    def updateSettings(self, diff):
        self.updateSettings_calls = getattr(self, 'updateSettings_calls', 0) + 1


fails = []


def check(name, cond):
    print("PASS - " + name if cond else "FAIL - " + name)
    if not cond:
        fails.append(name)


def setMinimap(mark, position):
    g_configParams.minimapSquadMark.value = mark
    g_configParams.minimapSquadPosition.value = position


def resetParams():
    g_configParams.enabled.value = True
    g_configParams.enemyNames.value = _TeamNamesMode.HIDE_ON_ALT
    g_configParams.allyNames.value = _TeamNamesMode.SHOW_ON_ALT
    g_configParams.squadNames.value = _TeamNamesMode.ALWAYS
    g_configParams.markEnemySquads.value = True
    setMinimap("star", "after")
    g_configParams.enemySquadStarOnly.value = False
    g_configParams.enemySquadKeepVisibleOnAlt.value = False
    g_configParams.minimapSquadNumberStyle.value = "mixed"
    g_configParams.minimapSquadSpace.value = False


resetParams()
plugin = FakePlugin()
enemy = Entry(1, True)
ally = Entry(2, False)
plugin._entries = {1: enemy, 2: ally}

A = ns["_applyEntryNameVisibility"]
A(plugin, enemy, altPressed=False)
check("Enemy ohne Alt -> showVehicleName", plugin.invoked[-1] == (1, "showVehicleName"))
A(plugin, ally, altPressed=False)
check("Ally ohne Alt -> hideVehicleName", plugin.invoked[-1] == (2, "hideVehicleName"))
A(plugin, ally, altPressed=True)
check("Ally mit Alt -> showVehicleName", plugin.invoked[-1] == (2, "showVehicleName"))
A(plugin, enemy, altPressed=True)
check("Enemy mit Alt -> hideVehicleName", plugin.invoked[-1] == (1, "hideVehicleName"))

plugin.invoked = []
ns["_applyAllNamesVisibility"](plugin, altPressed=False)
names = [m for (_, m) in plugin.invoked]
check("Alle ohne Alt: enemy show / ally hide",
      sorted(names) == ["hideVehicleName", "showVehicleName"])

plugin.invoked = []
ns["_applyAllNamesVisibility"](plugin, altPressed=True)
names = [m for (_, m) in plugin.invoked]
check("Alle mit Alt: enemy hide / ally show",
      sorted(names) == ["hideVehicleName", "showVehicleName"])

# _patched_handleShowExtendedInfo (Alt-up Event)
bp = FakePlugin()
bp._entries = {1: Entry(1, True), 2: Entry(2, False)}
ns["_orig_handleShowExtendedInfo"] = FakePlugin._ArenaVehiclesPlugin__handleShowExtendedInfo
pw = _t.MethodType(ns["_patched_handleShowExtendedInfo"], bp)
pw(_t.SimpleNamespace(ctx={"isDown": False}))
names = [m for (_, m) in bp.invoked[-2:]]
check("handleAltUp: enemy show / ally hide",
      sorted(names) == ["hideVehicleName", "showVehicleName"])
check("handleAltUp: Original aufgerufen", bp.orig_handle_calls == 1)

# _patched_handleShowExtendedInfo (Alt-down Event: Gegner deaktivieren)
bpD = FakePlugin()
bpD._entries = {1: Entry(1, True), 2: Entry(2, False)}
pwD = _t.MethodType(ns["_patched_handleShowExtendedInfo"], bpD)
pwD(_t.SimpleNamespace(ctx={"isDown": True}))
namesD = [m for (_, m) in bpD.invoked[-2:]]
check("handleAltDown: enemy hide / ally show",
      sorted(namesD) == ["hideVehicleName", "showVehicleName"])
# Enemy-names Modus "always": Namen immer, Icons bleiben aktiv
g_configParams.enemyNames.value = _TeamNamesMode.ALWAYS
bpEA3 = FakePlugin()
bpEA3._entries = {1: Entry(1, True)}
A(bpEA3, Entry(1, True), altPressed=True)
check("enemy=always: Name auch mit Alt -> showVehicleName",
      bpEA3.invoked[-1] == (1, "showVehicleName"))

# Enemy-names Modus "never": nie Namen
g_configParams.enemyNames.value = _TeamNamesMode.NEVER
A(bpEA3, Entry(1, True), altPressed=True)
check("enemy=never: mit Alt -> hideVehicleName",
      bpEA3.invoked[-1] == (1, "hideVehicleName"))
A(bpEA3, Entry(1, True), altPressed=False)
check("enemy=never: ohne Alt -> hideVehicleName",
      bpEA3.invoked[-1] == (1, "hideVehicleName"))
bpEA4 = FakePlugin()
bpEA4._entries = {1: Entry(1, True)}
check("enemy=never: kein Enemy-Deaktivieren bei Alt (Vanilla tritt)", bpEA4.active_calls == [])

# Enemy-names Modus "show-on-alt": Name nur bei Alt
g_configParams.enemyNames.value = _TeamNamesMode.SHOW_ON_ALT
A(bpEA3, Entry(1, True), altPressed=False)
check("enemy=show-on-alt: ohne Alt -> hideVehicleName",
      bpEA3.invoked[-1] == (1, "hideVehicleName"))
A(bpEA3, Entry(1, True), altPressed=True)
check("enemy=show-on-alt: mit Alt -> showVehicleName",
      bpEA3.invoked[-1] == (1, "showVehicleName"))

# Ally-names Modus "always"/"never"
g_configParams.enemyNames.value = _TeamNamesMode.HIDE_ON_ALT
g_configParams.allyNames.value = _TeamNamesMode.ALWAYS
A(FakePlugin(), Entry(2, False), altPressed=False)
fpA = FakePlugin()
fpA._entries = {2: Entry(2, False)}
fpA.invoked = []
fpA.all_invokes = []
A(fpA, Entry(2, False), altPressed=False)
check("ally=always: ohne Alt -> showVehicleName", fpA.invoked[-1] == (2, "showVehicleName"))
g_configParams.allyNames.value = _TeamNamesMode.NEVER
fpA2 = FakePlugin()
fpA2._entries = {2: Entry(2, False)}
A(fpA2, Entry(2, False), altPressed=True)
check("ally=never: mit Alt -> hideVehicleName", fpA2.invoked[-1] == (2, "hideVehicleName"))
g_configParams.allyNames.value = _TeamNamesMode.HIDE_ON_ALT
fpA3 = FakePlugin()
fpA3._entries = {2: Entry(2, False)}
A(fpA3, Entry(2, False), altPressed=False)
check("ally=hide-on-alt: ohne Alt -> showVehicleName", fpA3.invoked[-1] == (2, "showVehicleName"))
A(fpA3, Entry(2, False), altPressed=True)
check("ally=hide-on-alt: mit Alt -> hideVehicleName", fpA3.invoked[-1] == (2, "hideVehicleName"))

# _patched_setVehicleInfo
g_configParams.allyNames.value = _TeamNamesMode.SHOW_ON_ALT
bp3 = FakePlugin()
e = Entry(3, True)
ns["_orig_setVehicleInfo"] = (
    lambda self, vehicleID, entry, vInfo, guiProps, isSpotted=False: None)
ns["_altDown"] = False
sw = _t.MethodType(ns["_patched_setVehicleInfo"], bp3)
vE = _t.SimpleNamespace(
    isSquadMan=lambda: False, vehicleType=_t.SimpleNamespace(classTag='HT-1'),
    player=_t.SimpleNamespace(name='EnemyKiller'), vehicleName='Maus')
sw(3, e, vE, _t.SimpleNamespace(isFriend=False, name='enemy'))
check("setVehicleInfo Enemy -> showVehicleName", bp3.invoked[-1] == (3, "showVehicleName"))
e4 = Entry(4, False)
bp3.invoked = []
vA = _t.SimpleNamespace(
    isSquadMan=lambda: False, vehicleType=_t.SimpleNamespace(classTag='MT-1'),
    player=_t.SimpleNamespace(name='AllyBuddy'), vehicleName='Leopard')
sw(4, e4, vA, _t.SimpleNamespace(isFriend=True, name='ally'))
check("setVehicleInfo Ally -> hideVehicleName", bp3.invoked[-1] == (4, "hideVehicleName"))

# Andere verbuendete Zuege sind keine eigenen Zugmitglieder. Die
# squad-names-Einstellungen duerfen weder ihren Namen ueberschreiben noch
# ihren Sichtbarkeitsmodus steuern.
g_configParams.squadNames.value = _TeamNamesMode.NEVER
bpForeign = FakePlugin()
bpForeign._entries = {10: Entry(10, False)}
swForeign = _t.MethodType(ns["_patched_setVehicleInfo"], bpForeign)
vForeign = _t.SimpleNamespace(
    isSquadMan=lambda: True, vehicleType=_t.SimpleNamespace(classTag='MT-2'),
    player=_t.SimpleNamespace(name='OtherAllyPlayer'), vehicleName='OtherAllyTank',
    squadIndex=1)
swForeign(10, Entry(10, False), vForeign, _t.SimpleNamespace(isFriend=True, name='ally'))
foreignInfo = ns["_vehInfo"][10]
foreignNames = [a for (i, n, a) in bpForeign.all_invokes if n == "setVehicleInfo"]
check("Fremder verbuendeter Zug: kein eigener Name", not foreignNames)
check("Fremder verbuendeter Zug: isOwnSquad=False", not foreignInfo['isOwnSquad'])
ns["_applyAllNamesVisibility"](bpForeign, True)
check("Fremder verbuendeter Zug: ally-Modus statt squad-Modus",
      bpForeign.invoked[-1] == (10, "showVehicleName"))
g_configParams.squadNames.value = _TeamNamesMode.ALWAYS
ns["_vehInfo"].pop(10, None)

# ---------------- ZUGMITGLIEDER (Squad) ----------------
sq_veh = ns["_vehInfo"]
sq_veh.clear()
sq_veh[5] = {'isSquad': True, 'classTag': 'MT-XX', 'guiPropsName': 'squad',
             'isEnemy': False, 'isOwnSquad': True, 'isForeignSquad': False,
             'playerName': 'Lena_Kze', 'vehicleName': 'Tank-X'}

plugin5 = FakePlugin()
plugin5._entries = {5: Entry(5, False)}

ns["_applyAllNamesVisibility"](plugin5, False)
check("Zug ohne Alt: sichtbar", plugin5.invoked[-1] == (5, "showVehicleName"))

plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, False)
inv = [a for (i, n, a) in plugin5.all_invokes if n == "setVehicleInfo"][-1]
check("Zug ohne Alt: Name=Spielername", inv[2] == "Lena_Kze")
check("Zug ohne Alt: danach sichtbar", plugin5.invoked[-1] == (5, "showVehicleName"))

plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, True)
inv = [a for (i, n, a) in plugin5.all_invokes if n == "setVehicleInfo"][-1]
check("Zug mit Alt: Name=Fahrzeugname", inv[2] == "Tank-X")
check("Zug mit Alt: weiterhin sichtbar", plugin5.invoked[-1] == (5, "showVehicleName"))

# Fremder Zug: nur gegnerische Fahrzeugbezeichnung mit Stern, niemals Username.
enemySquadInfo = {'isSquad': True, 'isEnemy': True, 'isOwnSquad': False,
                  'isForeignSquad': True, 'classTag': 'HT-XX',
                  'guiPropsName': 'enemy-squad', 'playerName': 'EnemyPlayer',
                  'vehicleName': 'EnemyTank', 'squadIndex': 2}
ns["_vehInfo"][8] = enemySquadInfo
enemySquadPlugin = FakePlugin()
enemySquadPlugin._entries = {8: Entry(8, True)}
ns["_applySquadNames"] (enemySquadPlugin, False)
enemyNames = [a for (i, n, a) in enemySquadPlugin.all_invokes if n == "setVehicleInfo"]
check("Gegnerischer Zug: Fahrzeugname mit Stern", enemyNames[-1][2] == "EnemyTank*")
check("Gegnerischer Zug: kein Username", enemyNames[-1][2] != "EnemyPlayer")
for position, expected in (("before", '*EnemyTank'),
                           ("both", '*EnemyTank*'),
                           ("after", 'EnemyTank*')):
    setMinimap("star", position)
    enemySquadPlugin.invoked = []
    enemySquadPlugin.all_invokes = []
    ns["_applySquadNames"](enemySquadPlugin, True)
    inv = [a for (i, n, a) in enemySquadPlugin.all_invokes if n == "setVehicleInfo"][-1]
    check("Gegnerischer Zug Sternposition %s" % position, inv[2] == expected)
setMinimap("star", "after")

for position, expected in (("before", u'\u00b2EnemyTank'),
                           ("both", u'\u00b2EnemyTank\u00b2'),
                           ("after", u'EnemyTank\u00b2')):
    setMinimap("number", position)
    enemySquadPlugin.invoked = []
    enemySquadPlugin.all_invokes = []
    ns["_applySquadNames"](enemySquadPlugin, True)
    inv = [a for (i, n, a) in enemySquadPlugin.all_invokes if n == "setVehicleInfo"][-1]
    check("Gegnerischer Zug Zugnummerposition %s" % position, inv[2] == expected)
setMinimap("star", "after")

# Stern-Fallback: bei ausgeblendeter Bezeichnung einzelnes Sternchen
g_configParams.enemySquadStarOnly.value = True
g_configParams.enemyNames.value = _TeamNamesMode.SHOW_ON_ALT
starOnlyPlugin = FakePlugin()
starOnlyPlugin._entries = {8: Entry(8, True)}
ns["_applySquadNames"](starOnlyPlugin, False)
starInv = [a for (i, n, a) in starOnlyPlugin.all_invokes if n == "setVehicleInfo"][-1]
check("Stern-Fallback: Name ist nur '*'", starInv[2] == "*")
check("Stern-Fallback: trotz show-on-alt ohne Alt sichtbar",
      starOnlyPlugin.invoked[-1] == (8, "showVehicleName"))
# Auch der ausgewaehlte Zugnummern-Marker wird allein angezeigt.
setMinimap("number", "before")
numberFallbackPlugin = FakePlugin()
numberFallbackPlugin._entries = {8: Entry(8, True)}
ns["_applySquadNames"](numberFallbackPlugin, False)
numberFallbackInv = [a for (i, n, a) in numberFallbackPlugin.all_invokes
                      if n == "setVehicleInfo"][-1]
check("Stern-Fallback mit Zugnummer: hochgestellte Nummer allein",
      numberFallbackInv[2] == u'\u00b2')
setMinimap("star", "after")
# Bezeichnung sichtbar -> normale Markierung, kein einzelnes Sternchen
starVisiblePlugin = FakePlugin()
starVisiblePlugin._entries = {8: Entry(8, True)}
ns["_applySquadNames"](starVisiblePlugin, True)
starVisInv = [a for (i, n, a) in starVisiblePlugin.all_invokes if n == "setVehicleInfo"][-1]
check("Bezeichnung sichtbar: normale Markierung (Stern+Name)",
      starVisInv[2] == "EnemyTank*")
g_configParams.enemySquadStarOnly.value = False
starOffPlugin = FakePlugin()
starOffPlugin._entries = {8: Entry(8, True)}
ns["_applySquadNames"](starOffPlugin, False)
starOffInv = [a for (i, n, a) in starOffPlugin.all_invokes if n == "setVehicleInfo"][-1]
check("Stern-Fallback aus: Markierung bleibt (Stern+Name)",
      starOffInv[2] == "EnemyTank*")
check("Stern-Fallback aus: bei ausgeblendeter Bezeichnung versteckt",
      starOffPlugin.invoked[-1] == (8, "hideVehicleName"))
# Ohne Markierung wird auch mit Fallback kein Stern gezeigt
g_configParams.markEnemySquads.value = False
g_configParams.enemySquadStarOnly.value = True
starNoMarkPlugin = FakePlugin()
starNoMarkPlugin._entries = {8: Entry(8, True)}
ns["_applySquadNames"](starNoMarkPlugin, False)
check("Ohne Markierung: kein eigener Markierungsname",
      not [a for (i, n, a) in starNoMarkPlugin.all_invokes if n == "setVehicleInfo"])
ns["_applyAllNamesVisibility"](starNoMarkPlugin, False)
check("Ohne Markierung: ausgeblendete Bezeichnung bleibt versteckt",
      starNoMarkPlugin.invoked[-1] == (8, "hideVehicleName"))
g_configParams.markEnemySquads.value = True
g_configParams.enemySquadStarOnly.value = False
g_configParams.enemyNames.value = _TeamNamesMode.HIDE_ON_ALT

# Modus "never": auch mit Fallback bleiben Sternchen ausgeblendet
g_configParams.enemySquadStarOnly.value = True
g_configParams.enemyNames.value = _TeamNamesMode.NEVER
neverPlugin = FakePlugin()
neverPlugin._entries = {8: Entry(8, True)}
ns["_applySquadNames"](neverPlugin, False)
check("Modus never: Sternchen bleiben versteckt",
      neverPlugin.invoked[-1] == (8, "hideVehicleName"))

# Modus "always": Bezeichnung normal (Stern+Name), nie einzelnes Sternchen
g_configParams.enemyNames.value = _TeamNamesMode.ALWAYS
alwaysPlugin = FakePlugin()
alwaysPlugin._entries = {8: Entry(8, True)}
ns["_applySquadNames"](alwaysPlugin, False)
alwaysInv = [a for (i, n, a) in alwaysPlugin.all_invokes if n == "setVehicleInfo"][-1]
check("Modus always: normale Markierung (Stern+Name)",
      alwaysInv[2] == "EnemyTank*")
check("Modus always: sichtbar", alwaysPlugin.invoked[-1] == (8, "showVehicleName"))
g_configParams.enemySquadStarOnly.value = False
g_configParams.enemyNames.value = _TeamNamesMode.HIDE_ON_ALT

# _patched_setVehicleInfo: gegnerischer Zug erscheint neu (show-on-alt, ohne Alt)
g_configParams.enemySquadStarOnly.value = True
g_configParams.enemyNames.value = _TeamNamesMode.SHOW_ON_ALT
setMinimap("number", "before")
bpSqF = FakePlugin()
eF = Entry(8, True)
vF = _t.SimpleNamespace(
    isSquadMan=lambda: True, vehicleType=_t.SimpleNamespace(classTag='HT-XX'),
    player=_t.SimpleNamespace(name='EnemyPlayer'), vehicleName='EnemyTank',
    squadIndex=2)
swF = _t.MethodType(ns["_patched_setVehicleInfo"], bpSqF)
ns["_altDown"] = False
swF(8, eF, vF, _t.SimpleNamespace(isFriend=False, name='enemy'))
invF = [a for (i, n, a) in bpSqF.all_invokes if n == "setVehicleInfo"][-1]
check("setVehicleInfo gegn. Zug: Nummern-Fallback hochgestellt",
      invF[2] == u'\u00b2')
check("setVehicleInfo gegn. Zug: sichtbar",
      (8, "showVehicleName") in bpSqF.invoked)
g_configParams.enemySquadStarOnly.value = False
g_configParams.enemyNames.value = _TeamNamesMode.HIDE_ON_ALT
setMinimap("star", "after")
ns["_vehInfo"].pop(8, None)

# Squad-names Modus "always" (Standard): ohne Alt Spielername, mit Alt Fahrzeugname
plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, False)
inv = [a for (i, n, a) in plugin5.all_invokes if n == "setVehicleInfo"][-1]
check("Zug=always ohne Alt: Name=Spielername", inv[2] == "Lena_Kze")
plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, True)
inv = [a for (i, n, a) in plugin5.all_invokes if n == "setVehicleInfo"][-1]
check("Zug=always mit Alt: Name=Fahrzeugname", inv[2] == "Tank-X")

# Squad-names Modus "show-on-alt": Name nur bei Alt (Fahrzeugname)
g_configParams.squadNames.value = _TeamNamesMode.SHOW_ON_ALT
plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, False)
check("Zug=show-on-alt ohne Alt: hideVehicleName",
      plugin5.invoked[-1] == (5, "hideVehicleName"))
plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, True)
inv = [a for (i, n, a) in plugin5.all_invokes if n == "setVehicleInfo"][-1]
check("Zug=show-on-alt mit Alt: Name=Fahrzeugname", inv[2] == "Tank-X")

# Squad-names Modus "hide-on-alt": ohne Alt Spielername, mit Alt ausgeblendet
g_configParams.squadNames.value = _TeamNamesMode.HIDE_ON_ALT
plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, False)
inv = [a for (i, n, a) in plugin5.all_invokes if n == "setVehicleInfo"][-1]
check("Zug=hide-on-alt ohne Alt: Name=Spielername", inv[2] == "Lena_Kze")
plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, True)
check("Zug=hide-on-alt mit Alt: hideVehicleName",
      plugin5.invoked[-1] == (5, "hideVehicleName"))

# Squad-names Modus "never": versteckt
g_configParams.squadNames.value = _TeamNamesMode.NEVER
plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, True)
check("Zug=never: hideVehicleName", plugin5.invoked[-1] == (5, "hideVehicleName"))
check("Zug=never: kein setVehicleInfo",
      not [a for (i, n, a) in plugin5.all_invokes if n == "setVehicleInfo"])
g_configParams.squadNames.value = _TeamNamesMode.ALWAYS

# Individueller Namens-INHALT: ohne Alt Fahrzeugbezeichnung
g_configParams.squadNamesNoAlt.value = _SquadNameContent.VEHICLE
plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, False)
inv = [a for (i, n, a) in plugin5.all_invokes if n == "setVehicleInfo"][-1]
check("Zug noAlt=vehicle ohne Alt: Name=Fahrzeugbezeichnung", inv[2] == "Tank-X")
g_configParams.squadNamesNoAlt.value = _SquadNameContent.USERNAME

# Individueller Namens-INHALT: mit Alt Username
g_configParams.squadNamesAlt.value = _SquadNameContent.USERNAME
plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, True)
inv = [a for (i, n, a) in plugin5.all_invokes if n == "setVehicleInfo"][-1]
check("Zug alt=username mit Alt: Name=Spielername", inv[2] == "Lena_Kze")
g_configParams.squadNamesAlt.value = _SquadNameContent.VEHICLE

# Beispielkombination: hide-on-alt + noAlt=vehicle -> ohne Alt Fahrzeugname
g_configParams.squadNames.value = _TeamNamesMode.HIDE_ON_ALT
g_configParams.squadNamesNoAlt.value = _SquadNameContent.VEHICLE
plugin5.invoked = []
plugin5.all_invokes = []
ns["_applySquadNames"](plugin5, False)
inv = [a for (i, n, a) in plugin5.all_invokes if n == "setVehicleInfo"][-1]
check("hide-on-alt + noAlt=vehicle: Name=Fahrzeugname", inv[2] == "Tank-X")
g_configParams.squadNames.value = _TeamNamesMode.ALWAYS
g_configParams.squadNamesNoAlt.value = _SquadNameContent.USERNAME

# normaler Ally im selben Durchlauf bleibt ohne Alt versteckt
bpMix = FakePlugin()
bpMix._entries = {2: Entry(2, False), 5: Entry(5, False)}
ns["_applyAllNamesVisibility"](bpMix, False)
names = sorted(m for (_, m) in bpMix.invoked)
check("Ohne Alt gemischt: Ally hide / Zug show",
      names == ["hideVehicleName", "showVehicleName"])

# Zug erscheint NEU OHNE Alt -> sofort Spielername
bp6 = FakePlugin()
e6 = Entry(6, False)
vSq = _t.SimpleNamespace(
    isSquadMan=lambda: True, vehicleType=_t.SimpleNamespace(classTag='LT-9'),
    player=_t.SimpleNamespace(name='Lena_Kze'), vehicleName='Scout')
sw = _t.MethodType(ns["_patched_setVehicleInfo"], bp6)
ns["_altDown"] = False
sw(6, e6, vSq, _t.SimpleNamespace(isFriend=True, name='squad'))
inv = [a for (i, n, a) in bp6.all_invokes if n == "setVehicleInfo"][-1]
check("Neuer Zug ohne Alt: sofort Spielername", inv[2] == "Lena_Kze")
check("Neuer Zug ohne Alt: sichtbar", (6, "showVehicleName") in bp6.invoked)

# Zug erscheint NEU MIT Alt -> Fahrzeugname (kein Extra-Setze mit Spielername)
bp7 = FakePlugin()
e7 = Entry(7, False)
ns["_altDown"] = True
sw = _t.MethodType(ns["_patched_setVehicleInfo"], bp7)
sw(7, e7, vSq, _t.SimpleNamespace(isFriend=True, name='squad'))
overrides = [n for (_, n, a) in bp7.all_invokes
             if n == "setVehicleInfo" and a[2] == "Lena_Kze"]
check("Neuer Zug mit Alt: kein Spielername-Ueberschreiben", not overrides)

# _patched_setActive (Staging/Reaktivierung -> Einzel-Regel NACH Original)
ns["_altDown"] = False
bpA = FakePlugin()
bpA._entries = {2: Entry(2, False)}
ns["_orig_setActive"] = FakePlugin._ArenaVehiclesPlugin__setActive
sa = _t.MethodType(ns["_patched_setActive"], bpA)
sa(Entry(2, False), True)
check("setActive Ally: zuletzt hideVehicleName",
      bpA.invoked[-1] == (2, "hideVehicleName"))
bpA2 = FakePlugin()
bpA2._entries = {1: Entry(1, True)}
sa2 = _t.MethodType(ns["_patched_setActive"], bpA2)
sa2(Entry(1, True), True)
check("setActive Enemy: zuletzt showVehicleName",
      bpA2.invoked[-1] == (1, "showVehicleName"))

# _patched_setActive waehrend drueckender Alt: neu erscheinender Gegner
# bleibt aktiv; nur die Bezeichnung folgt der Einstellung.
ns["_altDown"] = True
bpA3 = FakePlugin()
bpA3._entries = {9: Entry(9, True)}
sa3 = _t.MethodType(ns["_patched_setActive"], bpA3)
sa3(Entry(9, True), True)
check("setActive Enemy bei Alt: bleibt aktiv",
      bpA3.active_calls == [(9, True)])
ns["_altDown"] = False

# enemy=always: kein sofortiges Deaktivieren neuer Gegner bei Alt
g_configParams.enemyNames.value = _TeamNamesMode.ALWAYS
bpA4 = FakePlugin()
bpA4._entries = {9: Entry(9, True)}
sa4 = _t.MethodType(ns["_patched_setActive"], bpA4)
ns["_altDown"] = True
sa4(Entry(9, True), True)
check("enemy=always: setActive Enemy bei Alt NICHT deaktiviert",
      bpA4.active_calls == [(9, True)])
ns["_altDown"] = False
g_configParams.enemyNames.value = _TeamNamesMode.HIDE_ON_ALT

# _patched_setSettings / _patched_updateSettings
bpS = FakePlugin()
bpS._entries = {1: Entry(1, True), 2: Entry(2, False)}
ns["_orig_setSettings"] = FakePlugin.setSettings
ss = _t.MethodType(ns["_patched_setSettings"], bpS)
ss()
check("setSettings: Original aufgerufen", bpS.setSettings_calls == 1)
check("setSettings: globaler Toggle False", bpS.ctrl_calls[-1] is False)
names = [m for (_, m) in bpS.invoked[-2:]]
check("setSettings: Ally hide / Enemy show",
      sorted(names) == ["hideVehicleName", "showVehicleName"])
bpU = FakePlugin()
bpU._entries = {1: Entry(1, True), 2: Entry(2, False)}
ns["_orig_updateSettings"] = FakePlugin.updateSettings
su = _t.MethodType(ns["_patched_updateSettings"], bpU)
su(_t.SimpleNamespace())
check("updateSettings: Original aufgerufen", bpU.updateSettings_calls == 1)
check("updateSettings: globaler Toggle False", bpU.ctrl_calls[-1] is False)

# ---------------- PATCH INSTALL/REMOVE (Mangling-Falle) ----------------
class FakeAVP(object):
    _setVehicleInfo = 'ORIG_SET'
    _ArenaVehiclesPlugin__handleShowExtendedInfo = 'ORIG_HANDLE'
    _ArenaVehiclesPlugin__setActive = 'ORIG_ACTIVE'
    setSettings = 'ORIG_SETTINGS'
    updateSettings = 'ORIG_UPDATES'
    invalidateVehicleStatus = 'ORIG_STATUS'
    updateVehiclesInfo = 'ORIG_VINFO'
    addVehicleInfo = 'ORIG_ADD'

ns["_PATCHED"] = False
ns["_importPlugin"] = lambda force=False: FakeAVP
ns["_applyPatch"]()
check("Patch: _setVehicleInfo ersetzt",
      FakeAVP._setVehicleInfo != 'ORIG_SET')
check("Patch: __handleShowExtendedInfo ersetzt",
      FakeAVP._ArenaVehiclesPlugin__handleShowExtendedInfo != 'ORIG_HANDLE')
check("Patch: __setActive ersetzt",
      FakeAVP._ArenaVehiclesPlugin__setActive != 'ORIG_ACTIVE')
check("Patch: setSettings ersetzt", FakeAVP.setSettings != 'ORIG_SETTINGS')
check("Patch: updateSettings ersetzt", FakeAVP.updateSettings != 'ORIG_UPDATES')
check("Patch: Zug-Methoden ersetzt", FakeAVP.invalidateVehicleStatus != 'ORIG_STATUS'
      and FakeAVP.updateVehiclesInfo != 'ORIG_VINFO' and FakeAVP.addVehicleInfo != 'ORIG_ADD')
ns["_removePatch"]()
check("Patch entfernt: Zug-Methoden zurueck",
      (FakeAVP.invalidateVehicleStatus, FakeAVP.updateVehiclesInfo, FakeAVP.addVehicleInfo)
      == ('ORIG_STATUS', 'ORIG_VINFO', 'ORIG_ADD'))
check("Patch entfernt: _setVehicleInfo zurueck", FakeAVP._setVehicleInfo == 'ORIG_SET')
check("Patch entfernt: __handleShowExtendedInfo zurueck",
      FakeAVP._ArenaVehiclesPlugin__handleShowExtendedInfo == 'ORIG_HANDLE')
check("Patch entfernt: __setActive zurueck",
      FakeAVP._ArenaVehiclesPlugin__setActive == 'ORIG_ACTIVE')
check("Patch entfernt: setSettings zurueck", FakeAVP.setSettings == 'ORIG_SETTINGS')
check("Patch entfernt: updateSettings zurueck",
      FakeAVP.updateSettings == 'ORIG_UPDATES')

# enabled=false -> kein Patch
ns["_PATCHED"] = False
g_configParams.enabled.value = False
ns["_applyPatch"]()
check("enabled=false: kein Patch installiert",
      FakeAVP._setVehicleInfo == 'ORIG_SET')
resetParams()

# ---------------- KAMPFENDE: PATCH BLEIBT, ZUSTAND WIRD ZURUECKGESETZT ----------------
# Regression: Wurde der Patch beim Kampfende entfernt, meldete
# ArenaVehiclesPlugin.stop() einen anderen Listener ab als registriert; alte
# Minimaps blieben am ALT-Event haengen und warfen bei jedem ALT Fehler.
ns["_PATCHED"] = False
ns["_applyPatch"]()
patchedHandle = FakeAVP._ArenaVehiclesPlugin__handleShowExtendedInfo
ns["_altDown"] = True
ns["_vehInfo"][77] = {"isSquad": False}
ns["_onBattleExit"]()
check("Kampfende: Patch bleibt installiert",
      FakeAVP._ArenaVehiclesPlugin__handleShowExtendedInfo is patchedHandle and ns["_PATCHED"])
check("Kampfende: Zustand zurueckgesetzt", ns["_altDown"] is False and 77 not in ns["_vehInfo"])
ns["_onBattleEnter"]()
check("Naechster Kampfstart: derselbe Patch (kein Doppel-Patch)",
      FakeAVP._ArenaVehiclesPlugin__handleShowExtendedInfo is patchedHandle)
ns["_removePatch"]()

# Veraltete Plugin-Instanz (_parentObj None) darf keinen Fehler werfen.
_staleCalls = []
ns["_orig_handleShowExtendedInfo"] = lambda self, event: _staleCalls.append(event)
stale = FakePlugin()
stale._parentObj = None
ns["_patched_handleShowExtendedInfo"](stale, _t.SimpleNamespace(ctx={"isDown": True}))
check("Veraltete Minimap: Original wird nicht aufgerufen, kein Fehler", _staleCalls == [])

# ---------------- INITIAL-RESET + REVEAL-SCHUTZ ----------------
bpR = FakePlugin()
bpR._entries = {1: Entry(1, True), 2: Entry(2, False)}
ns["_vehInfo"][9] = {'isSquad': True, 'classTag': 'MT', 'guiPropsName': 'squad',
                     'playerName': 'X', 'vehicleName': 'Y'}
ns["_altDown"] = True
ns["_resetDone"] = False
ns["_ensureInitialReset"](bpR)
check("Reset: globaler Namen-Toggle False", bpR.ctrl_calls == [False])
check("Reset: _altDown geleert", ns["_altDown"] is False)
check("Reset: _vehInfo geleert", 9 not in ns["_vehInfo"])
ns["_ensureInitialReset"](bpR)
check("Reset: laeuft nur einmal", bpR.ctrl_calls == [False])


# ---------------------------------------------------------------------------
# Zugfarben (Spielerliste) und kleine Ziffern ab 4
# ---------------------------------------------------------------------------
ns["_orig_setVehicleInfo"] = lambda self, *a: None
_sc = sys.modules["altminimapvehiclenames.core.squad_colors"]
check("Minimap-Faerbung entfernt", not hasattr(_sc, "applyLabelColor") and "squad_colors" not in ns)
class _FakeArenaDP(object):
    def __init__(self, infos):
        self.infos = infos
    def getVehiclesInfoIterator(self):
        return iter(self.infos)
    def isEnemyTeam(self, team):
        return team == 2
def _pinfo(vid, team, squad, idx, alive=True):
    return _t.SimpleNamespace(vehicleID=vid, team=team, squadIndex=idx, isSquadMan=lambda: squad,
                              isAlive=lambda: alive)
BLUE, GREEN, YELLOW = 0x40C4FF, 0xB2FF59, 0xFFD740
check("Farbreihenfolge: 1 Blau, 2 Gruen, 3 Gelb",
      [_sc.colorFor(i) for i in (1, 2, 3)] == ["#40C4FF", "#B2FF59", "#FFD740"])
_infos = [_pinfo(1, 2, True, 1), _pinfo(2, 2, True, 1), _pinfo(3, 2, True, 3), _pinfo(4, 2, True, 3),
          _pinfo(6, 2, False, 0), _pinfo(7, 1, True, 1), _pinfo(8, 1, True, 1),
          _pinfo(9, 2, True, 8), _pinfo(10, 2, True, 8)]
pc = _sc.panelColors(_FakeArenaDP(_infos))
check("Spielerliste: nur gegnerische Zuege, Zug 8 wieder Farbe 1",
      pc == {"1": BLUE, "2": BLUE, "3": YELLOW, "4": YELLOW, "9": BLUE, "10": BLUE})
_lastAlive = [_pinfo(1, 2, True, 1), _pinfo(2, 2, True, 1, alive=False), _pinfo(3, 2, True, 2),
              _pinfo(4, 2, True, 2), _pinfo(5, 2, True, 2, alive=False), _pinfo(11, 2, True, 3)]
pc = _sc.panelColors(_FakeArenaDP(_lastAlive))
check("Letzter Ueberlebender: Zug 1 ganz normal (auch der Tote)", "1" not in pc and "2" not in pc)
check("Letzter Ueberlebender: Zug 2 mit 2 Lebenden bleibt farbig (Toter egal, Flash zeigt ihn normal)",
      pc.get("3") == GREEN and pc.get("4") == GREEN)
check("Letzter Ueberlebender: Einzelner ohne Partner im Spiel normal", "11" not in pc)
g_configParams.enemySquadColorsLastAlivePlain.value = False
pc = _sc.panelColors(_FakeArenaDP(_lastAlive))
check("Option aus: letzter Ueberlebender behaelt Zugfarbe", pc.get("1") == BLUE and pc.get("11") == YELLOW)
g_configParams.enemySquadColorsLastAlivePlain.value = True
g_configParams.enemySquadColorsPanel.value = False
check("Spielerliste aus -> keine Farben", _sc.panelColors(_FakeArenaDP(_infos)) == {})
g_configParams.enemySquadColorsPanel.value = True
g_configParams.enemySquadColor1.value = (255, 0, 0)
check("Eigene Farbe Zug 1 in der Spielerliste",
      _sc.panelColors(_FakeArenaDP([_pinfo(1, 2, True, 8), _pinfo(2, 2, True, 8)])) == {"1": 0xFF0000, "2": 0xFF0000})
g_configParams.enemySquadColor1.value = (64, 196, 255)
check("Zugfarben: 7 Farben", len(_sc.SQUAD_COLORS) == 7)

# ---------------------------------------------------------------------------
# Zugnummer in den Overhead-Markern
# ---------------------------------------------------------------------------
ml = ns["markerLabel"]
P = g_configParams
P.markerSquadMark.value = "number"
P.markerSquadPosition.value = "after"
P.markerSquadNumberStyle.value = "mixed-normal"
check("Marker: Zug 2 hinten hochgestellt", ml(u"T-34", 2) == u"T-34\u00b2")
check("Marker: Zug 12 hochgestellt", ml(u"T-34", 12) == u"T-34\u00b9\u00b2")
check("Marker: Zug 5 normal mit Pflicht-Leerzeichen", ml(u"T-34", 5) == u"T-34 5")
check("Marker: Zug 10 (0 nicht hoch) normal", ml(u"T-34", 10) == u"T-34 10")
P.markerSquadSpace.value = True
check("Marker: Leerzeichen-Option", ml(u"T-34", 2) == u"T-34 \u00b2")
P.markerSquadSpace.value = False
P.markerSquadNumberStyle.value = "mixed-brackets"
check("Marker: ab 4 in [ ]", ml(u"T-34", 5) == u"T-34[5]" and ml(u"T-34", 3) == u"T-34\u00b3")
P.markerSquadNumberStyle.value = "brackets"
check("Marker: alle in [ ]", ml(u"T-34", 2) == u"T-34[2]")
P.markerSquadNumberStyle.value = "normal"
check("Marker: alle normal gross mit Pflicht-Leerzeichen", ml(u"T-34", 2) == u"T-34 2" and ml(u"T-34", 5) == u"T-34 5")
P.markerSquadPosition.value = "both"
check("Marker: normal gross beidseitig", ml(u"T-34", 2) == u"2 T-34 2")
P.markerSquadPosition.value = "after"
P.markerSquadNumberStyle.value = "mixed-star"
check("Marker: ab 4 Stern", ml(u"T-34", 5) == u"T-34*" and ml(u"T-34", 1) == u"T-34\u00b9")
P.markerSquadSpace.value = True
check("Marker: Stern ersetzt die Ziffer, Leerzeichen wie bei der Hochzahl",
      ml(u"T-34", 5) == u"T-34 *" and ml(u"T-34", 2) == u"T-34 \u00b2")
P.markerSquadPosition.value = "before"
check("Marker: Stern vorne mit Leerzeichen", ml(u"T-34", 5) == u"* T-34" and ml(u"T-34", 2) == u"\u00b2 T-34")
P.markerSquadPosition.value = "both"
check("Marker: Stern beidseitig mit Leerzeichen", ml(u"T-34", 5) == u"* T-34 *")
P.markerSquadSpace.value = False
P.markerSquadNumberStyle.value = "mixed-normal"
P.markerSquadPosition.value = "before"
check("Marker: Nummer vorne", ml(u"T-34", 2) == u"\u00b2T-34" and ml(u"T-34", 6) == u"6 T-34")
P.markerSquadPosition.value = "both"
check("Marker: Nummer beidseitig", ml(u"T-34", 2) == u"\u00b2T-34\u00b2")
P.markerSquadMark.value = "star"
P.markerSquadPosition.value = "after"
check("Marker: Art Sternchen -> Stern statt Zahl", ml(u"T-34", 2) == u"T-34*")
P.markerSquadPosition.value = "both"
check("Marker: Stern beidseitig", ml(u"T-34", 2) == u"*T-34*")
P.markerSquadSpace.value = True
check("Marker: Sternchen mit Leerzeichen", ml(u"T-34", 2) == u"* T-34 *")
P.markerSquadSpace.value = False
P.markerSquadPosition.value = "after"
check("Marker: ungueltige Zugnummer -> Stern", ml(u"T-34", 0) == u"T-34*")
# Getrennt: Minimap-Einstellungen aendern den Marker nicht und umgekehrt.
P.markerSquadMark.value = "number"
setMinimap("star", "before")
P.minimapSquadSpace.value = True
P.minimapSquadNumberStyle.value = "normal"
check("Marker unabhaengig von der Minimap", ml(u"T-34", 2) == u"T-34\u00b2")
P.minimapSquadSpace.value = False
P.minimapSquadNumberStyle.value = "mixed"
setMinimap("star", "after")
P.markerSquadPosition.value = "both"
P.markerSquadSpace.value = True
check("Minimap unabhaengig vom Marker (Stern hinten)",
      ns["_squadDisplayedName"]({"isForeignSquad": True, "isEnemy": True, "vehicleName": "T-34", "squadIndex": 2}, False) == "T-34*")
P.markerSquadPosition.value = "after"
P.markerSquadSpace.value = False
P.markerSquadNumberStyle.value = "mixed-star"
P.minimapSquadSpace.value = True
check("Minimap: Sternchen mit Leerzeichen",
      ns["_squadDisplayedName"]({"isForeignSquad": True, "isEnemy": True, "vehicleName": "T-34", "squadIndex": 2}, False) == "T-34 *")
P.minimapSquadSpace.value = False

sd = ns["_superscriptDigits"]
check("Zugnummer 1-3 hochgestellt wie bisher", sd("1") == u"\u00b9" and sd("2") == u"\u00b2" and sd("3") == u"\u00b3")
check("Zugnummer 4: kleine Ziffer per HTML", sd("4") == u'<font size="7">4</font>')
check("Zugnummer 12: hochgestellt", sd("12") == u"\u00b9\u00b2")
check("Zugnummer 10: 1 hoch, 0 klein", sd("10") == u'\u00b9<font size="7">0</font>')
check("Zugnummer ab 4 wird geloggt (einmal)", ("4", False) in ns["_loggedSmallNumbers"])
g_configParams.minimapSquadNumberStyle.value = "small"
check("Darstellung 'Alle klein': auch 1-3 klein", sd("2") == u'<font size="7">2</font>')
check("Darstellung 'Alle klein': 12 komplett klein", sd("12") == u'<font size="7">1</font><font size="7">2</font>')
g_configParams.minimapSquadNumberStyle.value = "mixed"
check("Darstellung zurueck auf gemischt", sd("2") == u"\u00b2")



# Req 1 (Option): enemy-squad-keep-visible-on-alt haelt nur Zug-Gegner bei ALT sichtbar.
bpK = FakePlugin()
bpK._entries = {5: Entry(5, True), 2: Entry(2, True)}
g_configParams.enemyNames.value = _TeamNamesMode.HIDE_ON_ALT
g_configParams.enemySquadKeepVisibleOnAlt.value = True
info_squad = {"isSquad": True, "isEnemy": True, "isOwnSquad": False, "isForeignSquad": True,
              "classTag": "heavyTank", "guiPropsName": "enemy", "playerName": "P", "vehicleName": "IS-3", "squadIndex": 2}
info_nonsquad = {"isSquad": False, "isEnemy": True, "isOwnSquad": False, "isForeignSquad": False,
                 "classTag": "lightTank", "guiPropsName": "enemy", "playerName": "Q", "vehicleName": "LT"}
A(bpK, bpK._entries[5], altPressed=True, info=info_squad)
A(bpK, bpK._entries[2], altPressed=True, info=info_nonsquad)
check("Keep-on-ALT: Zug-Gegner bleibt bei ALT sichtbar", (5, "showVehicleName") in bpK.invoked)
check("Keep-on-ALT: Nicht-Zug-Gegner wird bei ALT ausgeblendet", (2, "hideVehicleName") in bpK.invoked)
g_configParams.enemySquadKeepVisibleOnAlt.value = False
bpK2 = FakePlugin(); bpK2._entries = {5: Entry(5, True)}
A(bpK2, bpK2._entries[5], altPressed=True, info=info_squad)
check("Keep-on-ALT aus: Zug-Gegner wird bei ALT ausgeblendet", bpK2.invoked[-1] == (5, "hideVehicleName"))

# Req 2/3: Normale Ziffer + Leerzeichen fuer Zugnummer.
setMinimap("number", "before")
g_configParams.minimapSquadNumberStyle.value = "normal"
g_configParams.minimapSquadSpace.value = True
name_n = ns["_squadDisplayedName"](info_squad, False)
check("Normale Zahl + Leerzeichen: '2 IS-3'", name_n == "2 IS-3")
setMinimap("number", "both")
check("Normale Zahl beidseitig: '2 IS-3 2'", ns["_squadDisplayedName"](info_squad, False) == "2 IS-3 2")
setMinimap("number", "after")
check("Normale Zahl nachher: 'IS-3 2'", ns["_squadDisplayedName"](info_squad, False) == "IS-3 2")
g_configParams.minimapSquadNumberStyle.value = "mixed"
setMinimap("number", "before")
check("Hochgestellt + Leerzeichen: '² IS-3'", ns["_squadDisplayedName"](info_squad, False) == u"\u00b2 IS-3")

resetParams()

# Minimap: normale Zahlen bekommen immer ein Leerzeichen (sonst T-345)
setMinimap("number", "after")
g_configParams.minimapSquadNumberStyle.value = "normal"
g_configParams.minimapSquadSpace.value = False
check("Minimap normal gross ohne Leerzeichen-Option: 'IS-3 2'", ns["_squadDisplayedName"](info_squad, False) == "IS-3 2")
check("Minimap normal gross: Fallback-Markierung allein '2'", ns["_enemySquadMarker"](info_squad) == "2")
resetParams()

# ---------------- LETZTER UEBERLEBENDER (Minimap, live) ----------------
class LiveVInfo(object):
    def __init__(self, vid, team, squad, idx):
        self.vehicleID, self.team, self.squadIndex = vid, team, idx
        self._squad, self.alive = squad, True
        self.vehicleName = "V%d" % vid
        self.vehicleType = _t.SimpleNamespace(classTag="heavyTank")
        self.player = _t.SimpleNamespace(name="P%d" % vid)
    def isSquadMan(self):
        return self._squad
    def isAlive(self):
        return self.alive


class LiveAVP(FakePlugin):
    """Minimap-Plugin mit den echten Methodennamen des Spiels."""
    def _setVehicleInfo(self, vehicleID, entry, vInfo, guiProps, isSpotted=False):
        self._invoke(entry.getID(), 'setVehicleInfo', vehicleID, 'heavyTank', vInfo.vehicleName, guiProps.name, '')
    def invalidateVehicleStatus(self, flags, vInfoVO, arenaDP):
        self.statusCalls = getattr(self, "statusCalls", 0) + 1
        return "status"
    def updateVehiclesInfo(self, updated, arenaDP):
        for _, vInfo in updated:
            self._setVehicleInfo(vInfo.vehicleID, self._entries[vInfo.vehicleID], vInfo, ENEMY_PROPS)
    def addVehicleInfo(self, vInfo, arenaDP):
        self._entries[vInfo.vehicleID] = Entry(vInfo.vehicleID, True)
        self._setVehicleInfo(vInfo.vehicleID, self._entries[vInfo.vehicleID], vInfo, ENEMY_PROPS)


ENEMY_PROPS = _t.SimpleNamespace(name="enemy")
g_configParams.minimapLastAlivePlain.value = True
setMinimap("number", "after")
ns["_PATCHED"] = False
ns["_importPlugin"] = lambda force=False: LiveAVP
ns["_applyPatch"]()
# Gegner: Zug 2 = 11, 12, 13; 20 ohne Zug. Verbuendeter 30 mit gleicher Nummer.
LIVE = dict((v.vehicleID, v) for v in (LiveVInfo(11, 2, True, 2), LiveVInfo(12, 2, True, 2),
                                       LiveVInfo(13, 2, True, 2), LiveVInfo(20, 2, False, 0),
                                       LiveVInfo(30, 1, True, 2)))
live = LiveAVP()
live._arenaDP = _t.SimpleNamespace(isSquadMan=lambda vid: False,
                                   getVehiclesInfoIterator=lambda: iter(list(LIVE.values())))
live._entries = dict((vid, Entry(vid, v.team == 2)) for vid, v in LIVE.items())
for vid, v in LIVE.items():
    live._setVehicleInfo(vid, live._entries[vid], v, ENEMY_PROPS)


def label(vid):
    return [a[2] for (e, m, a) in live.all_invokes if e == vid and m == "setVehicleInfo"][-1]


def visible(vid):
    return [m for (e, m) in live.invoked if e == vid and m in ("showVehicleName", "hideVehicleName")][-1]


def killLive(vid):
    LIVE[vid].alive = False
    live.all_invokes = []
    return live.invalidateVehicleStatus(0, LIVE[vid], live._arenaDP)


check("Letzter Ueberlebender: am Anfang Nummer", label(11) == u"V11\u00b2" and label(13) == u"V13\u00b2")
result = killLive(11)
check("Zwei leben noch: nichts neu gesendet, Original laeuft",
      live.all_invokes == [] and result == "status" and live.statusCalls == 1)
killLive(12)
check("Nur noch einer: Nummer verschwindet live", label(13) == "V13")
check("Andere Eintraege nicht angefasst", not [e for (e, _, _) in live.all_invokes if e in (20, 30)])
live.all_invokes = []
live.invalidateVehicleStatus(0, LIVE[20], live._arenaDP)
check("Danach nicht staendig neu senden", live.all_invokes == [])

g_configParams.enemySquadStarOnly.value = True
g_configParams.enemySquadKeepVisibleOnAlt.value = True
live._ArenaVehiclesPlugin__handleShowExtendedInfo(_t.SimpleNamespace(ctx={"isDown": True}))
check("Letzter Ueberlebender mit ALT: wie normaler Gegner ausgeblendet, ohne Markierung",
      visible(13) == "hideVehicleName" and label(13) == "V13")
live._ArenaVehiclesPlugin__handleShowExtendedInfo(_t.SimpleNamespace(ctx={"isDown": False}))
check("ALT los: Name wieder da, weiter ohne Nummer", visible(13) == "showVehicleName" and label(13) == "V13")

LIVE[12].alive = True
live.updateVehiclesInfo([(0, LIVE[12])], live._arenaDP)
check("Wieder zwei am Leben (Respawn): Nummer kommt bei beiden zurueck",
      label(12) == u"V12\u00b2" and label(13) == u"V13\u00b2")
LIVE[40] = LiveVInfo(40, 2, True, 3)
live.addVehicleInfo(LIVE[40], live._arenaDP)
LIVE[41] = LiveVInfo(41, 2, True, 3)
live.addVehicleInfo(LIVE[41], live._arenaDP)
check("Zug wird nach und nach geladen: beide bekommen die Nummer",
      label(40) == u"V40\u00b3" and label(41) == u"V41\u00b3")

g_configParams.minimapLastAlivePlain.value = False
for v in LIVE.values():
    v.alive = True
for vid in (11, 12, 13):
    live._setVehicleInfo(vid, live._entries[vid], LIVE[vid], ENEMY_PROPS)
killLive(11)
killLive(12)
check("Schalter aus: letzter Ueberlebender behaelt die Nummer",
      live.all_invokes == [] and ns["_vehInfo"][13]["isPlainPlatoon"] is False)
ns["_removePatch"]()
resetParams()

print("")
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    sys.exit(1)
print("Alle Tests bestanden.")
