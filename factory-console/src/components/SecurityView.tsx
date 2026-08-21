// factory-console/src/components/SecurityView.tsx
import React, { useEffect, useState } from 'react';
import { fetchSecurityLogs } from '../api';

export const SecurityView: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);

  useEffect(() => {
    fetchSecurityLogs().then(setLogs).catch(console.error);
  }, []);

  return (
    <div style={{ padding: '24px' }}>
      <h2>Security RBAC Audit Logs & Policy Enforcement</h2>
      <table style={{ width: '100%', borderCollapse: 'collapse', backgroundColor: '#1e293b', borderRadius: '8px', overflow: 'hidden' }}>
        <thead>
          <tr style={{ backgroundColor: '#334155', textAlign: 'left' }}>
            <th style={thStyle}>Entry ID</th>
            <th style={thStyle}>Agent Role</th>
            <th style={thStyle}>Action</th>
            <th style={thStyle}>Resource</th>
            <th style={thStyle}>Status</th>
          </tr>
        </thead>
        <tbody>
          {logs.map(l => (
            <tr key={l.entry_id} style={{ borderBottom: '1px solid #334155' }}>
              <td style={tdStyle}>{l.entry_id}</td>
              <td style={tdStyle}>{l.agent_role}</td>
              <td style={tdStyle}>{l.action}</td>
              <td style={tdStyle}>{l.resource}</td>
              <td style={tdStyle}>
                <span style={{ color: l.status === 'ALLOWED' ? '#10b981' : '#ef4444', fontWeight: 'bold' }}>
                  {l.status}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

const thStyle: React.CSSProperties = { padding: '12px 16px', color: '#94a3b8' };
const tdStyle: React.CSSProperties = { padding: '12px 16px' };
