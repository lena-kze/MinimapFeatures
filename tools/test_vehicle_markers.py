"""
Tests fuer die Zugnummer in den Overhead-Markern (core/vehicle_markers.py),
Python 3 mit simulierter Spiel-API (VehicleMarkerPlugin, Marker-Einstellungen,
Alt-Ereignis, Abschuss).

Prueft:
  - nur gegnerische Zugmitglieder bekommen eine Nummer
  - Fahrzeugname sichtbar -> Nummer am Fahrzeugnamen (auch wenn der
    Spielername zusaetzlich sichtbar ist)
  - nur Spielername sichtbar -> Nummer am Spielernamen
  - nichts sichtbar -> nichts veraendert
  - Alt: Infos werden nur neu gesendet, wenn sich das Feld aendert
  - Abschuss: Einstellungen fuer Zerstoerte gelten
  - letzter Ueberlebender: Markierung des Zuges verschwindet live (abschaltbar)
  - Option aus / Mod aus: alles unveraendert
  - Patch setzen/entfernen
"""
import sys
import types as _t

SRC = "modsrc/altminimapvehiclenames/core/vehicle_markers.py"

fails = []


def check(name, cond):
    print("[%s] %s" % ("OK " if cond else "FEHLER", name))
    if not cond:
        fails.append(name)


class _FakeParam(object):
    def __init__(self, value, disabledValue=None):
        self.value = value
        self.disabledValue = disabledValue if disabledValue is not None else value

    def __call__(self):
        if not g_configParams.enabled.value:
            return self.disabledValue
        return self.value


g_configParams = _t.SimpleNamespace(enabled=_FakeParam(True, disabledValue=False),
                                    markerMarkEnemySquads=_FakeParam(True, disabledValue=False),
                                    markerLastAlivePlain=_FakeParam(False, disabledValue=False))

# --- Spiel-Stubs -------------------------------------------------------------
_callbacks = []
BigWorld = _t.ModuleType("BigWorld")
BigWorld.callback = lambda delay, fn: _callbacks.append(fn)


class _Event(object):
    def __init__(self):
        self.handlers = []

    def __iadd__(self, h):
        self.handlers.append(h)
        return self

    def __isub__(self, h):
        self.handlers.remove(h)
        return self

    def __call__(self, *a):
        for h in list(self.handlers):
            h(*a)


_arena = _t.SimpleNamespace(onVehicleKilled=_Event())
BigWorld.player = lambda: _t.SimpleNamespace(arena=_arena)
sys.modules["BigWorld"] = BigWorld

_listeners = {}
_shared = _t.ModuleType("gui.shared")
_shared.EVENT_BUS_SCOPE = _t.SimpleNamespace(BATTLE="battle")
_shared.g_eventBus = _t.SimpleNamespace(
    addListener=lambda name, fn, scope=None: _listeners.__setitem__(name, fn),
    removeListener=lambda name, fn, scope=None: _listeners.pop(name, None))
_events = _t.ModuleType("gui.shared.events")
_events.GameEvent = _t.SimpleNamespace(SHOW_EXTENDED_INFO="showExtendedInfo")
_gui = _t.ModuleType("gui")
_gui.__path__ = []
sys.modules["gui"] = _gui
sys.modules["gui.shared"] = _shared
sys.modules["gui.shared.events"] = _events


class VehicleMarkerPlugin(object):
    def __init__(self, settingsCore, sessionProvider):
        self.settingsCore = settingsCore
        self.sessionProvider = sessionProvider
        self._markers = {}
        self.sent = {}

    def start(self):
        pass

    def stop(self):
        pass

    def _setVehicleInfoMarker(self, vehicleID, handle, *args):
        self.sent[vehicleID] = args

    def _setVehicleInfo(self, marker, vInfo, guiProps, nameParts):
        self._setVehicleInfoMarker(vInfo.vehicleID, marker, 'heavyTank', 'icon', vInfo.vehicleName, 8,
                                   nameParts, vInfo.playerName, '', '', 1000, 'enemy', False, 0, '')


_vp = _t.ModuleType("gui.Scaleform.daapi.view.battle.shared.markers2d.vehicle_plugins")
_vp.VehicleMarkerPlugin = VehicleMarkerPlugin
sys.modules[_vp.__name__] = _vp

# --- Mod-Stubs ---------------------------------------------------------------
_stubParams = _t.ModuleType("altminimapvehiclenames.settings.config_param")
_stubParams.g_configParams = g_configParams
_stubParams.DEFAULT_SQUAD_COLORS = []
_pkg = _t.ModuleType("altminimapvehiclenames")
_pkg.__path__ = []
_settings = _t.ModuleType("altminimapvehiclenames.settings")
_settings.__path__ = []
_core = _t.ModuleType("altminimapvehiclenames.core")
_core.markerLabel = lambda name, squadIndex: u"%s\u00b9" % name if squadIndex == 1 else u"%s[%d]" % (name, squadIndex)
_pkg.core = _core
sys.modules["altminimapvehiclenames"] = _pkg
sys.modules["altminimapvehiclenames.settings"] = _settings
sys.modules["altminimapvehiclenames.settings.config_param"] = _stubParams
sys.modules["altminimapvehiclenames.core"] = _core
# Echtes core/squad_colors.py (zaehlt die Lebenden im Zug)
_squadColors = _t.ModuleType("altminimapvehiclenames.core.squad_colors")
_scSrc = "modsrc/altminimapvehiclenames/core/squad_colors.py"
exec(compile(open(_scSrc, encoding="utf-8").read(), _scSrc, "exec"), _squadColors.__dict__)
_core.squad_colors = _squadColors
sys.modules["altminimapvehiclenames.core.squad_colors"] = _squadColors

vm = _t.ModuleType("altminimapvehiclenames.core.vehicle_markers")
vm.__dict__["unicode"] = str
exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), vm.__dict__)


# --- Szenario ----------------------------------------------------------------
class VInfo(object):
    def __init__(self, vid, team, squad, idx, vehicleName, playerName):
        self.vehicleID, self.team, self.squadIndex = vid, team, idx
        self._squad, self.alive = squad, True
        self.vehicleName, self.playerName = vehicleName, playerName

    def isSquadMan(self):
        return self._squad

    def isAlive(self):
        return self.alive


INFOS = {1: VInfo(1, 2, True, 1, u"T-34", u"Gegner1"),
         2: VInfo(2, 2, True, 5, u"IS-7", u"Gegner2"),
         3: VInfo(3, 2, False, 0, u"KV-1", u"Einzel"),
         4: VInfo(4, 1, True, 1, u"Tiger", u"Freund")}
arenaDP = _t.SimpleNamespace(getVehicleInfo=lambda vid: INFOS.get(vid),
                             getVehiclesInfoIterator=lambda: iter(list(INFOS.values())),
                             isEnemyTeam=lambda team: team == 2,
                             getPlayerGuiProps=lambda vid, team: None)
session = _t.SimpleNamespace(getArenaDP=lambda: arenaDP,
                             getCtx=lambda: _t.SimpleNamespace(getPlayerFullNameParts=lambda vid: None))
SETTINGS = {
    'enemy': {'markerBaseVehicleName': True, 'markerBasePlayerName': True,
              'markerAltVehicleName': True, 'markerAltPlayerName': True},
    'dead': {'markerBaseVehicleName': False, 'markerBasePlayerName': False,
             'markerAltVehicleName': True, 'markerAltPlayerName': False},
}
settingsCore = _t.SimpleNamespace(getSetting=lambda name: dict(SETTINGS[name]), onSettingsChanged=_Event())

orig = dict((n, getattr(VehicleMarkerPlugin, n)) for n in ('_setVehicleInfoMarker', 'start', 'stop'))
vm.init()
check("Patch gesetzt", VehicleMarkerPlugin._setVehicleInfoMarker is not orig['_setVehicleInfoMarker'])

plugin = VehicleMarkerPlugin(settingsCore, session)
plugin.start()
check("Alt-Ereignis abonniert", "showExtendedInfo" in _listeners)
for vid, info in INFOS.items():
    plugin._markers[vid] = "marker%d" % vid
    plugin._setVehicleInfo(plugin._markers[vid], info, None, None)


def names(vid):
    a = plugin.sent[vid]
    return a[2], a[5]


check("Gegner-Zug 1: Nummer am Fahrzeugnamen (beide sichtbar)", names(1) == (u"T-34\u00b9", u"Gegner1"))
check("Gegner-Zug 5: Format aus core.markerLabel", names(2) == (u"IS-7[5]", u"Gegner2"))
check("Gegner ohne Zug: unveraendert", names(3) == (u"KV-1", u"Einzel"))
check("Verbuendeter Zug: unveraendert", names(4) == (u"Tiger", u"Freund"))

# Nur Spielername sichtbar (Alt) -> Nummer wandert zum Spielernamen
SETTINGS['enemy']['markerAltVehicleName'] = False
plugin.sent.clear()
_listeners["showExtendedInfo"](_t.SimpleNamespace(ctx={'isDown': True}))
check("Alt, nur Spielername: Nummer am Spielernamen", names(1) == (u"T-34", u"Gegner1\u00b9"))
check("Alt: nur Gegner-Zugmitglieder neu gesendet", sorted(plugin.sent) == [1, 2])
plugin.sent.clear()
_listeners["showExtendedInfo"](_t.SimpleNamespace(ctx={'isDown': False}))
check("Alt los: zurueck an den Fahrzeugnamen", names(1) == (u"T-34\u00b9", u"Gegner1"))

# Gleiches Feld -> nichts neu senden
SETTINGS['enemy']['markerAltVehicleName'] = True
plugin.sent.clear()
_listeners["showExtendedInfo"](_t.SimpleNamespace(ctx={'isDown': True}))
check("Alt ohne Feldwechsel: nichts neu gesendet", plugin.sent == {})
_listeners["showExtendedInfo"](_t.SimpleNamespace(ctx={'isDown': False}))

# Abschuss: Zerstoerte ohne Namen -> nichts; mit Alt Fahrzeugname -> Nummer
INFOS[1].alive = False
plugin.sent.clear()
_arena.onVehicleKilled(1, 0, 0, 0, 1)
for fn in list(_callbacks):
    fn()
del _callbacks[:]
check("Zerstoert, kein Name sichtbar: nichts neu gesendet", plugin.sent == {})
plugin._setVehicleInfo("marker1", INFOS[1], None, None)
check("Zerstoert, kein Name sichtbar: Text unveraendert", names(1) == (u"T-34", u"Gegner1"))
plugin.sent.clear()
_listeners["showExtendedInfo"](_t.SimpleNamespace(ctx={'isDown': True}))
check("Zerstoert + Alt (Fahrzeugname an): Nummer erscheint", names(1) == (u"T-34\u00b9", u"Gegner1"))
_listeners["showExtendedInfo"](_t.SimpleNamespace(ctx={'isDown': False}))
INFOS[1].alive = True

# Letzter Ueberlebender: Dreierzug 2 (IDs 11-13), Verbuendeter mit gleicher Nummer
def kill(vid):
    INFOS[vid].alive = False
    plugin.sent.clear()
    _arena.onVehicleKilled(vid, 0, 0, 0, 1)
    for fn in list(_callbacks):
        fn()
    del _callbacks[:]


for vid, team in ((11, 2), (12, 2), (13, 2), (14, 1)):
    INFOS[vid] = VInfo(vid, team, True, 2, u"E%d" % vid, u"P%d" % vid)


def resendAll():
    for vid in (11, 12, 13, 14):
        plugin._markers[vid] = "marker%d" % vid
        plugin._setVehicleInfo(plugin._markers[vid], INFOS[vid], None, None)


resendAll()
kill(11)
kill(12)
check("Schalter aus: letzter Ueberlebender behaelt die Nummer",
      plugin.sent == {} and vm._targets[13] == vm.VEHICLE)
INFOS[11].alive = INFOS[12].alive = True
g_configParams.markerLastAlivePlain.value = True
resendAll()
check("Schalter an, alle leben: Nummer da", names(13) == (u"E13[2]", u"P13"))
kill(11)
# (IDs 1 und 2 sind im Test allein in ihrem Zug und duerfen neu gesendet werden)
check("Zwei leben noch: Nummer bleibt, Zug nicht neu gesendet",
      not set(plugin.sent) & set([11, 12, 13]) and vm._targets[13] == vm.VEHICLE)
kill(12)
check("Nur noch einer: Nummer verschwindet live", names(13) == (u"E13", u"P13"))
check("Verbuendeter mit gleicher Zugnummer nicht angefasst", 14 not in plugin.sent)
plugin.sent.clear()
_listeners["showExtendedInfo"](_t.SimpleNamespace(ctx={'isDown': True}))
_listeners["showExtendedInfo"](_t.SimpleNamespace(ctx={'isDown': False}))
check("Danach nicht staendig neu senden", not set(plugin.sent) & set([11, 12, 13]))
plugin._setVehicleInfo("marker13", INFOS[13], None, None)
check("Marker spaeter neu aufgebaut: weiter ohne Nummer", names(13) == (u"E13", u"P13"))
INFOS[12].alive = True
plugin.sent.clear()
vm.refresh()
check("Wieder zwei am Leben (Respawn-Modus): Nummer kommt zurueck", names(13) == (u"E13[2]", u"P13"))
g_configParams.markerLastAlivePlain.value = False

# Option aus / Mod aus
g_configParams.markerMarkEnemySquads.value = False
plugin._setVehicleInfo("marker1", INFOS[1], None, None)
check("Option aus: unveraendert", names(1) == (u"T-34", u"Gegner1"))
g_configParams.markerMarkEnemySquads.value = True
g_configParams.enabled.value = False
plugin._setVehicleInfo("marker1", INFOS[1], None, None)
check("Mod aus: unveraendert", names(1) == (u"T-34", u"Gegner1"))
g_configParams.enabled.value = True

plugin.stop()
check("Stopp: Alt-Ereignis abgemeldet", "showExtendedInfo" not in _listeners
      and _arena.onVehicleKilled.handlers == [] and settingsCore.onSettingsChanged.handlers == [])
vm.fini()
check("Patch entfernt", all(getattr(VehicleMarkerPlugin, n) is f for n, f in orig.items()))

print("")
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    sys.exit(1)
print("Alle Tests bestanden.")
