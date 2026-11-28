output "convergence_telemetry_sink_descriptor" {
  value = {
    sample_interval_ms = var.sample_interval_ms
    active             = true
  }
}
