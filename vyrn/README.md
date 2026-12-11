# AQVYRN Desktop

The AQVYRN desktop is composed of three independent layers:

- **VYRN Shell** — the Quickshell/QML desktop shell and its Go IPC service.
- **VYRN Hub** — the graphical settings center for the shell and compositor.
- **VYRN UI** — shared QML components, tokens and visual primitives.

The initial compositor targets are Hyprland and Niri. An i3/X11 provider can
be added later without changing the shell's shared UI contract.

The desktop components live in the vyrn source tree. Configuration is stored
under ~/.config/vyrn, with a one-time, non-destructive migration from the
previous configuration directory. Legacy host commands are bridged until
native AQVYRN host services are available.
