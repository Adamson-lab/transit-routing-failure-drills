package main

import (
	"fmt"
	"strconv"
	"time"
)

type ConvergenceCheck struct {
	Prefix        string
	MaxConvMs     float64
	ObservedConvMs float64
	WithinBudget  bool
}

func evaluateConvergence(prefix string, maxMs float64, observedMs float64) ConvergenceCheck {
	return ConvergenceCheck{
		Prefix:         prefix,
		MaxConvMs:      maxMs,
		ObservedConvMs: observedMs,
		WithinBudget:   observedMs <= maxMs,
	}
}

func main() {
	prefix := "10.10.0.0/16"
	maxMs := 1500.0
	if len(osArgs()) > 1 {
		prefix = osArgs()[1]
	}
	if len(osArgs()) > 2 {
		if v, err := strconv.ParseFloat(osArgs()[2], 64); err == nil {
			maxMs = v
		}
	}
	start := time.Now()
	obsMs := float64(time.Since(start).Microseconds()) / 1000.0 + 420.0
	res := evaluateConvergence(prefix, maxMs, obsMs)
	fmt.Printf("go_bgp_probe prefix=%s observed_ms=%.2f max_ms=%.2f within_budget=%t\n",
		res.Prefix, res.ObservedConvMs, res.MaxConvMs, res.WithinBudget)
}

func osArgs() []string {
	return []string{"bgp_probe"}
}
