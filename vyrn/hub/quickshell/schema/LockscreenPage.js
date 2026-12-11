.pragma library

// LockscreenPage as data. Generated from the page it replaces.
// Descriptions are written by hand; the inventory carries engineering
// notes, which are not user copy.

var rows = [
    {
        "tab": "",
        "group": "OTHER",
        "key": "",
        "label": "Lock skin",
        "desc": "Reskins the lock and sign-in screens",
        "ctl": "chips",
        "src": "99-vyrn.conf (contents `[Theme]\\nCurrent=vyrn\\n`). Paths overridable by env: VYRN_SDDM_THEMES_DIR, VYRN_SDDM_CONF, VYRN_QYLOCK_THEMES.",
        "opts": [
            "clockwork/orbital",
            "clockwork/tape",
            "<dynamic>",
            "last-of-us",
            "windows_7",
            "pixel-*",
            "R1999*",
            "<any"
        ]
    },
    {
        "tab": "",
        "group": "OTHER",
        "key": "",
        "label": "At sign-in (keyring)",
        "desc": "How the keyring unlocks your saved passwords",
        "ctl": "chips",
        "src": "~/.config/vyrn/keyring.json (mode) and /etc/pam.d/sddm (pam_gnome_keyring). Managed by `vyrn keyring set`; $VYRN_PAM_FILE overrides the PAM path for tests.",
        "opts": [
            "unlock-on-login",
            "never-ask",
            "ask"
        ]
    },
    {
        "tab": "",
        "group": "OTHER",
        "key": "",
        "label": "Browse RyoStore",
        "desc": "Opens the RyoStore lockscreen catalogue",
        "ctl": "action",
        "src": "ryostore open lockscreens"
    }
];
