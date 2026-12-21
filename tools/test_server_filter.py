"""
Tests fuer "Thorben ist salty" (EU3 ausblenden), Python 3 mit simulierter
Spiel-API (predefined_hosts, gui.login.Manager).

Prueft:
  - EU3-Erkennung ("EU3", "WOT EU3", "EU 3"), aber nicht EU1/EU2/EU30
  - Serverauswahl ohne EU3, "Automatisch" bleibt
  - automatische Wahl (peripheries) ohne EU3
  - gespeichertes EU3 und zuletzt automatisch gewaehltes EU3 -> automatische Wahl
  - Option aus bzw. Mod aus: alles unveraendert
  - Patch setzen/entfernen
"""
import sys
import types as _t
from collections import namedtuple

SRC = "modsrc/altminimapvehiclenames/core/server_filter.py"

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
                                    thorbenIstSalty=_FakeParam(True, disabledValue=False))

AUTO = 'auto.login.app:0000'
Host = namedtuple('HostItem', 'name shortName url peripheryID')
HOSTS = [Host('WOT EU1', 'EU1', 'login.p1.eu', 501), Host('WOT EU2', 'EU2', 'login.p2.eu', 502),
         Host('WOT EU3', 'EU3', 'login.p3.eu', 503), Host('WOT EU4', 'EU4', 'login.p4.eu', 504)]


class _PreDefinedHostList(object):
    def byUrl(self, url):
        for h in HOSTS:
            if h.url == url:
                return h
        return Host('', '', url, 0)

    def shortList(self):
        return [(AUTO, 'Automatisch', 0, None)] + [(h.url, h.name, 0, None) for h in HOSTS]

    def peripheries(self):
        return list(HOSTS)

    def hostsWithRoaming(self):
        return self.peripheries() + [Host('WOT NA', 'NA', 'login.na', 301)]

    def _determineRecommendHost(self):
        return min(self.peripheries(), key=lambda h: PING[h.shortName])


PING = {'EU1': 40, 'EU2': 35, 'EU3': 20, 'EU4': 50}


g_preDefinedHosts = _PreDefinedHostList()


class Manager(object):
    def __init__(self, lastAutoUrl=None):
        self.lastAutoUrl = lastAutoUrl

    def _getHost(self, authMethod, hostName):
        if hostName != AUTO:
            return hostName
        return self.lastAutoUrl or hostName


def _module(name, **attrs):
    m = _t.ModuleType(name)
    m.__dict__.update(attrs)
    sys.modules[name] = m
    return m


_module('predefined_hosts', _PreDefinedHostList=_PreDefinedHostList, g_preDefinedHosts=g_preDefinedHosts,
        AUTO_LOGIN_QUERY_URL=AUTO)
_module('gui').__path__ = []
_module('gui.login').__path__ = []
_module('gui.login.Manager', Manager=Manager)
_module('altminimapvehiclenames').__path__ = []
_module('altminimapvehiclenames.settings').__path__ = []
_module('altminimapvehiclenames.settings.config_param', g_configParams=g_configParams)

sf = _t.ModuleType('server_filter')
exec(compile(open(SRC, encoding='utf-8').read(), SRC, 'exec'), sf.__dict__)

def _current():
    return (_PreDefinedHostList.shortList, _PreDefinedHostList.peripheries, _PreDefinedHostList.hostsWithRoaming,
            _PreDefinedHostList._determineRecommendHost, Manager._getHost)


orig = _current()

check("EU3-Erkennung", all(sf.isEU3Name(n) for n in ('EU3', 'WOT EU3', 'eu 3', 'EU3 (Moskau)')))
check("keine Fehl-Erkennung", not any(sf.isEU3Name(n) for n in ('EU1', 'WOT EU2', 'EU30', 'NEU3X', '', None)))

sf.init()
check("Patch gesetzt", all(a is not b for a, b in zip(_current(), orig)))

names = [i[1] for i in g_preDefinedHosts.shortList()]
check("Serverauswahl ohne EU3, Automatisch bleibt", names == ['Automatisch', 'WOT EU1', 'WOT EU2', 'WOT EU4'])
check("Automatische Wahl nimmt nicht EU3 (trotz bestem Ping)", g_preDefinedHosts._determineRecommendHost().shortName == 'EU2')
check("peripheries() ausserhalb der Wahl unveraendert (kein Roaming-EU3)", len(g_preDefinedHosts.peripheries()) == 4)
check("Garage-Serverauswahl ohne EU3", [h.shortName for h in g_preDefinedHosts.hostsWithRoaming()] == ['EU1', 'EU2', 'EU4', 'NA'])
check("Gespeichertes EU3 -> automatisch", Manager()._getHost(1, 'login.p3.eu') == AUTO)
check("Zuletzt automatisch EU3 -> neu automatisch", Manager('login.p3.eu')._getHost(1, AUTO) == AUTO)
check("Zuletzt automatisch EU2 bleibt", Manager('login.p2.eu')._getHost(1, AUTO) == 'login.p2.eu')
check("Gespeichertes EU1 bleibt", Manager()._getHost(1, 'login.p1.eu') == 'login.p1.eu')

g_configParams.thorbenIstSalty.value = False
check("Option aus: EU3 sichtbar", len(g_preDefinedHosts.shortList()) == 5 and len(g_preDefinedHosts.hostsWithRoaming()) == 5)
check("Option aus: automatische Wahl darf EU3", g_preDefinedHosts._determineRecommendHost().shortName == 'EU3')
check("Option aus: EU3 bleibt gespeichert", Manager()._getHost(1, 'login.p3.eu') == 'login.p3.eu')
g_configParams.thorbenIstSalty.value = True
g_configParams.enabled.value = False
check("Mod aus: EU3 sichtbar", len(g_preDefinedHosts.shortList()) == 5)
g_configParams.enabled.value = True

sf.fini()
check("Patch entfernt", _current() == orig)

print("")
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    sys.exit(1)
print("Alle Tests bestanden.")
