// Package hostapi exposes the versioned, read-only host capability contract
// shared by VYRN desktop components.
package hostapi

const APIVersion = 1

// Report is a stable snapshot of capabilities that VYRN can safely discover
// without changing the host. Adding fields is backward-compatible; changing
// existing field meaning requires a new API version.
type Report struct {
	APIVersion     int                `json:"apiVersion"`
	Host           HostInfo           `json:"host"`
	Session        SessionInfo        `json:"session"`
	ServiceManager ServiceManagerInfo `json:"serviceManager"`
	Packages       PackageInfo        `json:"packages"`
	Features       FeatureInfo        `json:"features"`
}

type HostInfo struct {
	OS          string `json:"os"`
	Architecture string `json:"architecture"`
	Distribution string `json:"distribution,omitempty"`
	Version      string `json:"version,omitempty"`
	Elevated     bool   `json:"elevated"`
}

type SessionInfo struct {
	Type         string `json:"type"`
	DisplayServer string `json:"displayServer"`
	Compositor   string `json:"compositor,omitempty"`
	Wayland      bool   `json:"wayland"`
	X11          bool   `json:"x11"`
}

type ServiceManagerInfo struct {
	Name              string `json:"name"`
	SystemControl     bool   `json:"systemControl"`
	UserControl       bool   `json:"userControl"`
}

type PackageInfo struct {
	Available []string `json:"available"`
	Preferred string   `json:"preferred,omitempty"`
	Query     bool     `json:"query"`
}

type FeatureInfo struct {
	NetworkManager bool `json:"networkManager"`
	Polkit         bool `json:"polkit"`
	SessionBus     bool `json:"sessionBus"`
	AudioControl   bool `json:"audioControl"`
}

// Detector is deliberately read-only. Implementations may probe the
// environment, executable availability and well-known host marker paths, but
// must not invoke privileged commands or mutate system state.
type Detector interface {
	LookPath(name string) bool
	Exists(path string) bool
	Getenv(name string) string
	ReadFile(path string) ([]byte, error)
}
