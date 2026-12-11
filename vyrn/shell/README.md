# VYRN Shell

VYRN Shell is the graphical desktop layer for AQVYRN. It is built on Quickshell
and QML, with a Go service for session-wide commands and optional native Qt/QML
extensions.

**Hyprland is the first development target.** The Niri integration source is
present in the repository and is the next compositor validation target. Its
presence does not yet imply complete feature parity or a verified live session.
X11/i3 is a future possibility, not part of the current target.

## Components

- `quickshell/` — desktop surfaces and interaction: panels, launcher, overview,
  notifications, capture tools, widgets and wallpaper controls.
- `ipc/` — the session control service used by shell surfaces and desktop
  shortcuts.
- `plugin/` — native Qt/QML effects used by selected visual components.
- `matugen/` — wallpaper-derived colour generation.
- `systemd/` — user-session units that start and supervise desktop services.
- `qt6ct/`, `gtk-3.0/`, `gtk-4.0/` — toolkit appearance defaults.

## Settings

**VYRN Hub** is the graphical control center. It provides the settings interface
for the shell and the active compositor, including appearance, displays,
input, shortcuts and desktop behavior.

## Runtime

The shell runs inside an existing Wayland session. Its runtime requirements
include Quickshell, the selected compositor, Qt 6 components, the session audio
stack and the individual utilities used by enabled features. Optional
integrations should remain optional; the shell must not assume a particular
distribution package manager.

## Development scope

This repository area contains the desktop experience only. ISO creation,
operating-system installation, boot configuration and distribution package
management are outside the scope of VYRN Shell. The current development tree
still has transitional host-tool dependencies; see
[the AQVYRN architecture](../../../docs/aqvyrn-architecture.md) for the plan
to replace them with a native host capability interface.
