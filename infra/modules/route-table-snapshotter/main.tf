output "route_table_snapshotter_descriptor" {
  value = {
    snapshot_namespace = var.snapshot_namespace
    captures_rib_fib   = true
  }
}
