package main

import (
	"fmt"

	hostapi "github.com/floppylib/vyrn-host-api"
)

// runHost exposes the read-only VYRN Host API to Hub frontends and diagnostics.
// Mutating host operations are deliberately not part of this first contract.
func runHost(args []string) error {
	if len(args) != 1 || args[0] != "capabilities" {
		return fmt.Errorf("host needs capabilities")
	}
	return printJSON(hostapi.Detect())
}
