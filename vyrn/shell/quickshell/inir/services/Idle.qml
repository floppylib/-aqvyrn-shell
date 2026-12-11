pragma Singleton

import QtQuick
import Quickshell
import inir.modules.common
import shell.services as VYRN

// Idle bridge for the vendored frame. VYRN owns the idle policy: the
// vyrn-idle daemon runs the timeouts and the shell process holds the single
// keep-awake inhibitor. The frame only reads and flips that flag through the
// reference's surface (inhibit / toggleInhibit), so no second swayidle ever
// starts beside the desktop's own.
Singleton {
    id: root

    // The reference's signal; nothing here drives it any more, but the frame
    // still connects to keep the surface intact.
    signal resumed()

    readonly property bool inhibit: VYRN.Flags.keepAwake
    readonly property bool batteryProfileActive: !VYRN.Battery.onAc

    function toggleInhibit(active = null): void {
        VYRN.Flags.keepAwake = active !== null ? Boolean(active) : !VYRN.Flags.keepAwake
    }

    function notifyResumed(): void {
        root.resumed()
    }
}
