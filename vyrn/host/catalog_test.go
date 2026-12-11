package hostapi

import (
	"context"
	"errors"
	"os/exec"
	"reflect"
	"testing"
)

type fakeRunner struct {
	output []byte
	err    error
	name   string
	args   []string
}

func (f *fakeRunner) Run(_ context.Context, name string, args ...string) ([]byte, error) {
	f.name = name
	f.args = append([]string(nil), args...)
	return f.output, f.err
}

func TestPackageAvailableUsesFixedReadOnlyArguments(t *testing.T) {
	runner := &fakeRunner{}
	client := newLegacyCatalog(runner)
	ok, err := client.PackageAvailable(context.Background(), "vyrn-desktop-niri")
	if err != nil || !ok {
		t.Fatalf("PackageAvailable = %v, %v", ok, err)
	}
	if runner.name != legacyHostCommand ||
		!reflect.DeepEqual(runner.args, []string{"pkg", "available", "vyrn-desktop-niri"}) {
		t.Fatalf("unexpected command: %s %#v", runner.name, runner.args)
	}
}

func TestPackageUnavailableIsFalseNotFatal(t *testing.T) {
	runner := &fakeRunner{err: &exec.ExitError{}}
	ok, err := newLegacyCatalog(runner).
		PackageAvailable(context.Background(), "vyrn-desktop-niri")
	if err != nil || ok {
		t.Fatalf("PackageAvailable = %v, %v; want false, nil", ok, err)
	}
}

func TestPackageNameRejectsOptionAndCommandInjection(t *testing.T) {
	runner := &fakeRunner{}
	client := newLegacyCatalog(runner)
	for _, name := range []string{"--help", "x; touch /tmp/pwned", "has space", ""} {
		if _, err := client.PackageAvailable(context.Background(), name); err == nil {
			t.Fatalf("PackageAvailable(%q) unexpectedly succeeded", name)
		}
	}
	if runner.name != "" {
		t.Fatalf("runner was called for invalid package name: %q", runner.name)
	}
}

func TestPackageUnavailableReasonUsesStructuredCommand(t *testing.T) {
	runner := &fakeRunner{output: []byte("not in configured repositories\n")}
	reason, err := newLegacyCatalog(runner).
		PackageUnavailableReason(context.Background(), "vyrn-desktop-niri")
	if err != nil || reason != "not in configured repositories" {
		t.Fatalf("reason = %q, err = %v", reason, err)
	}
	if runner.name != legacyHostCommand ||
		!reflect.DeepEqual(runner.args, []string{"pkg", "why", "vyrn-desktop-niri"}) {
		t.Fatalf("unexpected command: %s %#v", runner.name, runner.args)
	}
}

func TestMissingLegacyCommandIsReported(t *testing.T) {
	runner := &fakeRunner{err: errors.New("executable missing")}
	ok, err := newLegacyCatalog(runner).
		PackageAvailable(context.Background(), "vyrn-desktop-niri")
	if err == nil || ok {
		t.Fatalf("PackageAvailable = %v, %v; want an adapter error", ok, err)
	}
}
