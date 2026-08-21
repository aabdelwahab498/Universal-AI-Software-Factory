// factory-console/src/components/ExecutionsView.tsx
import React, { useEffect, useState } from 'react';
import { fetchExecutions } from '../api';

export const ExecutionsView: React.FC = () => {
  const [executions, setExecutions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const loadExecutions = () => {
    fetchExecutions()
      .then(res => {
        setExecutions(res);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  };

  useEffect(() => {
    loadExecutions();
    const interval = setInterval(loadExecutions, 2000); // Realtime polling per API contract
    return () => clearInterval(interval);
  }, []);

  return (
    <div style={{ padding: '24px' }}>
      <h2>Live Runtime Executions & Timeline DAG</h2>
      {loading && executions.length === 0 ? (
        <div style={{ color: '#94a3b8' }}>Loading execution history...</div>
      ) : executions.length === 0 ? (
        <div style={{ backgroundColor: '#1e293b', padding: '20px', borderRadius: '8px', color: '#94a3b8' }}>
          No active or historical executions recorded. Generate or execute a project to view DAG traces.
        </div>
      ) : (
        <table style={{ width: '100%', borderCollapse: 'collapse', backgroundColor: '#1e293b', borderRadius: '8px', overflow: 'hidden' }}>
          <thead>
            <tr style={{ backgroundColor: '#334155', textAlign: 'left' }}>
              <th style={thStyle}>Execution ID</th>
              <th style={thStyle}>Run / Agent</th>
              <th style={thStyle}>Status</th>
              <th style={thStyle}>Latency / Created</th>
              <th style={thStyle}>Tenant</th>
            </tr>
          </thead>
          <tbody>
            {executions.map((e, idx) => (
              <tr key={e.run_id || e.execution_id || idx} style={{ borderBottom: '1px solid #334155' }}>
                <td style={tdStyle}>{e.execution_id || e.run_id || 'exec-live'}</td>
                <td style={tdStyle}>{e.agent_name || e.project_id || 'System Pipeline'}</td>
                <td style={tdStyle}>
                  <span style={{ color: e.status === 'COMPLETED' ? '#10b981' : e.status === 'RUNNING' ? '#f59e0b' : '#94a3b8', fontWeight: 'bold' }}>
                    {e.status}
                  </span>
                </td>
                <td style={tdStyle}>{e.latency_seconds ? `${e.latency_seconds}s` : new Date((e.created_at || e.started_at || Date.now() / 1000) * 1000).toLocaleTimeString()}</td>
                <td style={tdStyle}>{e.tenant_id || 'TNT-DEFAULT'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
};

const thStyle: React.CSSProperties = { padding: '12px 16px', color: '#94a3b8' };
const tdStyle: React.CSSProperties = { padding: '12px 16px' };
