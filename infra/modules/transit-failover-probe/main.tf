output "transit_failover_probe_descriptor" {
  value = {
    probe_name = var.probe_name
    region     = var.region
    managed_by = "drillctl"
  }
}
