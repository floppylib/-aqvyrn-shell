package hostapi

import (
	"context"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"regexp"
	"strings"
	"time"
)

var packageNamePattern = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9+_.:@-]{0,127}$`)

// CommandRunner is the only process boundary used by the transitional package
// catalog adapter. Callers cannot supply an executable or arbitrary arguments.
type CommandRunner interface {
	Run(ctx context.Context, executable string, args ...string) ([]byte, error)
}

type ExecRunner struct{}

func (ExecRunner) Run(ctx context.Context, executable string, args ...string) ([]byte, error) {
	cmd := exec.CommandContext(ctx, executable, args...)
	return cmd.CombinedOutput()
}

// Catalog is the read-only package lookup surface currently needed by the Hub.
type Catalog interface {
	PackageAvailable(ctx context.Context, name string) (bool, error)
	PackageUnavailableReason(ctx context.Context, name string) (string, error)
}

// LegacyCatalog adapts the already-installed host command to the VYRN API.
// This is intentionally transitional: only two fixed read-only operations are
// exposed, and no caller can pass a raw command line through this interface.
type LegacyCatalog struct {
	command string
	runner  CommandRunner
	timeout time.Duration
}

func NewLegacyCatalog(command string, runner CommandRunner) *LegacyCatalog {
	if strings.TrimSpace(command) == "" {
		command = "vyrn-host"
	}
	if runner == nil {
		runner = ExecRunner{}
	}
	return &LegacyCatalog{command: command, runner: runner, timeout: 5 * time.Second}
}

func DefaultCatalog() *LegacyCatalog {
	command := os.Getenv("VYRN_HOST_COMMAND")
	return NewLegacyCatalog(command, nil)
}

func (c *LegacyCatalog) PackageAvailable(ctx context.Context, name string) (bool, error) {
	if !packageNamePattern.MatchString(name) {
		return false, fmt.Errorf("invalid package name %q", name)
	}
	ctx, cancel := withTimeout(ctx, c.timeout)
	defer cancel()
	_, err := c.runner.Run(ctx, c.command, "pkg", "available", name)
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

func (c *LegacyCatalog) PackageUnavailableReason(ctx context.Context, name string) (string, error) {
	if !packageNamePattern.MatchString(name) {
		return "", fmt.Errorf("invalid package name %q", name)
	}
	ctx, cancel := withTimeout(ctx, c.timeout)
	defer cancel()
	out, err := c.runner.Run(ctx, c.command, "pkg", "why", name)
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
