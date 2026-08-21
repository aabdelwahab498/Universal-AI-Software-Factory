// factory-console/src/components/FinOpsView.tsx
import React, { useEffect, useState } from 'react';
import { fetchTenantFinOps, fetchTenantSLA } from '../api';

export const FinOpsView: React.FC = () => {
  const [finops, setFinops] = useState<any>(null);
  const [sla, setSla] = useState<any>(null);
  const [tenantId, setTenantId] = useState("TNT-DEFAULT");

  const loadFinOps = () => {
    fetchTenantFinOps(tenantId).then(setFinops).catch(console.error);
    fetchTenantSLA(tenantId).then(setSla).catch(console.error);
  };

  useEffect(() => {
    loadFinOps();
  }, [tenantId]);

  return (
    <div style={{ padding: '24px' }}>
      <h2>Tenant FinOps & SLA Governance</h2>

      <div style={{ marginBottom: '24px' }}>
        <label style={{ color: '#94a3b8', marginRight: '12px', fontWeight: 'bold' }}>Active Tenant ID:</label>
        <input
          type="text"
          value={tenantId}
          onChange={e => setTenantId(e.target.value)}
          style={{ padding: '8px 12px', borderRadius: '4px', border: '1px solid #334155', backgroundColor: '#1e293b', color: '#fff' }}
        />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
        <div style={{ backgroundColor: '#1e293b', padding: '24px', borderRadius: '8px' }}>
          <h3 style={{ marginTop: 0, color: '#38bdf8' }}>LLM Usage & Cost Attribution</h3>
          {finops ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>Accumulated Cost: <strong>${finops.accumulated_cost_usd} USD</strong></div>
              <div>Monthly Budget: <strong>${finops.monthly_budget_usd} USD</strong></div>
              <div>Hard Ceiling: <strong>${finops.hard_ceiling_usd} USD</strong></div>
              <div>Budget Remaining: <strong>${finops.budget_remaining_usd} USD</strong></div>
              <div>Total Tokens: <strong>{finops.total_tokens} tokens</strong> ({finops.total_input_tokens} in / {finops.total_output_tokens} out)</div>
              <div>Budget Decision: <span style={{ color: '#10b981', fontWeight: 'bold' }}>{finops.budget_decision}</span></div>
            </div>
          ) : (
            <div>Loading FinOps summary...</div>
          )}
        </div>

        <div style={{ backgroundColor: '#1e293b', padding: '24px', borderRadius: '8px' }}>
          <h3 style={{ marginTop: 0, color: '#38bdf8' }}>Tenant SLA Policy</h3>
          {sla && sla.sla_policy ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>SLA Tier: <span style={{ color: '#f59e0b', fontWeight: 'bold' }}>{sla.sla_policy.tier}</span></div>
              <div>Requests / Window: <strong>{sla.sla_policy.requests_per_window}</strong> ({sla.sla_policy.window_seconds}s window)</div>
              <div>Max Concurrent Executions: <strong>{sla.sla_policy.max_concurrent_executions}</strong></div>
              <div>Queue Priority Boost: <strong>+{sla.sla_policy.queue_priority_boost}</strong></div>
              <div>Execution Timeout: <strong>{sla.sla_policy.max_execution_timeout}s</strong></div>
              <div>Policy Version: <strong>{sla.sla_policy.policy_version}</strong></div>
            </div>
          ) : (
            <div>Loading SLA policy...</div>
          )}
        </div>
      </div>
    </div>
  );
};
