import logging

from altminimapvehiclenames.settings import ConfigException
from altminimapvehiclenames.settings.config_file import g_configFiles

logger = logging.getLogger(__name__)


class ConfigVersion(object):
    V1 = 1
    V2 = 2
    V3 = 3
    V4 = 4
    V5 = 5
    V6 = 6
    V7 = 7
    V8 = 8
    V9 = 9
    V10 = 10
    V11 = 11
    V12 = 12
    V13 = 13
    V14 = 14
    V15 = 15
    V16 = 16
    V17 = 17
    V18 = 18
    V19 = 19
    V20 = 20
    V21 = 21
    V22 = 22
    V23 = 23
    V24 = 24
    CURRENT = V24


def _migrateV1ToV2(configDict):
    # V1: squad-names "default" (Spielername/Fahrzeugname-Tausch) wurde durch
    # die einheitlichen Modi ersetzt; der alte Standard entspricht "always".
    if configDict.get('squad-names') == 'default':
        configDict['squad-names'] = 'always'


def _migrateV2ToV3(configDict):
    # V2: squad-names-no-alt/-alt wurden eingefuehrt; Defaults entsprechen
    # dem bisherigen Zug-Standard (ohne Alt Spielername, mit Alt Fahrzeugname).
    if 'squad-names-no-alt' not in configDict:
        configDict['squad-names-no-alt'] = 'username'
    if 'squad-names-alt' not in configDict:
        configDict['squad-names-alt'] = 'vehicle'


def _migrateV3ToV4(configDict):
    configDict.setdefault('mark-enemy-squads', True)


def _migrateV5ToV6(configDict):
    configDict.setdefault('enemy-squad-star-only', False)


def _migrateV6ToV7(configDict):
    configDict.setdefault('enemy-squad-star-position', 'after')
    configDict.setdefault('enemy-squad-star-only', False)


def _migrateV7ToV8(configDict):
    configDict.setdefault('enemy-squad-keep-visible-on-alt', False)
    configDict.setdefault('enemy-squad-number-normal-size', False)
    configDict.setdefault('enemy-squad-marker-space', False)


def _migrateV8ToV9(configDict):
    # V9: Pings des eigenen Zuges in Blau (fest eingebaute Variante).
    configDict.setdefault('squad-ping-color-enabled', True)


def _migrateV9ToV10(configDict):
    # V10: "Bereit"-Button oben in der Garage fuer den Zugfuehrer.
    configDict.setdefault('squad-ready-button', True)


def _migrateV10ToV11(configDict):
    # V11: Zugfuehrer - ein Klick bereit + Gefecht, automatischer Start.
    configDict.setdefault('squad-ready-one-click', False)
    configDict.setdefault('squad-auto-start', False)


def _migrateV11ToV12(configDict):
    # V12: Zugfarben fuer gegnerische Zuege (Standard an).
    configDict.setdefault('enemy-squad-colors', True)


def _migrateV12ToV13(configDict):
    # V13: Darstellung der Zugnummern (Test 1-3 hoch / alle klein).
    configDict.setdefault('enemy-squad-number-style', 'mixed')


def _migrateV13ToV14(configDict):
    # V14: Zugfarben getrennt fuer Minimap und Spielerliste schaltbar.
    old = configDict.pop('enemy-squad-colors', True)
    configDict.setdefault('enemy-squad-colors-minimap', old)
    configDict.setdefault('enemy-squad-colors-panel', old)


def _migrateV14ToV15(configDict):
    # V15: "Thorben ist salty" (EU3 ausblenden), Standard aus.
    configDict.setdefault('thorben-ist-salty', False)


def _migrateV15ToV16(configDict):
    # V16: Zugfarben einstellbar (Standardfarben wie bisher).
    configDict.setdefault('enemy-squad-color-1', [255, 215, 64])
    configDict.setdefault('enemy-squad-color-2', [64, 196, 255])
    configDict.setdefault('enemy-squad-color-3', [255, 128, 171])
    configDict.setdefault('enemy-squad-color-4', [178, 255, 89])
    configDict.setdefault('enemy-squad-color-5', [255, 171, 64])
    configDict.setdefault('enemy-squad-color-6', [234, 128, 252])
    configDict.setdefault('enemy-squad-color-7', [100, 255, 218])


def _migrateV16ToV17(configDict):
    # V17: Faerbung der Minimap-Beschriftung entfernt (Zugfarben nur noch in
    # der Spielerliste); neue Option "letzten Ueberlebenden normal zeigen".
    configDict.pop('enemy-squad-colors-minimap', None)
    configDict.setdefault('enemy-squad-colors-last-alive-plain', True)
    # Neue Standard-Reihenfolge (1 Blau, 2 Gruen, 3 Gelb, ...). Nur umstellen,
    # wenn noch genau die alten Standardfarben eingestellt sind.
    oldDefaults = [[255, 215, 64], [64, 196, 255], [255, 128, 171], [178, 255, 89],
                   [255, 171, 64], [234, 128, 252], [100, 255, 218]]
    newDefaults = [[64, 196, 255], [178, 255, 89], [255, 215, 64], [255, 128, 171],
                   [255, 171, 64], [234, 128, 252], [100, 255, 218]]
    current = [list(configDict.get('enemy-squad-color-%d' % n) or []) for n in range(1, 8)]
    if current == oldDefaults:
        for n, color in enumerate(newDefaults, 1):
            configDict['enemy-squad-color-%d' % n] = color


def _migrateV17ToV18(configDict):
    # V18: Zugnummer in den Overhead-Markern (Standard an).
    configDict.setdefault('enemy-squad-numbers-in-markers', True)
    configDict.setdefault('enemy-squad-marker-number-format', 'mixed-star')


def _migrateV18ToV19(configDict):
    # V19: Standard fuer Zugnummern ab 4 im Marker ist jetzt der Stern. 1.9.0
    # hatte "mixed-normal" als Standard eingetragen -> einmalig umstellen.
    if configDict.get('enemy-squad-marker-number-format', 'mixed-normal') == 'mixed-normal':
        configDict['enemy-squad-marker-number-format'] = 'mixed-star'


def _migrateV19ToV20(configDict):
    # V20: Minimap und Overhead-Marker haben getrennte Einstellungen fuer
    # Art (Stern/Zugnummer), Position, Leerzeichen und Darstellung. Die alten
    # Werte werden so uebernommen, dass beides genauso aussieht wie vorher.
    oldPosition = configDict.pop('enemy-squad-star-position', 'after')
    oldSpace = bool(configDict.pop('enemy-squad-marker-space', False))
    oldNormal = bool(configDict.pop('enemy-squad-number-normal-size', False))
    oldStyle = configDict.pop('enemy-squad-number-style', 'mixed')
    oldMarkerOn = configDict.pop('enemy-squad-numbers-in-markers', True)
    oldMarkerFormat = configDict.pop('enemy-squad-marker-number-format', 'mixed-star')

    if oldPosition in ('number-before', 'number-both', 'number-after'):
        mark = 'number'
        position = oldPosition[len('number-'):]
    else:
        mark = 'star'
        position = oldPosition if oldPosition in ('before', 'both', 'after') else 'after'
    # Das Leerzeichen galt bisher nur fuer Zugnummern, nicht fuer Sterne.
    space = oldSpace and mark == 'number'

    if oldNormal:
        minimapStyle = 'normal'
    elif oldStyle in ('mixed', 'small'):
        minimapStyle = oldStyle
    else:
        minimapStyle = 'mixed'
    if oldMarkerFormat not in ('mixed-star', 'mixed-brackets', 'mixed-normal', 'brackets'):
        oldMarkerFormat = 'mixed-star'
    if oldNormal and oldMarkerFormat != 'brackets':
        markerStyle = 'normal'
    else:
        markerStyle = oldMarkerFormat

    configDict.setdefault('minimap-squad-mark', mark)
    configDict.setdefault('minimap-squad-position', position)
    configDict.setdefault('minimap-squad-space', space)
    configDict.setdefault('minimap-squad-number-style', minimapStyle)
    configDict.setdefault('marker-mark-enemy-squads', oldMarkerOn)
    configDict.setdefault('marker-squad-mark', mark)
    configDict.setdefault('marker-squad-position', position)
    configDict.setdefault('marker-squad-space', space)
    configDict.setdefault('marker-squad-number-style', markerStyle)


def _migrateV20ToV21(configDict):
    # V21: Neuer Standard ist die Zugnummer statt des Sterns. Steht ein Bereich
    # noch komplett auf dem alten Standard, bekommt er den neuen; angepasste
    # Bereiche bleiben. Dazu neu: letzten Ueberlebenden im Marker nicht markieren.
    for area, style in (('minimap', 'mixed'), ('marker', 'mixed-star')):
        if (configDict.get(area + '-squad-mark', 'star') == 'star'
                and configDict.get(area + '-squad-position', 'after') == 'after'
                and not configDict.get(area + '-squad-space', False)
                and configDict.get(area + '-squad-number-style', style) == style):
            configDict[area + '-squad-mark'] = 'number'
    configDict.setdefault('marker-last-alive-plain', True)


def _migrateV21ToV22(configDict):
    # V22: letzten Ueberlebenden auch auf der Minimap nicht markieren.
    configDict.setdefault('minimap-last-alive-plain', True)


def _migrateV22ToV23(configDict):
    # V23: Toetungslog ueber der Minimap nur bei ALT (Standard aus).
    configDict.setdefault('kill-log-on-alt', False)


def _migrateV23ToV24(configDict):
    # V24: Kills der Zugmitglieder auch ohne ALT zeigen (Standard aus).
    configDict.setdefault('kill-log-squad-kills', False)


_MIGRATIONS = {
    ConfigVersion.V2: _migrateV1ToV2,
    ConfigVersion.V3: _migrateV2ToV3,
    ConfigVersion.V4: _migrateV3ToV4,
    ConfigVersion.V6: _migrateV5ToV6,
    ConfigVersion.V7: _migrateV6ToV7,
    ConfigVersion.V8: _migrateV7ToV8,
    ConfigVersion.V9: _migrateV8ToV9,
    ConfigVersion.V10: _migrateV9ToV10,
    ConfigVersion.V11: _migrateV10ToV11,
    ConfigVersion.V12: _migrateV11ToV12,
    ConfigVersion.V13: _migrateV12ToV13,
    ConfigVersion.V14: _migrateV13ToV14,
    ConfigVersion.V15: _migrateV14ToV15,
    ConfigVersion.V16: _migrateV15ToV16,
    ConfigVersion.V17: _migrateV16ToV17,
    ConfigVersion.V18: _migrateV17ToV18,
    ConfigVersion.V19: _migrateV18ToV19,
    ConfigVersion.V20: _migrateV19ToV20,
    ConfigVersion.V21: _migrateV20ToV21,
    ConfigVersion.V22: _migrateV21ToV22,
    ConfigVersion.V23: _migrateV22ToV23,
    ConfigVersion.V24: _migrateV23ToV24,
}


def _currentVersion(configDict):
    if '__version__' not in configDict:
        return ConfigVersion.V1
    return int(configDict['__version__'])


def performConfigMigrations():
    try:
        if not g_configFiles.config.exists():
            return
        configDict = g_configFiles.config.loadConfigDict()
        version = _currentVersion(configDict)
        targetVersion = ConfigVersion.CURRENT
        while version < targetVersion:
            version += 1
            migration = _MIGRATIONS.get(version)
            if migration is not None:
                migration(configDict)
            configDict['__version__'] = version
        g_configFiles.config.writeConfigDict(configDict)
    except ConfigException:
        logger.error('Failed to perform config file migration.')
        raise
    except Exception:
        logger.error('Failed to perform config file migration.', exc_info=True)
        raise ConfigException('Failed to perform config file migration due to unknown error.\nContact mod developer for further support with provided logs.')


def isLegacyConfig(configDict):
    return '__version__' not in configDict and set(configDict.keys()).issubset(['enabled', 'enemy-names', 'ally-names', 'squad-names'])


def progressVersion(configDict):
    if '__version__' not in configDict:
        configDict['__version__'] = ConfigVersion.V1
        return
    configDict['__version__'] = int(configDict['__version__']) + 1


def isVersion(configDict, version):
    if '__version__' not in configDict:
        return ConfigVersion.V1 == version
    return int(configDict['__version__']) == version
