# Minimap Features - "Thorben ist salty": EU3 existiert nicht mehr.
#
# Ist die Option an, gilt beim Login:
#   - EU3 fehlt in der Serverauswahl (predefined_hosts.shortList),
#   - die automatische Serverwahl nimmt EU3 nie (peripheries ist die Liste,
#     aus der "Automatisch" waehlt),
#   - ein gespeichertes EU3 (letzter Server oder zuletzt automatisch gewaehlt)
#     wird durch die automatische Wahl ersetzt (gui.login.Manager._getHost).
# Es werden keine Spieldateien veraendert; nur diese drei Methoden werden zur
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
_orig_getHost = None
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
    if not active():
        return result
    return [host for host in result if not isEU3Host(host)]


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


def init():
    global _orig_shortList, _orig_peripheries, _orig_getHost
    try:
        from predefined_hosts import _PreDefinedHostList
        from gui.login.Manager import Manager
        if _orig_shortList is None:
            _orig_shortList = _PreDefinedHostList.shortList
            _PreDefinedHostList.shortList = _patched_shortList
        if _orig_peripheries is None:
            _orig_peripheries = _PreDefinedHostList.peripheries
            _PreDefinedHostList.peripheries = _patched_peripheries
        if _orig_getHost is None:
            _orig_getHost = Manager._getHost
            Manager._getHost = _patched_getHost
        _logger.info(_TAG + 'Thorben ist salty: bereit (wirkt beim Login, wenn eingeschaltet)')
    except Exception:
        _logger.exception('%s Thorben ist salty: Initialisierung fehlgeschlagen', _TAG)


def fini():
    global _orig_shortList, _orig_peripheries, _orig_getHost
    try:
        from predefined_hosts import _PreDefinedHostList
        from gui.login.Manager import Manager
        if _orig_shortList is not None:
            _PreDefinedHostList.shortList = _orig_shortList
            _orig_shortList = None
        if _orig_peripheries is not None:
            _PreDefinedHostList.peripheries = _orig_peripheries
            _orig_peripheries = None
        if _orig_getHost is not None:
            Manager._getHost = _orig_getHost
            _orig_getHost = None
    except Exception:
        _logger.exception('%s Thorben ist salty: Beenden fehlgeschlagen', _TAG)
