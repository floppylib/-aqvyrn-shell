# AQVYRN Desktop Architecture

Status: working architecture for the experimental desktop extraction.

This document defines the boundary of AQVYRN as a desktop environment. It does
not describe a Linux distribution, installer, boot system, or package
repository.

## 1. Product boundary

AQVYRN is the desktop layer that runs inside an already installed Linux system
and an active Wayland session.

Its first-party components are:

| Component | Responsibility |
|---|---|
| **VYRN Shell** | Quickshell/QML surfaces, session UI, and the Go IPC daemon. |
| **VYRN Hub** | Graphical settings and control center for the shell and compositor. |
| **VYRN UI** | Shared QML components, design tokens, and visual primitives. |
| **VYRN WM** | The compositor integration boundary used by desktop features. |
| **VYRN Hyprland** | First compositor integration and primary development target. |
| **VYRN Niri** | A source-level integration target; feature parity and runtime behavior still need validation. |

An i3/X11 provider is a possible future extension, not a current support claim.

## 2. Runtime model

The expected session relationship is:

1. The user logs into an existing Wayland session.
2. The session supervisor starts the VYRN Shell daemon.
3. The daemon coordinates shell surfaces and session-level operations.
4. QML surfaces use VYRN UI primitives and the compositor-facing WM layer.
5. VYRN Hub reads and changes desktop settings through explicit backend
   capabilities instead of embedding distribution-specific behavior in UI
   pages.

The shell's core UI must remain independent of a particular package manager or
Linux distribution. Optional integrations must be detected and treated as
optional.

## 3. Host integration boundary

The current source is not yet a standalone desktop installation. Some deploy
and runtime paths still expect host-side commands and services from the larger
source tree. A temporary command bridge preserves compatibility with existing
host installations.

The next implementation milestone is to define and implement a narrow host
capability interface. It should expose only operations the desktop genuinely
needs, such as:

- session and service supervision;
- package-manager identification and optional package actions;
- compositor capability discovery;
- display, power, and device capabilities where available;
- safe reporting of unavailable capabilities.

The interface must not let QML construct arbitrary privileged commands. Each
operation should have a typed request, a bounded argument set, explicit
capability checks, and a clear error response.

Do not remove the compatibility bridge or configuration migration until a
native replacement exists and an upgrade path has been tested.

## 4. Configuration and state

New AQVYRN-owned per-user configuration belongs under
`$XDG_CONFIG_HOME/vyrn` (normally `~/.config/vyrn`). Runtime state and cache
belong under the matching XDG state and cache roots.

Migration from an existing installation must be one-way and non-destructive:
never overwrite newer destination files, never silently delete a backup, and
make migration safe to run more than once.

## 5. Engineering rules

- Keep shared UI and compositor-specific behavior separate.
- Put compositor differences behind the WM integration layer.
- Detect host capabilities; do not infer them from a distribution name alone.
- Keep optional programs optional and degrade gracefully when absent.
- Do not add package-manager, bootloader, or installer logic to VYRN Shell or
  VYRN Hub.
- Prefer small, testable Go packages and pure QML/JavaScript helpers.
- Preserve upstream copyright and license notices exactly.
- Never claim a compositor or feature is supported based only on the presence
  of a source directory; require an end-to-end session test.

## 6. Current verification boundary

The desktop namespace migration has static source checks, Go compile checks,
and shell syntax checks in CI. Those checks do not prove that a graphical
session starts correctly.

Before calling a build usable, add and pass:

1. QML module import and Quickshell startup checks.
2. A Hyprland session smoke test for login, shell surfaces, Hub launch, reload,
   and clean logout.
3. Niri smoke tests before claiming Niri feature parity.
4. Upgrade tests for config migration and the temporary command bridge.
5. A clean-environment test proving the desktop does not depend on undeclared
   files from the legacy distribution tree.

## 7. Milestones

1. **Runtime audit:** inventory every external executable, service, D-Bus
   interface, config path, and privileged action used by Shell and Hub.
2. **Host API:** define a versioned capability contract and a native host
   service; keep compatibility adapters while migrating callers.
3. **Compositor validation:** stabilize Hyprland first, then bring Niri to
   documented feature parity.
4. **Packaging:** produce desktop-only packages for explicitly tested host
   distributions without bundling an operating-system installer.
5. **Release engineering:** add clean install, upgrade, rollback, and graphical
   smoke-test coverage before publishing a usable release.

Until those gates are met, AQVYRN should be treated as an experimental
development tree rather than a ready-to-install desktop.
