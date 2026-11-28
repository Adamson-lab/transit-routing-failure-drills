export interface DrillBudget {
  drillId: string;
  maxConvergenceMs: number;
  simulatedConvergenceMs: number;
}

export function computeConvergenceHeadroom(drills: DrillBudget[]) {
  return drills.map((d) => ({
    drillId: d.drillId,
    headroomMs: Number((d.maxConvergenceMs - d.simulatedConvergenceMs).toFixed(2)),
    withinSla: d.simulatedConvergenceMs <= d.maxConvergenceMs,
  }));
}

const sample: DrillBudget[] = [
  { drillId: "drill-bgp-withdraw-001", maxConvergenceMs: 1500.0, simulatedConvergenceMs: 420.0 },
  { drillId: "drill-tgw-failover-004", maxConvergenceMs: 1800.0, simulatedConvergenceMs: 510.0 },
];

for (const row of computeConvergenceHeadroom(sample)) {
  console.log(`ts_convergence_sim id=${row.drillId} within_sla=${row.withinSla} headroom_ms=${row.headroomMs}`);
}
