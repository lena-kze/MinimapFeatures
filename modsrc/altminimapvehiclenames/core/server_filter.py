# Minimap Features - "Thorben ist salty": EU3 existiert nicht mehr.
#
# Ist die Option an:
#   - EU3 fehlt in der Serverauswahl beim Login (predefined_hosts.shortList),
#   - EU3 fehlt in der Serverauswahl in der Garage (hostsWithRoaming; auch
#     Prime-Time-Fenster und Tooltips nutzen diese Liste),
#   - die automatische Serverwahl nimmt EU3 nie (_determineRecommendHost; nur
#     waehrend dieser Wahl liefert peripheries() die Liste ohne EU3 - sonst
#     bleibt peripheries() unveraendert, damit EU3 nicht als "Roaming-Server"
#     gilt),
#   - ein gespeichertes EU3 (letzter Server oder zuletzt automatisch gewaehlt)
#     wird durch die automatische Wahl ersetzt (gui.login.Manager._getHost).
# Es werden keine Spieldateien veraendert; nur diese Methoden werden zur
# Laufzeit umgeleitet. Ist die Option aus, laufen sie unveraendert.

import logging
import re

from altminimapvehiclenames.settings.config_param import g_configParams

_logger = logging.getLogger(__name__)

_TAG = '[AltMinimapVehiclenames] '

# "EU3", "WOT EU3", "EU 3" - aber nicht "EU30"
_EU3 = re.compile(r'(?i)(^|[^a-z0-9])eu\s*3($|[^0-9])')

_orig_shortList = None
_orig_peripheries = None
_orig_hostsWithRoaming = None
_orig_determineRecommendHost = None
_orig_getHost = None
_inAutoChoice = [False]
_loggedMessages = set()


def _logOnce(message):
    if message not in _loggedMessages:
        _loggedMessages.add(message)
        _logger.info(_TAG + 'Thorben ist salty: ' + message)


def active():
    try:
        return bool(g_configParams.enabled() and g_configParams.thorbenIstSalty())
    except Exception:
        _logger.exception('%s Einstellung thorben-ist-salty nicht lesbar', _TAG)
        return False


def isEU3Name(*names):
    for name in names:
        if name and _EU3.search(name):
            return True
    return False


def isEU3Host(host):
    return host is not None and isEU3Name(getattr(host, 'name', ''), getattr(host, 'shortName', ''))


def isEU3Url(hostList, url):
    if not url:
        return False
    try:
        host = hostList.byUrl(url)
    except Exception:
        return False
    return isEU3Host(host)


def _patched_shortList(self):
    result = _orig_shortList(self)
    if not active():
        return result
    kept = []
    removed = []
    for item in result:
        url, friendlyName = item[0], item[1]
        if isEU3Name(friendlyName) or isEU3Url(self, url):
            removed.append(friendlyName)
        else:
            kept.append(item)
    _logOnce('Serverauswahl ohne %s (uebrig: %s)'
             % (', '.join(removed) or 'nichts gefunden', ', '.join(i[1] for i in kept)))
    return kept


def _patched_peripheries(self):
    result = _orig_peripheries(self)
    if not _inAutoChoice[0] or not active():
        return result
    return [host for host in result if not isEU3Host(host)]


def _patched_determineRecommendHost(self):
    if not active():
        return _orig_determineRecommendHost(self)
    _inAutoChoice[0] = True
    try:
        result = _orig_determineRecommendHost(self)
    finally:
        _inAutoChoice[0] = False
    _logOnce('automatische Serverwahl ohne EU3 -> %s' % getattr(result, 'name', result))
    return result


def _patched_hostsWithRoaming(self):
    result = _orig_hostsWithRoaming(self)
    if not active():
        return result
    kept = [host for host in result if not isEU3Host(host)]
    if len(kept) != len(result):
        _logOnce('Serverauswahl in der Garage ohne EU3')
    return kept


def _patched_getHost(self, authMethod, hostName):
    if not active():
        return _orig_getHost(self, authMethod, hostName)
    from predefined_hosts import g_preDefinedHosts, AUTO_LOGIN_QUERY_URL
    if hostName != AUTO_LOGIN_QUERY_URL and isEU3Url(g_preDefinedHosts, hostName):
        _logOnce('gespeicherter Server EU3 -> automatische Wahl')
        hostName = AUTO_LOGIN_QUERY_URL
    result = _orig_getHost(self, authMethod, hostName)
    if result != AUTO_LOGIN_QUERY_URL and isEU3Url(g_preDefinedHosts, result):
        _logOnce('zuletzt automatisch gewaehltes EU3 verworfen -> neue automatische Wahl')
        return AUTO_LOGIN_QUERY_URL
    return result


_PATCHES = (('shortList', '_orig_shortList', _patched_shortList),
            ('peripheries', '_orig_peripheries', _patched_peripheries),
            ('hostsWithRoaming', '_orig_hostsWithRoaming', _patched_hostsWithRoaming),
            ('_determineRecommendHost', '_orig_determineRecommendHost', _patched_determineRecommendHost))


def init():
    global _orig_getHost
    try:
        from predefined_hosts import _PreDefinedHostList
        from gui.login.Manager import Manager
        for method, origName, patched in _PATCHES:
            if globals()[origName] is None:
                globals()[origName] = getattr(_PreDefinedHostList, method)
                setattr(_PreDefinedHostList, method, patched)
        if _orig_getHost is None:
            _orig_getHost = Manager._getHost
            Manager._getHost = _patched_getHost
        _logger.info(_TAG + 'Thorben ist salty: bereit (wirkt beim Login, wenn eingeschaltet)')
    except Exception:
        _logger.exception('%s Thorben ist salty: Initialisierung fehlgeschlagen', _TAG)


def fini():
    global _orig_getHost
    try:
        from predefined_hosts import _PreDefinedHostList
        from gui.login.Manager import Manager
        for method, origName, _ in _PATCHES:
            if globals()[origName] is not None:
                setattr(_PreDefinedHostList, method, globals()[origName])
                globals()[origName] = None
        if _orig_getHost is not None:
            Manager._getHost = _orig_getHost
            _orig_getHost = None
    except Exception:
        _logger.exception('%s Thorben ist salty: Beenden fehlgeschlagen', _TAG)
