// factory-console/src/components/AgentsView.tsx
import React, { useEffect, useState } from 'react';
import { fetchAgents } from '../api';

export const AgentsView: React.FC = () => {
  const [agents, setAgents] = useState<any[]>([]);

  useEffect(() => {
    fetchAgents().then(setAgents).catch(console.error);
  }, []);

  return (
    <div style={{ padding: '24px' }}>
      <h2>Agent Observability & Workforce Explorer</h2>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px', marginTop: '16px' }}>
        {agents.map(a => (
          <div key={a.role_name} style={{ backgroundColor: '#1e293b', padding: '20px', borderRadius: '8px' }}>
            <h3 style={{ margin: '0 0 8px 0', color: '#38bdf8' }}>{a.title}</h3>
            <p style={{ margin: '0 0 12px 0', color: '#cbd5e1', fontSize: '14px' }}>{a.description}</p>
            <p style={{ margin: 0, fontSize: '12px', color: '#94a3b8' }}>
              <strong>Responsibilities:</strong> {a.primary_responsibilities ? a.primary_responsibilities.join(', ') : 'Standard'}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
};
