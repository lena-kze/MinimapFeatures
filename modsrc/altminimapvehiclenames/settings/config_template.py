CONFIG_TEMPLATE = '''{
    // To generate default config, delete config file and launch a game again

    // Global features toggle
    // Valid values: true/false (default: true)
    //
    // When set to false, it globally disables all features of this mod.
    "enabled": %(enabled)s,

    // Valid values: ["show-on-alt", "hide-on-alt", "always", "never"]
    // Default value: "hide-on-alt"
    //
    // Controls display of enemy vehicle names:
    // - "show-on-alt"  - visible only while ALT is pressed,
    // - "hide-on-alt"  - visible, hidden while ALT is pressed,
    // - "always"       - always visible,
    // - "never"        - never visible.
    "enemy-names": %(enemy-names)s,

    // Valid values: ["show-on-alt", "hide-on-alt", "always", "never"]
    // Default value: "show-on-alt"
    //
    // Controls display of ally vehicle names:
    // - "show-on-alt"  - visible only while ALT is pressed,
    // - "hide-on-alt"  - visible, hidden while ALT is pressed,
    // - "always"       - always visible,
    // - "never"        - never visible.
    "ally-names": %(ally-names)s,

    // Valid values: ["show-on-alt", "hide-on-alt", "always", "never"]
    // Default value: "always"
    //
    // Controls display of your own squad (platoon) member names:
    // - "show-on-alt"  - visible only while ALT is pressed,
    // - "hide-on-alt"  - visible, hidden while ALT is pressed,
    // - "always"       - always visible,
    // - "never"        - never visible.
    "squad-names": %(squad-names)s,

    // Valid values: ["username", "vehicle"]
    // Default value: "username"
    //
    // Name shown for your own squad members while ALT is NOT pressed:
    // - "username"  - player name,
    // - "vehicle"   - vehicle name.
    "squad-names-no-alt": %(squad-names-no-alt)s,

    // Valid values: ["username", "vehicle"]
    // Default value: "vehicle"
    //
    // Name shown for your own squad members while ALT is pressed:
    // - "username"  - player name,
    // - "vehicle"   - vehicle name.
    "squad-names-alt": %(squad-names-alt)s,

    // Valid values: true/false (default: true)
    // Mark detected enemy platoon members with a star or a platoon number,
    // according to the marker-position setting below.
    "mark-enemy-squads": %(mark-enemy-squads)s,

    // Valid values: ["before", "both", "after", "number-before",
    // "number-both", "number-after"] (default: "after")
    // Controls marker type and position on enemy platoon vehicle names.
    "enemy-squad-star-position": %(enemy-squad-star-position)s,

    // Valid values: true/false (default: false)
    //
    // Keeps the selected enemy platoon marker visible on the minimap even
    // while the enemy vehicle names are hidden by the enemy-names mode (only
    // relevant for "show-on-alt"/"hide-on-alt"). Requires "mark-enemy-squads".
    "enemy-squad-star-only": %(enemy-squad-star-only)s,

    // Valid values: true/false (default: false)
    // When true, detected enemy platoon member labels are not hidden by ALT
    // while "enemy-names" is set to "hide-on-alt".
    "enemy-squad-keep-visible-on-alt": %(enemy-squad-keep-visible-on-alt)s,

    // Valid values: true/false (default: false)
    // When true, platoon-number markers use normal-size digits instead of
    // superscript digits.
    "enemy-squad-number-normal-size": %(enemy-squad-number-normal-size)s,

    // Valid values: true/false (default: false)
    // When true, a space is inserted between a platoon-number marker and the
    // vehicle name (e.g. "2 Name", "2 Name 2", "Name 2").
    "enemy-squad-marker-space": %(enemy-squad-marker-space)s,

    // Valid values: true/false (default: true)
    // While you play in a platoon, pings (left click on the minimap) of your
    // own platoon - including your own - are shown in aqua blue, on the
    // minimap and in the battle world. Pings of all other players keep the
    // default yellow. Without a platoon nothing is recolored.
    "squad-ping-color-enabled": %(squad-ping-color-enabled)s,

    // Valid values: true/false (default: true)
    // Garage: As platoon commander who is not ready yet, the big button at the
    // top shows "Ready" instead of a greyed out "Battle". Clicking it only sets
    // you ready (no battle start). Once you are ready it shows "Battle" again.
    "squad-ready-button": %(squad-ready-button)s,

    // Platoon commander: if all other members are already ready, one click on
    // "Ready" sets you ready and starts the battle right away.
    // Requires "squad-ready-button".
    "squad-ready-one-click": %(squad-ready-one-click)s,

    // Platoon commander: once you are ready, the battle starts automatically as
    // soon as all other members are ready too.
    "squad-auto-start": %(squad-auto-start)s,

    // Valid values: true/false (default: true)
    // Every enemy platoon gets its own color. Players panel: the row background
    // of living platoon members is tinted in the platoon color. Destroyed players keep the normal look.
    "enemy-squad-colors-panel": %(enemy-squad-colors-panel)s,

    // Valid values: true/false (default: true)
    // Players panel: when only one member of an enemy platoon is still alive,
    // that player is shown normally (no platoon color).
    "enemy-squad-colors-last-alive-plain": %(enemy-squad-colors-last-alive-plain)s,

    // Valid values: [R, G, B] with 0-255 each.
    // Colors of enemy platoons 1-7 (platoon 8 uses color 1 again, and so on).
    // Default: 1 blue, 2 green, 3 yellow, 4 pink, 5 orange, 6 violet, 7 turquoise.
    // Used for the players panel.
    "enemy-squad-color-1": %(enemy-squad-color-1)s,
    "enemy-squad-color-2": %(enemy-squad-color-2)s,
    "enemy-squad-color-3": %(enemy-squad-color-3)s,
    "enemy-squad-color-4": %(enemy-squad-color-4)s,
    "enemy-squad-color-5": %(enemy-squad-color-5)s,
    "enemy-squad-color-6": %(enemy-squad-color-6)s,
    "enemy-squad-color-7": %(enemy-squad-color-7)s,

    // Valid values: ["mixed", "small"] (default: "mixed")
    // How superscript platoon numbers are drawn: "mixed" = 1-3 as superscript
    // characters, 4 and up as small digits; "small" = all digits small.
    "enemy-squad-number-style": %(enemy-squad-number-style)s,

    // Valid values: true/false (default: true)
    // Overhead vehicle markers: enemy platoon members get their platoon number
    // (formatted like on the minimap: position, space, star/number, normal size).
    // It is added to the vehicle name, or to the player name if only that is
    // visible. Nothing is added when the marker shows neither.
    "enemy-squad-numbers-in-markers": %(enemy-squad-numbers-in-markers)s,

    // Valid values: ["mixed-normal", "mixed-brackets", "brackets", "mixed-star"]
    // (default: "mixed-normal")
    // Marker text cannot use small digits; the marker font only has 1-3 as
    // superscript. "mixed-normal" = 1-3 superscript, 4+ as normal digit;
    // "mixed-brackets" = 1-3 superscript, 4+ as [4]; "brackets" = all as [n];
    // "mixed-star" = 1-3 superscript, 4+ as *.
    "enemy-squad-marker-number-format": %(enemy-squad-marker-number-format)s,

    // Valid values: true/false (default: false)
    // "Thorben ist salty": EU3 no longer exists. EU3 is missing from the server
    // list at login and in the garage, the automatic server choice never picks
    // it, and a saved EU3 server is replaced by the automatic choice.
    // Takes effect at next login.
    "thorben-ist-salty": %(thorben-ist-salty)s,

    // DO NOT touch "__version__" field
    "__version__": 18
}
'''
