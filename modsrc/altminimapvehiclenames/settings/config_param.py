# Config parameters for AltMinimapVehiclenames.

from altminimapvehiclenames.settings.config_param_types import *

# Standardfarben der gegnerischen Zuege (Zug 1..7, danach wieder von vorn).
# Einzige Quelle: squad_colors.py liest sie hier.
DEFAULT_SQUAD_COLORS = [
    '#40C4FF',  # 1 Blau
    '#B2FF59',  # 2 Gruen
    '#FFD740',  # 3 Gelb
    '#FF80AB',  # 4 Rosa
    '#FFAB40',  # 5 Orange
    '#EA80FC',  # 6 Violett
    '#64FFDA',  # 7 Tuerkis
]


def _hexToTuple(hexColor):
    return tuple(int(hexColor[i:i + 2], 16) for i in (1, 3, 5))


class TeamNamesMode(object):
    SHOW_ON_ALT = 'show-on-alt'
    HIDE_ON_ALT = 'hide-on-alt'
    ALWAYS = 'always'
    NEVER = 'never'


class SquadNameContent(object):
    USERNAME = 'username'
    VEHICLE = 'vehicle'


class SquadMark(object):
    # Was gegnerische Zugmitglieder bekommen (Minimap und Marker getrennt)
    STAR = 'star'
    NUMBER = 'number'


class SquadMarkPosition(object):
    AFTER = 'after'
    BEFORE = 'before'
    BOTH = 'both'


class MarkerNumberFormat(object):
    # Zugnummer in den Overhead-Markern (Marker-Text kann kein HTML)
    MIXED_STAR = 'mixed-star'          # 1-3 hochgestellt, ab 4 ein Stern
    MIXED_BRACKETS = 'mixed-brackets'  # 1-3 hochgestellt, ab 4 in [ ]
    MIXED_NORMAL = 'mixed-normal'      # 1-3 hochgestellt, ab 4 normale Ziffer
    BRACKETS = 'brackets'              # alle in [ ]
    NORMAL = 'normal'                  # alle als normale Ziffern


class SquadNumberStyle(object):
    # Zugnummer auf der Minimap (HTML moeglich)
    MIXED = 'mixed'    # 1-3 hochgestellt, ab 4 kleine Ziffern
    SMALL = 'small'    # alle Ziffern klein
    NORMAL = 'normal'  # alle als normale Ziffern


_TEAM_OPTIONS = [
    Option(TeamNamesMode.SHOW_ON_ALT, 0, 'option.show-on-alt'),
    Option(TeamNamesMode.HIDE_ON_ALT, 1, 'option.hide-on-alt'),
    Option(TeamNamesMode.ALWAYS, 2, 'option.always'),
    Option(TeamNamesMode.NEVER, 3, 'option.never'),
]

_SQUAD_CONTENT_OPTIONS = [
    Option(SquadNameContent.USERNAME, 0, 'option.username'),
    Option(SquadNameContent.VEHICLE, 1, 'option.vehicle'),
]

_SQUAD_MARK_OPTIONS = [
    Option(SquadMark.STAR, 0, 'squad-mark.option.star'),
    Option(SquadMark.NUMBER, 1, 'squad-mark.option.number'),
]
_SQUAD_MARK_POSITION_OPTIONS = [
    Option(SquadMarkPosition.AFTER, 0, 'squad-mark-position.option.after'),
    Option(SquadMarkPosition.BEFORE, 1, 'squad-mark-position.option.before'),
    Option(SquadMarkPosition.BOTH, 2, 'squad-mark-position.option.both'),
]
_SQUAD_NUMBER_STYLE_OPTIONS = [
    Option(SquadNumberStyle.MIXED, 0, 'number-style.option.mixed'),
    Option(SquadNumberStyle.SMALL, 1, 'number-style.option.small'),
    Option(SquadNumberStyle.NORMAL, 2, 'number-style.option.normal'),
]
_MARKER_NUMBER_FORMAT_OPTIONS = [
    Option(MarkerNumberFormat.MIXED_STAR, 0, 'marker-number-format.option.mixed-star'),
    Option(MarkerNumberFormat.MIXED_BRACKETS, 1, 'marker-number-format.option.mixed-brackets'),
    Option(MarkerNumberFormat.MIXED_NORMAL, 2, 'marker-number-format.option.mixed-normal'),
    Option(MarkerNumberFormat.BRACKETS, 3, 'marker-number-format.option.brackets'),
    Option(MarkerNumberFormat.NORMAL, 4, 'marker-number-format.option.normal'),
]


class ConfigParams(object):

    def __init__(self):
        self.enabled = BooleanParam([
            'enabled'], defaultValue=True, disabledValue=False)
        self.enemyNames = OptionsParam([
            'enemy-names'], list(_TEAM_OPTIONS), defaultValue=TeamNamesMode.HIDE_ON_ALT, disabledValue=TeamNamesMode.HIDE_ON_ALT)
        self.allyNames = OptionsParam([
            'ally-names'], list(_TEAM_OPTIONS), defaultValue=TeamNamesMode.SHOW_ON_ALT, disabledValue=TeamNamesMode.SHOW_ON_ALT)
        self.squadNames = OptionsParam([
            'squad-names'], list(_TEAM_OPTIONS), defaultValue=TeamNamesMode.ALWAYS, disabledValue=TeamNamesMode.ALWAYS)
        self.squadNamesNoAlt = OptionsParam([
            'squad-names-no-alt'], list(_SQUAD_CONTENT_OPTIONS), defaultValue=SquadNameContent.USERNAME, disabledValue=SquadNameContent.USERNAME)
        self.squadNamesAlt = OptionsParam([
            'squad-names-alt'], list(_SQUAD_CONTENT_OPTIONS), defaultValue=SquadNameContent.VEHICLE, disabledValue=SquadNameContent.VEHICLE)
        self.markEnemySquads = BooleanParam([
            'mark-enemy-squads'], defaultValue=True)
        # Minimap: gegnerische Zuege
        self.minimapSquadMark = OptionsParam([
            'minimap-squad-mark'], list(_SQUAD_MARK_OPTIONS),
            defaultValue=SquadMark.NUMBER, disabledValue=SquadMark.NUMBER)
        self.minimapSquadPosition = OptionsParam([
            'minimap-squad-position'], list(_SQUAD_MARK_POSITION_OPTIONS),
            defaultValue=SquadMarkPosition.AFTER, disabledValue=SquadMarkPosition.AFTER)
        self.minimapSquadSpace = BooleanParam([
            'minimap-squad-space'], defaultValue=False, disabledValue=False)
        self.minimapSquadNumberStyle = OptionsParam([
            'minimap-squad-number-style'], list(_SQUAD_NUMBER_STYLE_OPTIONS),
            defaultValue=SquadNumberStyle.MIXED, disabledValue=SquadNumberStyle.MIXED)
        self.enemySquadStarOnly = BooleanParam([
            'enemy-squad-star-only'], defaultValue=False, disabledValue=False)
        self.enemySquadKeepVisibleOnAlt = BooleanParam([
            'enemy-squad-keep-visible-on-alt'], defaultValue=False, disabledValue=False)
        self.minimapLastAlivePlain = BooleanParam([
            'minimap-last-alive-plain'], defaultValue=True, disabledValue=False)
        # Overhead-Marker: gegnerische Zuege
        self.markerMarkEnemySquads = BooleanParam([
            'marker-mark-enemy-squads'], defaultValue=True, disabledValue=False)
        self.markerSquadMark = OptionsParam([
            'marker-squad-mark'], list(_SQUAD_MARK_OPTIONS),
            defaultValue=SquadMark.NUMBER, disabledValue=SquadMark.NUMBER)
        self.markerSquadPosition = OptionsParam([
            'marker-squad-position'], list(_SQUAD_MARK_POSITION_OPTIONS),
            defaultValue=SquadMarkPosition.AFTER, disabledValue=SquadMarkPosition.AFTER)
        self.markerSquadSpace = BooleanParam([
            'marker-squad-space'], defaultValue=False, disabledValue=False)
        self.markerSquadNumberStyle = OptionsParam([
            'marker-squad-number-style'], list(_MARKER_NUMBER_FORMAT_OPTIONS),
            defaultValue=MarkerNumberFormat.MIXED_STAR,
            disabledValue=MarkerNumberFormat.MIXED_STAR)
        self.markerLastAlivePlain = BooleanParam([
            'marker-last-alive-plain'], defaultValue=True, disabledValue=False)
        self.squadPingColorEnabled = BooleanParam([
            'squad-ping-color-enabled'], defaultValue=True, disabledValue=False)
        self.enemySquadColorsPanel = BooleanParam([
            'enemy-squad-colors-panel'], defaultValue=True, disabledValue=False)
        self.enemySquadColorsLastAlivePlain = BooleanParam([
            'enemy-squad-colors-last-alive-plain'], defaultValue=True, disabledValue=False)
        self.killLogOnAlt = BooleanParam([
            'kill-log-on-alt'], defaultValue=False, disabledValue=False)
        self.killLogSquadKills = BooleanParam([
            'kill-log-squad-kills'], defaultValue=False, disabledValue=False)
        self.squadReadyButton = BooleanParam([
            'squad-ready-button'], defaultValue=True, disabledValue=False)
        self.squadReadyOneClick = BooleanParam([
            'squad-ready-one-click'], defaultValue=False, disabledValue=False)
        self.squadAutoStart = BooleanParam([
            'squad-auto-start'], defaultValue=False, disabledValue=False)
        # Zugfarben einstellbar: enemySquadColor1 .. enemySquadColor7
        for number, hexColor in enumerate(DEFAULT_SQUAD_COLORS, 1):
            setattr(self, 'enemySquadColor%d' % number, ColorParam([
                'enemy-squad-color-%d' % number], defaultValue=_hexToTuple(hexColor)))
        self.thorbenIstSalty = BooleanParam([
            'thorben-ist-salty'], defaultValue=False, disabledValue=False)

    @staticmethod
    def items():
        return PARAM_REGISTRY.items()


g_configParams = ConfigParams()
