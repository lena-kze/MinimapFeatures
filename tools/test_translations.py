"""
Parity-Test der Uebersetzungsdateien (DE/EN) fuer AltMinimapVehiclenames.

Prueft:
  - Beide JSON-Dateien sind gueltiges JSON.
  - Jeder Token aus translations_de.json existiert in translations_en.json und
    umgekehrt (keine fehlenden, keine ueberzaehligen Keys).
  - Alle Token-Werte sind nicht leer (nur Label-Tokens duerfen leer sein).
  - Alle Token-Namen, die im Code (TranslationElement) verwendet werden,
    sind in beiden Sprachdateien vorhanden.
"""
import json
import os
import re
import sys

PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
TRANS_DIR = os.path.join(PROJ, "modsrc", "res", "gui",
                         "altminimapvehiclenames", "translations")
TOKENS_PY = os.path.join(PROJ, "modsrc", "altminimapvehiclenames",
                         "settings", "translations.py")

# Label-Tokens, die bewusst leer sein duerfen (verschachtelte Ueberschriften).
ALLOWED_EMPTY = set()

fails = []


def check(name, cond):
    print("PASS - " + name if cond else "FAIL - " + name)
    if not cond:
        fails.append(name)


def load_language(name):
    with open(os.path.join(TRANS_DIR, name), "r", encoding="utf-8") as f:
        return json.load(f)


de = load_language("translations_de.json")
en = load_language("translations_en.json")
check("translations_de.json: gueltiges JSON, %d Tokens" % len(de), isinstance(de, dict))
check("translations_en.json: gueltiges JSON, %d Tokens" % len(en), isinstance(en, dict))

check("Key-Menge DE == EN", set(de.keys()) == set(en.keys()))
check("Keine fehlenden Keys in EN", set(de) - set(en) == set())
check("Keine ueberzaehligen Keys in DE", set(en) - set(de) == set())

empty_de = [k for k, v in de.items() if not v]
empty_en = [k for k, v in en.items() if not v]
check("Leere DE-Tokens nur erlaubte Labels",
      set(empty_de) <= ALLOWED_EMPTY)
check("Leere EN-Tokens nur erlaubte Labels",
      set(empty_en) <= ALLOWED_EMPTY)

# Token-Namen im Code pruefen.
code = open(TOKENS_PY, "r").read()
used_tokens = set(re.findall(r"TranslationElement\('([^']+)'\)", code))
check("Code-Tokens in DE vorhanden", used_tokens <= set(de))
check("Code-Tokens in EN vorhanden", used_tokens <= set(en))

# Konkrete Kernwerte.
check("modname DE", de.get("modname") == "Minimap Features")
check("option.hide-on-alt DE == 'Bei ALT verstecken'",
      de.get("option.hide-on-alt") == "Bei ALT verstecken")
check("option.hide-on-alt EN == 'Hide on ALT'",
      en.get("option.hide-on-alt") == "Hide on ALT")
check("option.show-on-alt DE == 'Nur bei ALT'",
      de.get("option.show-on-alt") == "Nur bei ALT")
check("option.show-on-alt EN == 'Only on ALT'",
      en.get("option.show-on-alt") == "Only on ALT")
check("option.username DE == 'Username'", de.get("option.username") == "Username")
check("option.vehicle DE == 'Fahrzeugbezeichnung'",
      de.get("option.vehicle") == "Fahrzeugbezeichnung")
check("option.username EN == 'Username'", en.get("option.username") == "Username")
check("option.vehicle EN == 'Vehicle'", en.get("option.vehicle") == "Vehicle")
check("credits DE", de.get("credits.label") == "Von Lena_Kze in Deutschland gemacht. <3")
check("mark-enemy-squads DE", de.get("mark-enemy-squads.header") == "Gegnerische Züge auf der Minimap markieren")

# Optionstexte der Dropdowns (Option(..., 'key')) muessen in beiden Sprachen da sein.
PARAMS_PY = os.path.join(PROJ, "modsrc", "altminimapvehiclenames", "settings", "config_param.py")
option_keys = set(re.findall(r"Option\([^)]*'([a-z0-9.-]+)'\)", open(PARAMS_PY, "r").read()))
check("Optionstexte gefunden (%d)" % len(option_keys), len(option_keys) == 19)
check("Optionstexte in DE vorhanden", option_keys <= set(de))
check("Optionstexte in EN vorhanden", option_keys <= set(en))

# Minimap und Marker: gleich aufgebaute Einstellungen
for part in ("squad-mark", "squad-position", "squad-space", "squad-number-style", "last-alive-plain"):
    check("Minimap/Marker gleiche Ueberschrift: %s" % part,
          de.get("minimap-%s.header" % part) == de.get("marker-%s.header" % part)
          and en.get("minimap-%s.header" % part) == en.get("marker-%s.header" % part))
check("Bereichs-Ueberschriften DE",
      [de.get(k) for k in ("minimap-names.label", "minimap-squads.label", "marker-squads.label",
                           "panel-colors.label", "ping-settings.label", "kill-log.label", "ready-settings.label",
                           "server-settings.label")]
      == ["Minimap: Namen", "Minimap: Gegnerische Züge", "Overhead-Marker: Gegnerische Züge",
          "Spielerliste: Zugfarben", "Zug-Pings", "Tötungslog", "Garage: Bereit-Button", "Login-Server"])
check("Alte Tokens entfernt",
      not [k for k in de if k.startswith(("star-position.", "platoon-number.", "enemy-squad-star-position",
                                           "enemy-squad-number-normal-size", "enemy-squad-marker-space",
                                           "enemy-squad-numbers-in-markers", "enemy-squad-marker-number-format",
                                           "enemy-settings", "ally-settings", "squad-settings"))])

print("")
if fails:
    print("FEHLGESCHLAGEN: %d" % len(fails))
    sys.exit(1)
print("Alle Tests bestanden.")
sys.exit(0)
