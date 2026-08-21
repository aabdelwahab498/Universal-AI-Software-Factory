// factory-console/src/components/DashboardView.tsx
import React, { useEffect, useState } from 'react';
import { fetchSummary } from '../api';

export const DashboardView: React.FC = () => {
  const [summary, setSummary] = useState<any>(null);

  useEffect(() => {
    fetchSummary().then(setSummary).catch(console.error);
  }, []);

  if (!summary) return <div style={{ padding: '20px' }}>Loading Control Plane Telemetry...</div>;

  return (
    <div style={{ padding: '24px' }}>
      <h2>Factory Runtime Overview</h2>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginTop: '20px' }}>
        <div style={cardStyle}>
          <h3>Total Projects</h3>
          <p style={valStyle}>{summary.total_projects}</p>
        </div>
        <div style={cardStyle}>
          <h3>Agent Roles</h3>
          <p style={valStyle}>{summary.total_agent_roles}</p>
        </div>
        <div style={cardStyle}>
          <h3>Pending Gates</h3>
          <p style={valStyle}>{summary.pending_approval_gates}</p>
        </div>
        <div style={cardStyle}>
          <h3>Quality Avg</h3>
          <p style={valStyle}>{summary.overall_quality_avg}%</p>
        </div>
      </div>
      <div style={{ ...cardStyle, marginTop: '24px' }}>
        <h3>LLM Telemetry & Economics</h3>
        <p>Token Usage: <strong>{summary.llm_token_usage_total} tokens</strong></p>
        <p>Estimated USD Cost: <strong>${summary.estimated_llm_cost_usd}</strong></p>
        <p>System Status: <span style={{ color: '#10b981', fontWeight: 'bold' }}>{summary.system_status}</span></p>
      </div>
    </div>
  );
};

const cardStyle: React.CSSProperties = {
  backgroundColor: '#1e293b',
  padding: '20px',
  borderRadius: '8px',
  boxShadow: '0 4px 6px -1px rgba(0,0,0,0.1)'
};

const valStyle: React.CSSProperties = {
  fontSize: '32px',
  fontWeight: 'bold',
  margin: '8px 0 0 0',
  color: '#38bdf8'
};
