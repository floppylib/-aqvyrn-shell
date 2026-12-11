# VYRN Hub

VYRN Hub is the graphical settings center for **VYRN Shell**. It is a native Qt 6 / Quickshell application with a QML interface and a small Go backend.

The first integration target is **Hyprland**. Settings and compositor operations should be kept behind clear provider boundaries so Niri can be supported later without duplicating the whole interface.

## Structure

- `quickshell/` — the Hub window, navigation, settings pages, reusable controls and shared QML state.
- `backend/` — the local settings service and adapters that read or apply desktop preferences.
- `quickshell/pages/` — the individual settings pages.
- `quickshell/Singletons/` — shared state for host capabilities, theme, system information and live settings.

## Desktop settings

The Hub is intended to manage the user's desktop experience through a graphical interface:

- Displays and monitor profiles
- Appearance, themes, colours and animations
- Input devices and keyboard shortcuts
- Window behavior and compositor settings
- Shell panels, dock, launcher and desktop widgets
- Wallpaper, notifications and session preferences

## Project boundary

VYRN Hub is a desktop settings application, not an operating-system installer or distribution manager. ISO building, bootloader setup, package repository management and distribution release operations do not belong in this component.

Host-specific operations must be exposed through explicit capabilities. A settings page should not silently assume that a distribution-specific command or service exists.
