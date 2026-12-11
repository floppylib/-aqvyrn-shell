# VYRN Host API v1

Status: implemented first slice; host mutations remain outside the API.

The Host API is the typed boundary between VYRN desktop components and the
machine they run on. It must describe capabilities, not pretend every Linux
installation has the same services or package manager.

## 1. Principles

- Capability discovery is read-only and safe to call during application start.
- API consumers ask for named operations; they never pass arbitrary shell
  strings, executable paths, or free-form argument vectors.
- Missing tools and unsupported features are normal capability states, not
  fatal application errors.
- Mutating operations must be added as individually typed requests with
  validation, explicit authorization, and bounded arguments.
- The API schema version changes only when an existing field's meaning or
  compatibility changes. New optional JSON fields are additive.

## 2. First endpoint

The Go module is `github.com/floppylib/vyrn-host-api`, located at
`vyrn/host/`. It exposes the `hostapi.Detect()` function. The Hub surfaces the
result with:

```bash
vyrn-hub host capabilities
```

This command prints one JSON `Report`:

```json
{
  "apiVersion": 1,
  "host": {
    "os": "linux",
    "architecture": "x86_64",
    "distribution": "debian",
    "version": "13",
    "elevated": false
  },
  "session": {
    "type": "wayland",
    "displayServer": "wayland",
    "compositor": "hyprland",
    "wayland": true,
    "x11": false
  },
  "serviceManager": {
    "name": "systemd",
    "systemControl": true,
    "userControl": true
  },
  "packages": {
    "available": ["apt"],
    "preferred": "apt",
    "query": true
  },
  "features": {
    "networkManager": true,
    "polkit": true,
    "sessionBus": true,
    "audioControl": true
  }
}
```

The example is illustrative, not a promise about any particular machine.
Possible unknown values are represented explicitly (`unknown` or `none`);
missing optional integrations must not be interpreted as a crash.

## 3. Detection rules

The detector uses only process environment, executable discovery, and
well-known marker paths:

- Distribution and version come from `/etc/os-release`.
- Package managers are reported only when their executable is present:
  pacman, XBPS, DNF, and APT.
- The preferred manager is selected using the distribution ID where possible,
  and falls back to the first detected manager.
- systemd is active when `/run/systemd/system` and `systemctl` are present.
  runit is active when a runit service directory and `sv` are present.
- The compositor is detected from session-specific environment variables,
  then from `XDG_CURRENT_DESKTOP`.
- NetworkManager, polkit, session D-Bus, and audio controls are reported as
  optional features based on their local availability.

Detection does not install, start, stop, enable, disable, or reconfigure
anything. The report is a snapshot; callers should refresh it after a session
or host change.

## 4. Transitional package catalog adapter

The Hub's compositor chooser needs two read-only package queries. The new
`hostapi.Catalog` interface provides:

- `PackageAvailable(ctx, packageName)`
- `PackageUnavailableReason(ctx, packageName)`

For now, `LegacyCatalog` adapts these calls to the existing host CLI using
fixed argument sequences:

- `vyrn-host pkg available <validated-name>`
- `vyrn-host pkg why <validated-name>`

The adapter uses `exec.CommandContext`, validates package identifiers, applies
a timeout, and does not invoke a shell. It cannot run arbitrary commands.
This preserves current package-catalog behavior while callers migrate to the
typed interface. It is not yet a native package-manager implementation.

## 5. What v1 does not do

Version 1 does not expose privileged service control, package installation,
power operations, user management, filesystem mutation, or arbitrary process
execution. Existing deployment and session scripts still use the compatibility
host command for those operations.

Those capabilities must not be added as a generic `run(command, args)`
endpoint. Each future operation needs a narrow request type, a known action
set, input validation, clear privilege boundaries, and tests for unsupported
hosts.

## 6. Tests and vendoring

Unit tests cover distro parsing, compositor detection, package-manager choice,
service-manager detection, safe package identifiers, fixed command arguments,
and unavailable-package behavior.

The Hub vendors the local Host API module because it already builds from a
vendored dependency tree. The desktop verifier checks that the vendored copies
match the authoritative files under `vyrn/host/`.
