output "bgp_drill_injector_descriptor" {
  value = {
    drill_group_id     = var.drill_group_id
    local_asn          = var.local_asn
    max_convergence_ms = var.max_convergence_ms
    managed_by         = "drillctl"
  }
}
