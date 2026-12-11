# AQVYRN Desktop

The AQVYRN desktop is composed of three independent layers:

- **VYRN Shell** — the Quickshell/QML desktop shell and its Go IPC service.
- **VYRN Hub** — the graphical settings center for the shell and compositor.
- **VYRN UI** — shared QML components, tokens and visual primitives.

Hyprland is the first compositor development target. The Niri source
integration is present and is the next validation target; feature parity should
not be claimed until it passes a real session smoke test. An i3/X11 provider
may be considered later without changing the shared UI contract.

The desktop components live in the `vyrn/` source tree. Configuration is stored
under `~/.config/vyrn`, with a one-time, non-destructive migration from the
existing configuration directory. Legacy host commands are bridged until
native AQVYRN host services are available.

This is a desktop development tree, not a Linux distribution installer or a
ready-to-install ISO. See [the architecture document](../docs/aqvyrn-architecture.md)
for the current runtime boundary and validation milestones.
