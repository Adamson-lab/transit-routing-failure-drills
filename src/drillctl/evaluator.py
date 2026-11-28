from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class RoutingDrillResult:
    drill_id: str
    provider: str
    environment: str
    fault_type: str
    prefix_cidr: str
    local_asn: int
    peer_asn: int
    failover_expected: bool
    failover_succeeded: bool
    failover_matched: bool
    max_convergence_ms: float
    simulated_convergence_ms: float
    convergence_within_sla: bool
    max_loss_pct: float
    simulated_loss_pct: float
    loss_within_sla: bool
    blackhole_detected: bool
    status: str
    failure_reasons: list[str]
    drill_tags: list[str]
    owner_team: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "drill_id": self.drill_id,
            "provider": self.provider,
            "environment": self.environment,
            "fault_type": self.fault_type,
            "prefix_cidr": self.prefix_cidr,
            "local_asn": self.local_asn,
            "peer_asn": self.peer_asn,
            "failover_expected": self.failover_expected,
            "failover_succeeded": self.failover_succeeded,
            "failover_matched": self.failover_matched,
            "max_convergence_ms": self.max_convergence_ms,
            "simulated_convergence_ms": self.simulated_convergence_ms,
            "convergence_within_sla": self.convergence_within_sla,
            "max_loss_pct": self.max_loss_pct,
            "simulated_loss_pct": self.simulated_loss_pct,
            "loss_within_sla": self.loss_within_sla,
            "blackhole_detected": self.blackhole_detected,
            "status": self.status,
            "failure_reasons": list(self.failure_reasons),
            "drill_tags": list(self.drill_tags),
            "owner_team": self.owner_team,
        }


def _derive_drill_tags(spec: dict[str, Any], conv_ok: bool, loss_ok: bool) -> list[str]:
    tags: list[str] = []
    if spec.get("environment") in ("prod", "wan-core"):
        tags.append("critical_transit")
    else:
        tags.append("nonprod_transit")
    if spec.get("failover_expected") is True:
        tags.append("failover_required")
    else:
        tags.append("sinkhole_guard_expected")
    if spec.get("blackhole_detected") is False:
        tags.append("zero_blackhole")
    else:
        tags.append("blackhole_observed")
    if conv_ok and loss_ok:
        tags.append("convergence_loss_sla_met")
    return tags


def evaluate_routing_drill(spec: dict[str, Any]) -> RoutingDrillResult:
    """Evaluate failover outcome, convergence time SLA, and packet loss SLA for a routing failure drill."""
    failover_exp = bool(spec["failover_expected"])
    failover_got = bool(spec["failover_succeeded"])
    max_conv = float(spec["max_convergence_ms"])
    sim_conv = float(spec["simulated_convergence_ms"])
    max_loss = float(spec["max_loss_pct"])
    sim_loss = float(spec["simulated_loss_pct"])
    blackhole = bool(spec["blackhole_detected"])

    failover_matched = failover_exp == failover_got
    if failover_exp is True:
        convergence_within_sla = failover_got and (sim_conv <= max_conv) and (not blackhole)
        loss_within_sla = failover_got and (sim_loss <= max_loss)
    else:
        convergence_within_sla = sim_conv <= max_conv
        loss_within_sla = (not failover_got) or (sim_loss <= max_loss)

    reasons: list[str] = []
    if not failover_matched:
        reasons.append(f"failover mismatch: expected={failover_exp} got={failover_got}")
    if failover_exp is True and blackhole:
        reasons.append(f"blackhole detected on prefix {spec['prefix_cidr']} during required failover")
    if not convergence_within_sla:
        reasons.append(f"convergence SLA violated: simulated={sim_conv}ms > max={max_conv}ms")
    if not loss_within_sla:
        reasons.append(f"packet loss SLA violated: simulated={sim_loss}% > max={max_loss}%")

    passed = len(reasons) == 0
    status = "PASS" if passed else "FAIL"
    drill_tags = _derive_drill_tags(spec, convergence_within_sla, loss_within_sla)

    return RoutingDrillResult(
        drill_id=str(spec["drill_id"]),
        provider=str(spec["provider"]),
        environment=str(spec["environment"]),
        fault_type=str(spec["fault_type"]),
        prefix_cidr=str(spec["prefix_cidr"]),
        local_asn=int(spec["local_asn"]),
        peer_asn=int(spec["peer_asn"]),
        failover_expected=failover_exp,
        failover_succeeded=failover_got,
        failover_matched=failover_matched,
        max_convergence_ms=max_conv,
        simulated_convergence_ms=sim_conv,
        convergence_within_sla=convergence_within_sla,
        max_loss_pct=max_loss,
        simulated_loss_pct=sim_loss,
        loss_within_sla=loss_within_sla,
        blackhole_detected=blackhole,
        status=status,
        failure_reasons=reasons,
        drill_tags=drill_tags,
        owner_team=str(spec["owner_team"]),
    )


def evaluate_all_drills(specs: list[dict[str, Any]]) -> list[RoutingDrillResult]:
    results = [evaluate_routing_drill(s) for s in specs]
    results.sort(key=lambda r: r.drill_id)
    return results
