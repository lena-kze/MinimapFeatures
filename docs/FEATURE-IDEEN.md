# Feature-Ideen

Gesammelte Ideen für den Minimap-Mod, die noch umgesetzt werden sollen.

## Minimap-Pings anders färben (notiert am 10.12.2026)

**Status:** 1.3.0 (10.12.2026) stürzte im Gefecht ab und wurde nie veröffentlicht, 1.3.1 ohne Ping-Farben.
Neu umgesetzt in 1.3.2 (11.12.2026) mit fest eingebauter blauer Variante, Details siehe "Umsetzung" unten.
Vorschau: `docs/ping-farben-vorschau.png`.

**Worum es geht:**
Wenn man auf die Minimap klickt, wird ein Ping gesetzt (das Dreieck). Diese Pings sollen
sich farblich anpassen lassen.

**Kernidee:** Die eigenen Markierungen sollen eine **andere Farbe** haben als die vom Team, damit man
auf einen Blick sieht, welcher Ping von einem selbst kommt und welcher von den Verbündeten.

**Konkret gewünscht:**
- **Minimap-Marker:** Die Markierungen auf der Minimap sollen z. B. **blau** sein statt der Standardfarbe.
  - Vermutung: Die Marker-Texturen sind fest in den Flash-Dateien (SWF/Scaleform) eingebacken.
    Dann müssen **eigene Texturen** erstellt werden (blaue Varianten) und ersetzt oder zusätzlich geladen werden.
  - Ansatzpunkt: `orig/battle.swf` bzw. `patch_work/battle.swf` mit FFDec öffnen, Package
    `net.wg.gui.battle.views.minimap` (wie in `docs/GUI-ANLEITUNG.md` beschrieben), dort die Ping-/Klick-Marker suchen.
- **Beacon in der Spielwelt:** Der Lichtstreifen bzw. die Säule, die in der 3D-Welt an der Stelle erscheint,
  wo man den Punkt gesetzt hat, soll ebenfalls blau (bzw. in der gewählten Farbe) sein.
  - Klären: Ist das ein Effekt, ein Modell oder eine Textur (z. B. in `res/` oder in den `.pkg`-Paketen)? Lässt sich die Farbe per Python ändern?
- **Standardfarbe:** Ein helles Aqua bzw. ein Ton **zwischen Cyan und Blau**, also "das Gelb, nur in Blau".
  Gleiche Helligkeit und Optik wie der bisherige gelbe Marker, nur der Farbton verschoben.
  - Vorschlag als Startwert: `#2EC4FF` (Alternativen zum Vergleichen: `#33D6FF` etwas cyaniger, `#1EA8FF` etwas blauer).
    Im Spiel gegen den Minimap-Hintergrund testen und ggf. nachjustieren.
- **Einstellbar:** Die Farbe soll wählbar sein, nicht nur fest blau.
- **Einstellung im Garagenmenü:** Die Option soll mit ins Einstellungsmenü des Mods in der Garage
  (Farbauswahl für eigene Pings, ggf. getrennt für Minimap-Marker und Beacon in der Spielwelt).

**Weitere Wünsche:**
- Ping-Farbe einstellbar machen, am besten auch **während des Gefechts** (nicht nur über die Config vor dem Spiel).
- Die Pings der **Verbündeten** auf der Minimap gut erkennbar machen, z. B. mit eigener Farbe
  pro Spieler oder als Unterscheidung "eigener Ping" und "Ping eines Verbündeten".
- Optional: Einstellung, ob und wie Verbündeten-Pings angezeigt werden (an/aus, Farbe).

**Offene Fragen für die Umsetzung:**
- Wo im WoT-Client werden die Minimap-Klick-Marker erzeugt? (in `ref/wot-src-2.3.1.5412` nach der
  Minimap-Ping-/Marker-Logik suchen)
- Lässt sich die Farbe des Markers per Python setzen, oder steckt sie fest im Flash/Scaleform-Asset?
- Wie wird die Einstellung im Gefecht geändert: Hotkey, Klick mit Modifier-Taste oder ein kleines Menü?
- Passt das zur bestehenden Anzeige der Zahlen auf der Minimap (gleiches Config-System nutzen)?

### Was mit 1.3.0 schiefging (11.12.2026)

1.3.0 brachte zwei SWFs mit, in denen die Klassen `MarkAttentionEntryUI` und `AttentionMarkerUI` mit dem
experimentellen AS3-Compiler von FFDec neu übersetzt waren (neue Methode `setPingColorMatrix`). Der Client
stürzte damit zweimal ca. 30 s nach Kampfstart hart ab (Access Violation `0xC0000005`, kein Python-Fehler).
Seit September gab es vorher keinen einzigen Absturz im Log. Konsequenz: **Kein neu kompiliertes
ActionScript mehr.** Die Lösung unten verändert nur die Zeitleiste der Grafik.

### Umsetzung (1.3.2)

**Wo die Pings entstehen (Client 2.4.2.1):**
- Linksklick auf die Minimap sendet `ATTENTION_TO_POSITION`. Der Client meldet jeden Ping über
  `feedback.onStaticMarkerAdded(areaID, creatorID, ...)` an zwei Plugins:
  - Minimap: `minimap/plugins.py` → `AreaStaticMarkerPlugin.__addStaticMarker` → Flash-Symbol
    `MarkAttentionEntryUI` (in `gui/flash/minimapEntriesLibrary.swf`, Kinder `animation` und `reply`)
  - Spielwelt: `markers2d/plugins.py` → `AreaStaticMarkerPlugin.__onStaticMarkerAdded` → Flash-Symbol
    `AttentionMarkerUI` (in `gui/flash/battleStaticMarkers.swf`, Kinder `marker` und `greenPoint`)
- Nur diese beiden Stellen erzeugen die Symbole.
- `creatorID` ist die Fahrzeug-ID des Absenders. `arenaDP.isSquadMan(creatorID)` ist nur wahr, wenn der
  Absender im **eigenen** Zug ist (auch für die eigenen Pings, aber nur, solange man selbst im Zug spielt).

**Regel:** Nur Pings des eigenen Zuges werden blau, deine eigenen eingeschlossen. Alle anderen Spieler,
auch fremde Züge, bleiben im normalen Gelb. Solo wird nichts eingefärbt.

**Absender zerstört (seit 1.12.1):** Ist der Absender schon zerstört, meldet der Client `creatorID = 0`
(`AdvancedChatComponent._getCommandCreatorVehID`), der Ping blieb deshalb gelb. Der echte Absender steht noch
im Chat-Befehl (`_chatCommands[LOCATION][areaID]` → `command.getSenderVehID()`). Jeder Minimap-Ping schreibt
jetzt eine Zeile ins `game.log` ("Ping ... von Fahrzeug ... -> blau/gelb"). Offen: Lena sah gelbe Pings bei
schnellen Klicks. Falls das auch zu Lebzeiten passiert, zeigt das Log, ob die Mod oder die Flash-Anzeige schuld ist.

**Fest eingebaute blaue Variante:** `tools/build_ping_swfs.py` liest die Original-SWFs aus den
`gui-part*.pkg` und hängt beiden Symbolen ein **zweites Bild** an: dieselben Grafik-Objekte, nur mit einem
`ColorMatrixFilter` im Zeitleisten-Tag (PlaceObject3). Die Matrix bildet das Original-Orange (`#E0760A`)
exakt auf Aqua-Blau `#2EC4FF` ab, Weiß bleibt Weiß, Schwarz bleibt Schwarz. Das Skript prüft, dass außer
diesen zwei Symbolen nichts geändert ist (alle DoABC-Tags byte-gleich, Bild 1 unverändert).

**Umschalten zur Laufzeit:** `core/ping_colors.py` ruft nach dem Original-Handler die eingebaute
Flash-Methode `gotoAndStop(1)` (gelb) oder `gotoAndStop(2)` (blau) auf. **Jeder** Attention-Ping wird
gestoppt, auch die gelben und auch bei ausgeschaltetem Feature, sonst würde die Zeitleiste zwischen beiden
Bildern wechseln. Fehler beim Ermitteln des Zuges führen deshalb immer zu Bild 1.

**Einstellungen (Garage, ModsSettingsAPI, Abschnitt "Zug-Pings in Blau"):**
- "Zug-Pings blau anzeigen" (an/aus, Standard an). Kein Farbwähler, die Farbe ist fest eingebaut.
- Änderungen gelten ab dem nächsten Ping, also auch mitten im Gefecht.

**Alles steckt in der Mod:** Die Spieldateien (`res/packages/*.pkg`) werden nicht verändert. Die .wotmod
bringt eigene Kopien der zwei SWFs mit, die der Client beim Laden der Mod statt der Originale nutzt.
Mod entfernen = Originalzustand.

**Dateien:**
- `modsrc/altminimapvehiclenames/core/ping_colors.py`: Patch + Bildwahl
- `modsrc/res/gui/flash/*.swf`: SWFs mit blauem zweiten Bild (werden mit in die .wotmod gepackt)
- `tools/build_ping_swfs.py` + `tools/swf_tags.py`: erzeugen die SWFs (kein FFDec nötig)
- `tools/test_ping_colors.py`: Tests

**Testversion:** In `ping_colors.py` `TEST_OWN_PINGS_BLUE = True` setzen und bauen: Dann werden auch eigene
Solo-Pings blau (zum Prüfen im Trainingsraum). Für Releases immer `False` (ein Test prüft das).

**Wichtig nach WoT-Updates:** Die mitgelieferten SWFs ersetzen die Originale des Clients. Nach einem
Client-Update `py -3 tools\build_ping_swfs.py` ausführen und neu bauen, sonst können veraltete SWFs
mitkommen. Das Skript bricht ab, wenn sich der Aufbau der Symbole geändert hat.

## Zug: automatisch bereit + ins Gefecht (notiert am 13.12.2026)

**Status:** umgesetzt in 1.5.0 (Option `squad-ready-one-click`, Standard aus).

**Wunsch:** Als Zugführerin nur **einmal** auf den Gefechts-Button klicken statt
erst „Bereit“ und dann „Gefecht“.

- Eigene Option in den Garagen-Einstellungen, zusätzlich zum Bereit-Button
  zuschaltbar (Standard noch offen).
- Greift **nur**, wenn beide Zugmitglieder schon bereit sind.
  Dann soll ein Klick: mich bereit melden und direkt danach das Gefecht starten.
- Ist noch jemand nicht bereit, bleibt es beim normalen Verhalten aus 1.4.0
  (Klick = nur bereit melden).

**Technische Notizen (Stand 1.4.0):**
- Bereit melden: `IPlatoonController.togglePlayerReadyAction()`
  (Server-Anfrage `setReady`, danach 5 s Sperre für erneutes Umschalten;
  die Sperre soll bleiben).
- Gefecht erst starten, wenn der Server das Bereitsein bestätigt hat
  (Callback/Unit-Event abwarten), sonst lehnt die Validierung ab.
- Prüfen: alle anderen belegten Slots `isReady`, nicht in der Warteschlange.
- Offen: Was passiert, wenn ein Mitglied genau in dem Moment auf
  „Nicht bereit“ geht? (Dann nur bereit melden, kein Start.)
- Offen: Soll das auch mit nur einem Zugmitglied (2er-Zug) gelten?

### Variante: Auto-Start, sobald alle bereit sind (notiert am 13.12.2026)

**Status:** umgesetzt in 1.5.0 (Option `squad-auto-start`, Standard aus, nur im Einstellungsmenü).
Entschieden: startet erst, wenn ich selbst bereit bin; sofort ohne Countdown; gilt auch im 2er-Zug.
Nach Abbruch der Suche startet es erst wieder, wenn zwischendurch jemand nicht bereit war.

**Wunsch:** Ein Haken, mit dem das Gefecht automatisch startet, sobald alle im
Zug bereit sind, ohne dass ich überhaupt noch klicken muss.

- Einstellbar über die Garagen-Einstellungen (Mod-Menü).
- Zusätzlich vielleicht ein kleiner Haken direkt in der Garage (z. B. neben dem
  Gefechts-Button), um es pro Sitzung schnell an/aus zu machen.
  Hinweis: Ein Haken direkt in der Garage braucht ein eigenes UI-Element in der
  Gameface-Oberfläche. Das ist deutlich aufwendiger als ein Eintrag im
  Einstellungsmenü, eventuell nur über ein kleines eigenes Fenster/Overlay lösbar.
- Ablauf: Zugführerin meldet sich bereit (oder ist es schon) -> Mod beobachtet
  den Zug -> sobald alle belegten Slots bereit sind -> Gefecht starten.

**Offen:**
- Soll ich selbst auch automatisch bereit gehen, oder startet es erst, wenn ich
  manuell bereit bin? (Vorschlag: erst, wenn ich bereit bin, damit nichts
  ungewollt losgeht.)
- Kurze Verzögerung/Abbruchmöglichkeit vor dem Start (z. B. 1–2 s mit Hinweis)?
- Was, wenn jemand im Zug das Fahrzeug wechselt oder kurz „Nicht bereit“ geht?
- Haken in der Garage pro Sitzung oder dauerhaft gespeichert?

## Gegnerische Züge farbig + Zugnummern ab 4 (20.12.2026)

**Status 1.8.0:** Minimap-Faerbung der Beschriftung ENTFERNT (ging im Spiel nicht zuverlaessig; Lena: "komplett aus dem Code entfernen"). Zugfarben nur noch in der Spielerliste (`enemy-squad-colors-panel`), Standard-Reihenfolge 1 Blau, 2 Gruen, 3 Gelb, 4 Rosa, 5 Orange, 6 Violett, 7 Tuerkis. Neu: `enemy-squad-colors-last-alive-plain` (Standard an) - lebt aus einem Zug nur noch einer, wird er normal angezeigt. Zugnummern ab 4 im Spiel bestaetigt; die kleinen Ziffern sitzen leicht tief (laut Lena nicht schlimm). Historisch: **Status 1.6.0**, Optionen `enemy-squad-colors-minimap` und `enemy-squad-colors-panel` (beide Standard an, getrennt schaltbar). Spielerliste im Spiel bestätigt (21.12.2026); Minimap per Zusatzbildern ging NICHT (Textfelder werden vom Spiel per Skript verändert, Flash ignoriert dann Zeitleisten-Filter) -> Minimap-Färbung jetzt im Flash-Modul, Bildnummer nur noch Markierung. Tote Spieler in der Liste ungetönt.

- Zugnummern: Die Minimap-Schrift ($FieldFont) hat nur ¹²³. Ab 4 (und 0) kleine Ziffern per
  `<font size="7">`. Jede solche Ausgabe steht im game.log ("Zugnummer ...").
  **Im Spiel noch nicht bestätigt** – Lena testet mit einem 4er-Zug.
- Zugfarben Minimap: 7 Farben (core/squad_colors.py), Zug n -> Farbe (n-1) mod 7.
  Symbol VehicleEntry in minimapEntriesLibrary.swf hat 8 Bilder (1 = Original, 2-8 = Farben,
  ColorMatrix auf beiden Beschriftungen, vorhandener Schatten bleibt). Die Mod stoppt jedes
  Fahrzeug-Symbol per gotoAndStop. Log: "Zugfarbe: Fahrzeug ...".
- Spielerliste (Hintergrund je Zug in derselben Farbe): eigenes Flash-Modul
  minimapFeaturesBattle.swf (flashsrc/, tools/build_flash.py, Apache Flex SDK 4.16.1 lokal in
  tools/flexsdk). Muster wie "OldSkool Players Panel API": unsichtbares Fenster haengt eine
  Komponente an die Gefechtsseite. Gefaerbt werden nur die vorhandenen Hintergrund-Grafiken
  (ColorTransform, 50 % Zugfarbe); nichts wird ersetzt oder hinzugefuegt. Log: "Spielerliste: ...".
  **Im Spiel noch nicht bestätigt.**
- Farben einstellbar seit 1.7.0: 7 Farbwaehler (enemy-squad-color-1..7), gelten fuer Minimap und
  Spielerliste gleich (beide Faerbungen laufen ueber das Flash-Modul).
## Zugnummer in den Overhead-Markern (1.9.0)

**Status:** umgesetzt in 1.9.0, von Lena im Spiel bestätigt. Seit 1.10.0 (Config V20) hat der Marker eigene Einstellungen: `marker-mark-enemy-squads`, `marker-squad-mark`, `marker-squad-position`, `marker-squad-space`, `marker-squad-number-style`.

- Technik: `core/vehicle_markers.py` haengt sich an `VehicleMarkerPlugin._setVehicleInfoMarker` (Python, keine Spieldatei veraendert). Die Nummer kommt an den Fahrzeugnamen. Ist nur der Spielername sichtbar, kommt sie an den Spielernamen. Ist keins von beiden sichtbar, kommt sie nirgends hin. Welche Felder sichtbar sind, liest die Mod aus den Marker-Einstellungen des Spiels (`enemy`/`dead`, `markerBase*`/`markerAlt*`).
- Bei Alt, Abschuss oder geaenderten Marker-Einstellungen werden die Infos neu gesendet. Das passiert nur, wenn sich das beschriftete Feld aendert.
- Format (`core.markerLabel`): bis 1.9.2 von der Minimap übernommen. Seit 1.10.0 getrennt und gleich aufgebaut wie die Minimap (Wunsch von Lena): Art (Stern/Zugnummer), Position, Leerzeichen, Darstellung. Die Minimap hat dafür `minimap-squad-mark`, `minimap-squad-position`, `minimap-squad-space` und `minimap-squad-number-style` (die alte Checkbox "normale Größe" steckt jetzt im Dropdown).
- Der Marker-Text ist kein HTML. Die Marker-Schrift ZurichCond hat nur die Hochzahlen 1-3 (geprueft in fonts_sd.swf; nur Tahoma hat 0 und 4-9). Daher gibt es eine Auswahl fuer Zugnummern ab 4: normal, [ ], alle [ ] oder Stern. Standard seit 1.9.1 ist der Stern (Wunsch von Lena); Config V19 stellt den 1.9.0-Standard "mixed-normal" einmalig um.
- Normale Ziffern bekommen immer ein Leerzeichen, sonst liefe die Zahl in den Namen hinein ("T-345"). Seit 1.10.0 gilt das auch auf der Minimap.
- Seit 1.11.0 (Config V21): Standard ist auf der Minimap und im Marker die Zugnummer hinten ohne Leerzeichen statt Stern (Wunsch von Lena). Die Migration stellt nur Bereiche um, die noch komplett auf dem alten Stern-Standard standen.
- Seit 1.11.0 `marker-last-alive-plain` (Standard an): leben aus einem Zug weniger als zwei, verschwindet die Markierung des ganzen Zuges live aus den Markern. Technik: Zustand `PLAIN` in `vehicle_markers.py`; nach jedem Abschuss werden alle Marker geprüft und nur geänderte neu gesendet. Im Spiel noch nicht angesehen.
- Seit 1.12.0 (Config V22) dasselbe für die Minimap: `minimap-last-alive-plain` (Standard an). Technik: `core/__init__.py` prüft nach `invalidateVehicleStatus` (Abschuss), `updateVehiclesInfo` und `addVehicleInfo` des Minimap-Plugins alle gegnerischen Züge und sendet nur geänderte Einträge neu. Der letzte Überlebende zählt dann wie ein normaler Gegner, auch bei "Bei ALT nicht ausblenden" und "Markierung auch ohne Namen".

## Einstellungsmenü in Bereichen (1.10.0)

**Status:** umgesetzt in 1.10.0, im Spiel noch nicht angesehen.

- Eine Spalte, Bereiche mit Überschrift: Minimap: Namen / Minimap: Gegnerische Züge / Overhead-Marker: Gegnerische Züge / Spielerliste: Zugfarben / Zug-Pings / Garage: Bereit-Button / Login-Server.
- Tooltips locker und kurz, mit "du" (Lenas Wahl). EN-Texte im gleichen Ton.
- Migration V19 -> V20 übernimmt die alten Werte so, dass Minimap und Marker gleich aussehen wie vorher. Das alte Leerzeichen galt nur für Zugnummern, deshalb wird es bei Stern-Einstellungen nicht übernommen.

## Tötungslog nur bei ALT (seit 1.13.0)

- Option `kill-log-on-alt` (Config V23, Standard aus): Der Log rechts über der Minimap ist nur zu sehen, solange ALT gedrückt ist. Lena wollte ausdrücklich die Original-Anzeigedauer (12 s + 3 s Ausblenden) und kein Nachholen älterer Abschüsse.
- Technik: `core/kill_log.py` schaltet nur die Sichtbarkeit der Komponente `battlePlayerMessages` um, Flash lässt die Meldungen unsichtbar weiterlaufen. Angesetzt wird an `as_setComponentsVisibilityS`/`as_getComponentsVisibilityS` der `SharedPage`, damit Tab, Killcam und Ladebildschirm des Spiels weiter stimmen.
- In derselben Komponente stehen auch andere Meldungen (Treffer auf Verbündete, Artillerie-/Fliegerschlag bereit oder eingesetzt). Die verschwinden mit.
- Andere Mods (Stand 26.12.2026): Keine der lesbaren Mods im Ordner fasst diese Komponente an. Spam Protector und Aslains Chat-Filter sind geschützt, laut ihren Einstellungstexten geht es dort um Pings und Chat.
- Chat-Kommandos links ausblenden: bewusst NICHT umgesetzt, das macht schon der Spam Protector (`ignoreChatCommands`).

## Tötungslog: Kills des Zuges trotzdem zeigen (seit 1.14.0)

- Option `kill-log-squad-kills` (Config V24, Standard aus), wirkt nur zusammen mit `kill-log-on-alt`: Ohne ALT stehen nur Kills der Zugmitglieder an Gegnern im Log, mit ALT die normale Liste. Lena will damit gratulieren können und hat „Zugmitglieder“ gewählt (nicht Freundesliste). Seit 1.14.1 zählen auch die eigenen Kills dazu (`SELF_ENEMY`), auch ohne Zug.
- Das Spiel kann seinen Log nicht filtern, nur ganz zeigen oder verstecken. Deshalb legt `flashsrc/src/minimapfeatures/SquadKillLog.as` (im eigenen `minimapFeaturesBattle.swf`) eine zweite Liste aus derselben Spielklasse an dieselbe Stelle. Position wie `BaseBattlePage.playerMessageListPositionUpdate`.
- `core/kill_log.py` liest mit, was das Spiel bei einem passenden Kill (`DEATH_…`, `ALLY_ENEMY`, `isSquadMan`) an seine Liste schickt, und gibt dasselbe an die zweite Liste weiter.
- Zum Nachsehen in `game.log`: „Toetungslog, Flash: Liste fuer Zug-Kills bereit“ und „Toetungslog: eigener oder Zug-Kill“.
