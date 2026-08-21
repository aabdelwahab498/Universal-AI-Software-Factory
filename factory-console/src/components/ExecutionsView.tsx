// factory-console/src/components/ExecutionsView.tsx
import React from 'react';

export const ExecutionsView: React.FC = () => {
  const sampleExecutions = [
    { id: 'exec-101', project: 'proj-saas-benchmark', agent: 'BackendEngineerAgent', state: 'COMPLETED', duration: '1.4s' },
    { id: 'exec-102', project: 'proj-saas-benchmark', agent: 'QAEngineerAgent', state: 'RUNNING', duration: '0.8s' },
    { id: 'exec-103', project: 'proj-crud-app', agent: 'SolutionArchitectAgent', state: 'PLANNED', duration: '-' }
  ];

  return (
    <div style={{ padding: '24px' }}>
      <h2>Live Runtime Executions & Timeline DAG</h2>
      <table style={{ width: '100%', borderCollapse: 'collapse', backgroundColor: '#1e293b', borderRadius: '8px', overflow: 'hidden' }}>
        <thead>
          <tr style={{ backgroundColor: '#334155', textAlign: 'left' }}>
            <th style={thStyle}>Execution ID</th>
            <th style={thStyle}>Project ID</th>
            <th style={thStyle}>Assigned Agent</th>
            <th style={thStyle}>State</th>
            <th style={thStyle}>Duration</th>
          </tr>
        </thead>
        <tbody>
          {sampleExecutions.map(e => (
            <tr key={e.id} style={{ borderBottom: '1px solid #334155' }}>
              <td style={tdStyle}>{e.id}</td>
              <td style={tdStyle}>{e.project}</td>
              <td style={tdStyle}>{e.agent}</td>
              <td style={tdStyle}>
                <span style={{ color: e.state === 'COMPLETED' ? '#10b981' : e.state === 'RUNNING' ? '#f59e0b' : '#94a3b8', fontWeight: 'bold' }}>
                  {e.state}
                </span>
              </td>
              <td style={tdStyle}>{e.duration}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

const thStyle: React.CSSProperties = { padding: '12px 16px', color: '#94a3b8' };
const tdStyle: React.CSSProperties = { padding: '12px 16px' };
