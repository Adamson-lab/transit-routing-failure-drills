terraform {
  required_version = ">= 1.6.0"
}

module "bgp_injector" {
  source             = "../../modules/bgp-drill-injector"
  drill_group_id     = "wan-bgp-gameday-01"
  local_asn          = 64512
  max_convergence_ms = 1500
}

module "tgw_probe" {
  source     = "../../modules/transit-failover-probe"
  probe_name = "tgw-az-failover-probe"
  region     = "us-east-1"
}

module "rib_snapshotter" {
  source             = "../../modules/route-table-snapshotter"
  snapshot_namespace = "transit-rib-snapshots"
}

module "telemetry_sink" {
  source             = "../../modules/convergence-telemetry-sink"
  sample_interval_ms = 100
}

module "evidence_vault" {
  source         = "../../modules/drill-evidence-vault"
  retention_days = 365
}

output "transit_routing_gameday_topology" {
  value = {
    bgp_injector    = module.bgp_injector.bgp_drill_injector_descriptor
    tgw_probe       = module.tgw_probe.transit_failover_probe_descriptor
    rib_snapshotter = module.rib_snapshotter.route_table_snapshotter_descriptor
    telemetry_sink  = module.telemetry_sink.convergence_telemetry_sink_descriptor
    evidence_vault  = module.evidence_vault.drill_evidence_vault_descriptor
  }
}
