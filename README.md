# AQVYRN

**A modular Wayland desktop environment in development.**

AQVYRN is the desktop project built around the VYRN component family. The goal
is a cohesive, composable desktop whose shell, settings center, shared UI, and
compositor integrations work as one system — without turning the project into
a Linux distribution.

> **Development status:** experimental. This repository is not yet a ready-to-install
> desktop release, ISO, or operating-system installer.

## The desktop

| Component | Role |
|---|---|
| **VYRN Shell** | Quickshell/QML desktop surfaces and the Go session IPC daemon. |
| **VYRN Hub** | Graphical settings and control center. |
| **VYRN UI** | Shared QML components, design tokens, and visual primitives. |
| **VYRN WM** | Compositor integration boundary. |
| **VYRN Hyprland** | First compositor development target. |
| **VYRN Niri** | Source-level integration target; runtime parity is still being validated. |

The initial focus is a complete Hyprland experience. Niri follows through the
same compositor boundary. An i3/X11 provider may be considered later, but it
is not part of the current support scope.

## Project boundary

AQVYRN is a **desktop environment**, not a Linux distribution. It is designed
to run on an existing Linux installation and Wayland session.

Operating-system installation, bootloader setup, ISO creation, and distribution
release management are outside the product boundary. The repository still
contains transitional host and release infrastructure from the source project;
that infrastructure is not evidence that AQVYRN is independently installable.

Some current runtime and deployment paths still rely on host-side commands and
services from that larger source tree. A temporary compatibility layer remains
while the native VYRN host interface is designed and implemented. Do not treat
the current development branch as a clean, distribution-independent install.

## Architecture

Read [AQVYRN Desktop Architecture](docs/aqvyrn-architecture.md) for the runtime
model, component responsibilities, host-integration boundary, engineering
rules, verification requirements, and development milestones.

## Current development state

The desktop namespace migration has moved the Shell, Hub, shared UI, compositor
source trees, and their first-party desktop dependencies under `vyrn/`.
Static namespace checks, Go compile checks, and shell syntax checks are wired
into GitHub Actions.

Those checks are not a substitute for a live graphical test. A real login,
Shell startup, Hub launch, reload, compositor behavior, and clean logout still
need to be verified in a test session before a usable desktop release can be
claimed.

The active development branch is `aqvyrn/branding-v1`. The default branch is
kept separate from this experimental work.

## Design principles

- One coherent visual and interaction language across Shell, Hub, and shared UI.
- Compositor-specific behavior stays behind the VYRN WM integration boundary.
- Host capabilities are detected explicitly; distribution assumptions do not
  leak into shared UI.
- Optional services and applications remain optional.
- Configuration migration is one-way, repeatable, and non-destructive.
- Preserve upstream copyright and license notices.

## License and attribution

This source tree retains its upstream license and attribution records. See
[LICENSE](LICENSE) and [NOTICE](NOTICE) before redistributing or reusing code.
