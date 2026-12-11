package hostapi

import (
	"context"
	"errors"
	"fmt"
	"os/exec"
	"regexp"
	"strings"
	"time"
)

var packageNamePattern = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9+_.:@-]{0,127}$`)

const legacyHostCommand = "vyrn-host"

// commandRunner is private so API consumers cannot redirect host requests to
// arbitrary executables. Tests inject a fake implementation inside this
// package; production always uses execRunner and the fixed command above.
type commandRunner interface {
	Run(ctx context.Context, executable string, args ...string) ([]byte, error)
}

type execRunner struct{}

func (execRunner) Run(ctx context.Context, executable string, args ...string) ([]byte, error) {
	cmd := exec.CommandContext(ctx, executable, args...)
	return cmd.CombinedOutput()
}

// Catalog is the read-only package lookup surface currently needed by the Hub.
type Catalog interface {
	PackageAvailable(ctx context.Context, name string) (bool, error)
	PackageUnavailableReason(ctx context.Context, name string) (string, error)
}

// legacyCatalog adapts the already-installed host command to the VYRN API.
// This is intentionally transitional: only two fixed read-only operations are
// exposed, and no caller can pass a raw command line or executable path.
type legacyCatalog struct {
	runner  commandRunner
	timeout time.Duration
}

func newLegacyCatalog(runner commandRunner) *legacyCatalog {
	if runner == nil {
		runner = execRunner{}
	}
	return &legacyCatalog{runner: runner, timeout: 5 * time.Second}
}

// DefaultCatalog returns the production package catalog adapter. Its host
// executable is fixed to "vyrn-host"; there is no environment override.
func DefaultCatalog() Catalog { return newLegacyCatalog(nil) }

func (c *legacyCatalog) PackageAvailable(ctx context.Context, name string) (bool, error) {
	if !packageNamePattern.MatchString(name) {
		return false, fmt.Errorf("invalid package name %q", name)
	}
	ctx, cancel := withTimeout(ctx, c.timeout)
	defer cancel()
	_, err := c.runner.Run(ctx, legacyHostCommand, "pkg", "available", name)
	if err == nil {
		return true, nil
	}
	var exitErr *exec.ExitError
	if errors.As(err, &exitErr) {
		// The host command uses a non-zero status for a package it cannot
		// currently offer. Missing host command and timeouts remain errors.
		return false, nil
	}
	return false, fmt.Errorf("host package lookup: %w", err)
}

func (c *legacyCatalog) PackageUnavailableReason(ctx context.Context, name string) (string, error) {
	if !packageNamePattern.MatchString(name) {
		return "", fmt.Errorf("invalid package name %q", name)
	}
	ctx, cancel := withTimeout(ctx, c.timeout)
	defer cancel()
	out, err := c.runner.Run(ctx, legacyHostCommand, "pkg", "why", name)
	reason := strings.TrimSpace(string(out))
	if reason != "" {
		return reason, nil
	}
	if err != nil {
		return "", fmt.Errorf("host package reason: %w", err)
	}
	return "", nil
}

func withTimeout(ctx context.Context, timeout time.Duration) (context.Context, context.CancelFunc) {
	if _, ok := ctx.Deadline(); ok {
		return context.WithCancel(ctx)
	}
	return context.WithTimeout(ctx, timeout)
}
