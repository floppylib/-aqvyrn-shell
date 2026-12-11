package main

import (
	"os"
	"path/filepath"
)

// Mirrors the path vyrn-cmd-game-mode writes, env overrides included.
func gameModeStatePath() string {
	if f := os.Getenv("VYRN_GAMEMODE_STATE_FILE"); f != "" {
		return f
	}
	dir := os.Getenv("VYRN_STATE_PATH")
	if dir == "" {
		dir = filepath.Join(stateHome(), "vyrn")
	}
	return filepath.Join(dir, "game-mode.enabled")
}

func gameModeOn() bool {
	_, err := os.Stat(gameModeStatePath())
	return err == nil
}
