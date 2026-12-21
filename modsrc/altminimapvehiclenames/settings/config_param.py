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


class MarkerNumberFormat(object):
    # Zugnummer in den Overhead-Markern (Marker-Text kann kein HTML)
    MIXED_NORMAL = 'mixed-normal'      # 1-3 hochgestellt, ab 4 normale Ziffer
    MIXED_BRACKETS = 'mixed-brackets'  # 1-3 hochgestellt, ab 4 in [ ]
    BRACKETS = 'brackets'              # alle in [ ]
    MIXED_STAR = 'mixed-star'          # 1-3 hochgestellt, ab 4 ein Stern


class SquadNumberStyle(object):
    MIXED = 'mixed'   # 1-3 hochgestellt, ab 4 kleine Ziffern
    SMALL = 'small'   # alle Ziffern klein


class EnemySquadStarPosition(object):
    BEFORE = 'before'
    BOTH = 'both'
    AFTER = 'after'
    NUMBER_BEFORE = 'number-before'
    NUMBER_BOTH = 'number-both'
    NUMBER_AFTER = 'number-after'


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

_SQUAD_NUMBER_STYLE_OPTIONS = [
    Option(SquadNumberStyle.MIXED, 0, 'number-style.option.mixed'),
    Option(SquadNumberStyle.SMALL, 1, 'number-style.option.small'),
]
_MARKER_NUMBER_FORMAT_OPTIONS = [
    Option(MarkerNumberFormat.MIXED_NORMAL, 0, 'marker-number-format.option.mixed-normal'),
    Option(MarkerNumberFormat.MIXED_BRACKETS, 1, 'marker-number-format.option.mixed-brackets'),
    Option(MarkerNumberFormat.BRACKETS, 2, 'marker-number-format.option.brackets'),
    Option(MarkerNumberFormat.MIXED_STAR, 3, 'marker-number-format.option.mixed-star'),
]
_ENEMY_SQUAD_STAR_OPTIONS = [
    Option(EnemySquadStarPosition.BEFORE, 0, 'star-position.option.before'),
    Option(EnemySquadStarPosition.BOTH, 1, 'star-position.option.both'),
    Option(EnemySquadStarPosition.AFTER, 2, 'star-position.option.after'),
    Option(EnemySquadStarPosition.NUMBER_BEFORE, 3, 'platoon-number.option.before'),
    Option(EnemySquadStarPosition.NUMBER_BOTH, 4, 'platoon-number.option.both'),
    Option(EnemySquadStarPosition.NUMBER_AFTER, 5, 'platoon-number.option.after'),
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
        self.enemySquadStarPosition = OptionsParam([
            'enemy-squad-star-position'], list(_ENEMY_SQUAD_STAR_OPTIONS),
            defaultValue=EnemySquadStarPosition.AFTER,
            disabledValue=EnemySquadStarPosition.AFTER)
        self.enemySquadStarOnly = BooleanParam([
            'enemy-squad-star-only'], defaultValue=False, disabledValue=False)
        self.enemySquadKeepVisibleOnAlt = BooleanParam([
            'enemy-squad-keep-visible-on-alt'], defaultValue=False, disabledValue=False)
        self.enemySquadNumberNormalSize = BooleanParam([
            'enemy-squad-number-normal-size'], defaultValue=False, disabledValue=False)
        self.enemySquadMarkerSpace = BooleanParam([
            'enemy-squad-marker-space'], defaultValue=False, disabledValue=False)
        self.squadPingColorEnabled = BooleanParam([
            'squad-ping-color-enabled'], defaultValue=True, disabledValue=False)
        self.enemySquadNumberStyle = OptionsParam([
            'enemy-squad-number-style'], list(_SQUAD_NUMBER_STYLE_OPTIONS),
            defaultValue=SquadNumberStyle.MIXED,
            disabledValue=SquadNumberStyle.MIXED)
        self.enemySquadNumbersInMarkers = BooleanParam([
            'enemy-squad-numbers-in-markers'], defaultValue=True, disabledValue=False)
        self.enemySquadMarkerNumberFormat = OptionsParam([
            'enemy-squad-marker-number-format'], list(_MARKER_NUMBER_FORMAT_OPTIONS),
            defaultValue=MarkerNumberFormat.MIXED_NORMAL,
            disabledValue=MarkerNumberFormat.MIXED_NORMAL)
        self.enemySquadColorsPanel = BooleanParam([
            'enemy-squad-colors-panel'], defaultValue=True, disabledValue=False)
        self.enemySquadColorsLastAlivePlain = BooleanParam([
            'enemy-squad-colors-last-alive-plain'], defaultValue=True, disabledValue=False)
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
