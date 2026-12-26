# AltMinimapVehiclenames - translations

import json, logging, ResMgr
from helpers import getClientLanguage

_LOGGER = logging.getLogger(__name__)

TRANSLATIONS_MAP = {}
DEFAULT_TRANSLATIONS_MAP = {}
CURRENT_LANGUAGE = 'de'
_TRANSLATION_INSTANCES = []


class Language(object):
    DE = 'de'
    EN = 'en'


_SUPPORTED_LANGUAGES = (Language.DE, Language.EN)


def getSupportedLanguages():
    return _SUPPORTED_LANGUAGES


def _loadLanguage(language):
    section = ResMgr.openSection('gui/altminimapvehiclenames/translations/translations_%s.json' % language)
    if section is None:
        return None
    raw = str(section.asBinary)
    return json.loads(raw, encoding='UTF-8')


def getAvailableLanguage(language):
    if language in _SUPPORTED_LANGUAGES:
        return language
    return Language.DE


def loadTranslations(language=None):
    """Laedt die Uebersetzungen fuer eine Sprache.

    Wird keine Sprache uebergeben, wird zuerst die Sprache aus der
    Config-Datei, danach Deutsch als Fallback verwendet.
    Setzt den Cache aller TranslationElement-Objekte zurueck, damit die
    Settings-Seite in der neuen Sprache gerendert wird.
    """
    global DEFAULT_TRANSLATIONS_MAP, TRANSLATIONS_MAP, CURRENT_LANGUAGE
    if language is None:
        language = getClientLanguage()
    resolved = getAvailableLanguage(language)
    translationsMap = _loadLanguage(resolved)
    if translationsMap is not None:
        TRANSLATIONS_MAP = translationsMap
    else:
        TRANSLATIONS_MAP = {}
    defaultMap = _loadLanguage(Language.DE)
    DEFAULT_TRANSLATIONS_MAP = defaultMap if defaultMap is not None else {}
    CURRENT_LANGUAGE = resolved
    _clearTranslationCache()
    _LOGGER.info('Loaded translations for language "%s".', resolved)


def reloadTranslations(language):
    """Laedt die Uebersetzungen neu; liefert True, wenn sich die Sprache
    tatsaechlich geaendert hat."""
    global CURRENT_LANGUAGE
    resolved = getAvailableLanguage(language)
    if resolved == CURRENT_LANGUAGE:
        return False
    loadTranslations(resolved)
    return True


def _clearTranslationCache():
    for instance in _TRANSLATION_INSTANCES:
        instance.clearCache()


def getTranslation(token):
    value = TRANSLATIONS_MAP.get(token)
    if value is None:
        value = DEFAULT_TRANSLATIONS_MAP.get(token)
    if value is None:
        return token
    if isinstance(value, (list, tuple)):
        value = ''.join(value)
    return value


class TranslationElement(object):
    """Deskriptor, der beim Zugriff den aktuell geladenen Text liefert.

    Der Wert wird gecacht; bei einem Sprachwechsel wird der Cache
    zurueckgesetzt, sodass beim naechsten Zugriff die neue Sprache gilt.
    """

    def __init__(self, tokenName):
        self._tokenName = tokenName
        self._value = None
        _TRANSLATION_INSTANCES.append(self)

    def __get__(self, instance, owner=None):
        if self._value is None:
            self._value = getTranslation(self._tokenName)
        return self._value

    def clearCache(self):
        self._value = None


class Tr(object):
    MODNAME = TranslationElement('modname')
    CHECKED = TranslationElement('checked')
    UNCHECKED = TranslationElement('unchecked')
    DEFAULT_VALUE = TranslationElement('defaultValue')
    MINIMAP_NAMES_LABEL = TranslationElement('minimap-names.label')
    MINIMAP_SQUADS_LABEL = TranslationElement('minimap-squads.label')
    MARKER_SQUADS_LABEL = TranslationElement('marker-squads.label')
    PANEL_COLORS_LABEL = TranslationElement('panel-colors.label')
    MINIMAP_SQUAD_MARK_HEADER = TranslationElement('minimap-squad-mark.header')
    MINIMAP_SQUAD_MARK_BODY = TranslationElement('minimap-squad-mark.body')
    MINIMAP_SQUAD_POSITION_HEADER = TranslationElement('minimap-squad-position.header')
    MINIMAP_SQUAD_POSITION_BODY = TranslationElement('minimap-squad-position.body')
    MINIMAP_SQUAD_SPACE_HEADER = TranslationElement('minimap-squad-space.header')
    MINIMAP_SQUAD_SPACE_BODY = TranslationElement('minimap-squad-space.body')
    MINIMAP_SQUAD_NUMBER_STYLE_HEADER = TranslationElement('minimap-squad-number-style.header')
    MINIMAP_SQUAD_NUMBER_STYLE_BODY = TranslationElement('minimap-squad-number-style.body')
    MARKER_MARK_ENEMY_SQUADS_HEADER = TranslationElement('marker-mark-enemy-squads.header')
    MARKER_MARK_ENEMY_SQUADS_BODY = TranslationElement('marker-mark-enemy-squads.body')
    MARKER_SQUAD_MARK_HEADER = TranslationElement('marker-squad-mark.header')
    MARKER_SQUAD_MARK_BODY = TranslationElement('marker-squad-mark.body')
    MARKER_SQUAD_POSITION_HEADER = TranslationElement('marker-squad-position.header')
    MARKER_SQUAD_POSITION_BODY = TranslationElement('marker-squad-position.body')
    MARKER_SQUAD_SPACE_HEADER = TranslationElement('marker-squad-space.header')
    MARKER_SQUAD_SPACE_BODY = TranslationElement('marker-squad-space.body')
    MARKER_SQUAD_NUMBER_STYLE_HEADER = TranslationElement('marker-squad-number-style.header')
    MARKER_SQUAD_NUMBER_STYLE_BODY = TranslationElement('marker-squad-number-style.body')
    MINIMAP_LAST_ALIVE_PLAIN_HEADER = TranslationElement('minimap-last-alive-plain.header')
    MINIMAP_LAST_ALIVE_PLAIN_BODY = TranslationElement('minimap-last-alive-plain.body')
    MARKER_LAST_ALIVE_PLAIN_HEADER = TranslationElement('marker-last-alive-plain.header')
    MARKER_LAST_ALIVE_PLAIN_BODY = TranslationElement('marker-last-alive-plain.body')
    ENEMY_NAMES_HEADER = TranslationElement('enemy-names.header')
    ENEMY_NAMES_BODY = TranslationElement('enemy-names.body')
    ALLY_NAMES_HEADER = TranslationElement('ally-names.header')
    ALLY_NAMES_BODY = TranslationElement('ally-names.body')
    SQUAD_NAMES_HEADER = TranslationElement('squad-names.header')
    SQUAD_NAMES_BODY = TranslationElement('squad-names.body')
    SQUAD_NAMES_NO_ALT_HEADER = TranslationElement('squad-names-no-alt.header')
    SQUAD_NAMES_NO_ALT_BODY = TranslationElement('squad-names-no-alt.body')
    SQUAD_NAMES_ALT_HEADER = TranslationElement('squad-names-alt.header')
    SQUAD_NAMES_ALT_BODY = TranslationElement('squad-names-alt.body')
    MARK_ENEMY_SQUADS_HEADER = TranslationElement('mark-enemy-squads.header')
    MARK_ENEMY_SQUADS_BODY = TranslationElement('mark-enemy-squads.body')
    ENEMY_SQUAD_STAR_ONLY_HEADER = TranslationElement('enemy-squad-star-only.header')
    ENEMY_SQUAD_STAR_ONLY_BODY = TranslationElement('enemy-squad-star-only.body')
    ENEMY_SQUAD_KEEP_VISIBLE_ON_ALT_HEADER = TranslationElement('enemy-squad-keep-visible-on-alt.header')
    ENEMY_SQUAD_KEEP_VISIBLE_ON_ALT_BODY = TranslationElement('enemy-squad-keep-visible-on-alt.body')
    PING_SETTINGS_LABEL = TranslationElement('ping-settings.label')
    SQUAD_PING_COLOR_ENABLED_HEADER = TranslationElement('squad-ping-color-enabled.header')
    SQUAD_PING_COLOR_ENABLED_BODY = TranslationElement('squad-ping-color-enabled.body')
    KILL_LOG_LABEL = TranslationElement('kill-log.label')
    KILL_LOG_ON_ALT_HEADER = TranslationElement('kill-log-on-alt.header')
    KILL_LOG_ON_ALT_BODY = TranslationElement('kill-log-on-alt.body')
    KILL_LOG_SQUAD_KILLS_HEADER = TranslationElement('kill-log-squad-kills.header')
    KILL_LOG_SQUAD_KILLS_BODY = TranslationElement('kill-log-squad-kills.body')
    READY_SETTINGS_LABEL = TranslationElement('ready-settings.label')
    SERVER_SETTINGS_LABEL = TranslationElement('server-settings.label')
    THORBEN_IST_SALTY_HEADER = TranslationElement('thorben-ist-salty.header')
    THORBEN_IST_SALTY_BODY = TranslationElement('thorben-ist-salty.body')
    SQUAD_READY_BUTTON_HEADER = TranslationElement('squad-ready-button.header')
    SQUAD_READY_BUTTON_BODY = TranslationElement('squad-ready-button.body')
    ENEMY_SQUAD_COLOR_1_HEADER = TranslationElement('enemy-squad-color-1.header')
    ENEMY_SQUAD_COLOR_2_HEADER = TranslationElement('enemy-squad-color-2.header')
    ENEMY_SQUAD_COLOR_3_HEADER = TranslationElement('enemy-squad-color-3.header')
    ENEMY_SQUAD_COLOR_4_HEADER = TranslationElement('enemy-squad-color-4.header')
    ENEMY_SQUAD_COLOR_5_HEADER = TranslationElement('enemy-squad-color-5.header')
    ENEMY_SQUAD_COLOR_6_HEADER = TranslationElement('enemy-squad-color-6.header')
    ENEMY_SQUAD_COLOR_7_HEADER = TranslationElement('enemy-squad-color-7.header')
    ENEMY_SQUAD_COLOR_BODY = TranslationElement('enemy-squad-color.body')
    ENEMY_SQUAD_COLORS_PANEL_HEADER = TranslationElement('enemy-squad-colors-panel.header')
    ENEMY_SQUAD_COLORS_PANEL_BODY = TranslationElement('enemy-squad-colors-panel.body')
    ENEMY_SQUAD_COLORS_LAST_ALIVE_PLAIN_HEADER = TranslationElement('enemy-squad-colors-last-alive-plain.header')
    ENEMY_SQUAD_COLORS_LAST_ALIVE_PLAIN_BODY = TranslationElement('enemy-squad-colors-last-alive-plain.body')
    SQUAD_READY_ONE_CLICK_HEADER = TranslationElement('squad-ready-one-click.header')
    SQUAD_READY_ONE_CLICK_BODY = TranslationElement('squad-ready-one-click.body')
    SQUAD_AUTO_START_HEADER = TranslationElement('squad-auto-start.header')
    SQUAD_AUTO_START_BODY = TranslationElement('squad-auto-start.body')
    OPTION_SHOW_ON_ALT =TranslationElement('option.show-on-alt')
    OPTION_HIDE_ON_ALT = TranslationElement('option.hide-on-alt')
    OPTION_ALWAYS = TranslationElement('option.always')
    OPTION_NEVER = TranslationElement('option.never')
    OPTION_USERNAME = TranslationElement('option.username')
    OPTION_VEHICLE = TranslationElement('option.vehicle')
    CREDITS_LABEL = TranslationElement('credits.label')
