package hostapi

import (
	"os"
	"runtime"
	"strconv"
	"strings"
)

type localDetector struct{}

func (localDetector) LookPath(name string) bool {
	_, err := execLookPath(name)
	return err == nil
}
func (localDetector) Exists(path string) bool {
	_, err := os.Stat(path)
	return err == nil
}
func (localDetector) Getenv(name string) string { return os.Getenv(name) }
func (localDetector) ReadFile(path string) ([]byte, error) {
	return os.ReadFile(path)
}

// execLookPath is a small seam so detection stays injectable in tests.
var execLookPath = lookPath

// Detect returns a read-only snapshot of the local host.
func Detect() Report { return DetectWith(localDetector{}) }

// DetectWith is exported for deterministic tests and embedders.
func DetectWith(d Detector) Report {
	distro, version := distribution(d)
	packages := detectPackages(d, distro)
	init := detectServiceManager(d)

	wayland := d.Getenv("WAYLAND_DISPLAY") != ""
	x11 := d.Getenv("DISPLAY") != ""
	displayServer := "none"
	if wayland {
		displayServer = "wayland"
	} else if x11 {
		displayServer = "x11"
	}
	sessionType := strings.ToLower(strings.TrimSpace(d.Getenv("XDG_SESSION_TYPE")))
	if sessionType == "" {
		switch {
		case wayland:
			sessionType = "wayland"
		case x11:
			sessionType = "x11"
		default:
			sessionType = "unknown"
		}
	}

	return Report{
		APIVersion: APIVersion,
		Host: HostInfo{
			OS: runtime.GOOS, Architecture: runtime.GOARCH,
			Distribution: distro, Version: version, Elevated: os.Geteuid() == 0,
		},
		Session: SessionInfo{
			Type: sessionType, DisplayServer: displayServer,
			Compositor: detectCompositor(d), Wayland: wayland, X11: x11,
		},
		ServiceManager: init,
		Packages:       packages,
		Features: FeatureInfo{
			NetworkManager: d.LookPath("nmcli"),
			Polkit:         d.LookPath("pkexec"),
			SessionBus:     d.Getenv("DBUS_SESSION_BUS_ADDRESS") != "",
			AudioControl:   d.LookPath("wpctl") || d.LookPath("pactl"),
		},
	}
}

func distribution(d Detector) (id, version string) {
	raw, err := d.ReadFile("/etc/os-release")
	if err != nil {
		return "", ""
	}
	fields := map[string]string{}
	for _, line := range strings.Split(string(raw), "\n") {
		line = strings.TrimSpace(line)
		if line == "" || strings.HasPrefix(line, "#") {
			continue
		}
		key, value, ok := strings.Cut(line, "=")
		if !ok {
			continue
		}
		value = strings.TrimSpace(value)
		if unquoted, err := strconv.Unquote(value); err == nil {
			value = unquoted
		} else {
			value = strings.Trim(value, "\"'")
		}
		fields[key] = value
	}
	return strings.ToLower(fields["ID"]), fields["VERSION_ID"]
}

func detectPackages(d Detector, distro string) PackageInfo {
	available := make([]string, 0, 4)
	if d.LookPath("pacman") {
		available = append(available, "pacman")
	}
	if d.LookPath("xbps-install") {
		available = append(available, "xbps")
	}
	if d.LookPath("dnf5") || d.LookPath("dnf") {
		available = append(available, "dnf")
	}
	if d.LookPath("apt-get") {
		available = append(available, "apt")
	}

	preferred := ""
	switch distro {
	case "arch", "cachyos", "manjaro", "endeavouros":
		preferred = "pacman"
	case "void":
		preferred = "xbps"
	case "fedora":
		preferred = "dnf"
	case "debian", "ubuntu", "linuxmint", "pop":
		preferred = "apt"
	}
	if !contains(available, preferred) {
		preferred = ""
		if len(available) > 0 {
			preferred = available[0]
		}
	}
	return PackageInfo{
		Available: available, Preferred: preferred, Query: preferred != "",
	}
}

func detectServiceManager(d Detector) ServiceManagerInfo {
	if d.Exists("/run/systemd/system") && d.LookPath("systemctl") {
		return ServiceManagerInfo{
			Name: "systemd", SystemControl: true,
			UserControl: d.Getenv("XDG_RUNTIME_DIR") != "",
		}
	}
	runitMarker := d.Exists("/run/runit/service") || d.Exists("/var/service")
	if runitMarker && d.LookPath("sv") {
		return ServiceManagerInfo{
			Name: "runit", SystemControl: true,
			UserControl: d.Exists(joinHome(d.Getenv("HOME"), ".config/service")),
		}
	}
	return ServiceManagerInfo{Name: "none"}
}

func detectCompositor(d Detector) string {
	switch {
	case d.Getenv("HYPRLAND_INSTANCE_SIGNATURE") != "":
		return "hyprland"
	case d.Getenv("NIRI_SOCKET") != "":
		return "niri"
	case d.Getenv("SWAYSOCK") != "":
		return "sway"
	case d.Getenv("WAYFIRE_SOCKET") != "":
		return "wayfire"
	}
	current := strings.ToLower(d.Getenv("XDG_CURRENT_DESKTOP"))
	for _, name := range []string{"hyprland", "niri", "sway", "wayfire"} {
		if strings.Contains(current, name) {
			return name
		}
	}
	return "unknown"
}

func contains(values []string, value string) bool {
	if value == "" {
		return false
	}
	for _, candidate := range values {
		if candidate == value {
			return true
		}
	}
	return false
}

func joinHome(home, path string) string {
	if home == "" || path == "" {
		return ""
	}
	return strings.TrimRight(home, "/") + "/" + strings.TrimLeft(path, "/")
}
