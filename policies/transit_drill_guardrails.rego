package transit.drills

import rego.v1

default allow_drill := false

allow_drill if {
	input.provider in {
		"bgp-route-withdrawal",
		"transit-gateway-failover",
		"asymmetric-routing-drill",
		"route-flap-dampening"
	}
	input.fault_type in {
		"PRIMARY_LINK_DOWN",
		"BGP_WITHDRAWAL",
		"ROUTE_FLAP_STORM",
		"ASYMMETRIC_PATH_SHIFT",
		"BLACKHOLE_ROUTE_LEAK"
	}
	input.local_asn >= 1
	input.local_asn <= 4294967294
	input.peer_asn >= 1
	input.peer_asn <= 4294967294
	input.max_convergence_ms > 0
	input.max_loss_pct >= 0
	input.max_loss_pct <= 100
	is_boolean(input.failover_expected)
	is_boolean(input.failover_succeeded)
	is_boolean(input.blackhole_detected)
}
