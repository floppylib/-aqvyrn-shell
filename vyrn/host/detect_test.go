package hostapi

import (
	"errors"
	"strings"
	"testing"
)

type fakeDetector struct {
	env   map[string]string
	paths map[string]bool
	files map[string]string
	dirs  map[string]bool
}

func (f fakeDetector) LookPath(name string) bool { return f.paths[name] }
func (f fakeDetector) Exists(path string) bool   { return f.dirs[path] }
func (f fakeDetector) Getenv(name string) string { return f.env[name] }
func (f fakeDetector) ReadFile(path string) ([]byte, error) {
	value, ok := f.files[path]
	if !ok {
		return nil, errors.New("not found")
	}
	return []byte(value), nil
}

func TestDetectWithDebianWayland(t *testing.T) {
	d := fakeDetector{
		env: map[string]string{
			"WAYLAND_DISPLAY": "wayland-1",
			"XDG_SESSION_TYPE": "wayland",
			"XDG_CURRENT_DESKTOP": "KDE",
			"DBUS_SESSION_BUS_ADDRESS": "unix:path=/run/user/1000/bus",
			"XDG_RUNTIME_DIR": "/run/user/1000",
			"HOME": "/home/test",
		},
		paths: map[string]bool{
			"apt-get": true, "systemctl": true, "nmcli": true,
			"pkexec": true, "wpctl": true,
		},
		files: map[string]string{
			"/etc/os-release": "ID=debian\nVERSION_ID=\"13\"\n",
		},
		dirs: map[string]bool{"/run/systemd/system": true},
	}
	got := DetectWith(d)
	if got.APIVersion != APIVersion {
		t.Fatalf("apiVersion = %d, want %d", got.APIVersion, APIVersion)
	}
	if got.Host.Distribution != "debian" || got.Host.Version != "13" {
		t.Fatalf("unexpected distribution: %#v", got.Host)
	}
	if got.Packages.Preferred != "apt" || !got.Packages.Query {
		t.Fatalf("unexpected package capabilities: %#v", got.Packages)
	}
	if got.ServiceManager.Name != "systemd" || !got.ServiceManager.UserControl {
		t.Fatalf("unexpected service manager: %#v", got.ServiceManager)
	}
	if got.Session.DisplayServer != "wayland" || !got.Session.Wayland {
		t.Fatalf("unexpected session: %#v", got.Session)
	}
	if !got.Features.NetworkManager || !got.Features.Polkit ||
		!got.Features.SessionBus || !got.Features.AudioControl {
		t.Fatalf("missing detected features: %#v", got.Features)
	}
}

func TestDetectCompositorFromSessionSocket(t *testing.T) {
	for _, test := range []struct {
		name string
		env  map[string]string
		want string
	}{
		{"hyprland", map[string]string{"HYPRLAND_INSTANCE_SIGNATURE": "instance"}, "hyprland"},
		{"niri", map[string]string{"NIRI_SOCKET": "/tmp/niri.sock"}, "niri"},
		{"sway", map[string]string{"SWAYSOCK": "/tmp/sway.sock"}, "sway"},
		{"wayfire", map[string]string{"WAYFIRE_SOCKET": "/tmp/wayfire.sock"}, "wayfire"},
		{"unknown", map[string]string{}, "unknown"},
	} {
		t.Run(test.name, func(t *testing.T) {
			got := detectCompositor(fakeDetector{env: test.env})
			if got != test.want {
				t.Fatalf("compositor = %q, want %q", got, test.want)
			}
		})
	}
}

func TestDetectRunitOnlyWhenMarkerAndSupervisorExist(t *testing.T) {
	got := detectServiceManager(fakeDetector{
		paths: map[string]bool{"sv": true},
		dirs:  map[string]bool{"/var/service": true},
	})
	if got.Name != "runit" || !got.SystemControl {
		t.Fatalf("unexpected service manager: %#v", got)
	}
}

func TestDistributionParserIgnoresCommentsAndMalformedLines(t *testing.T) {
	d := fakeDetector{files: map[string]string{
		"/etc/os-release": strings.Join([]string{
			"# comment", "ID=\"Fedora\"", "VERSION_ID=44", "broken-line", "",
		}, "\n"),
	}}
	id, version := distribution(d)
	if id != "fedora" || version != "44" {
		t.Fatalf("distribution = %q %q", id, version)
	}
}
