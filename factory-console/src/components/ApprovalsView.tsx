// factory-console/src/components/ApprovalsView.tsx
import React, { useEffect, useState } from 'react';
import { fetchApprovals, decideApproval } from '../api';

export const ApprovalsView: React.FC = () => {
  const [approvals, setApprovals] = useState<any[]>([]);

  const loadApprovals = () => fetchApprovals().then(setApprovals).catch(console.error);

  useEffect(() => { loadApprovals(); }, []);

  const handleDecision = async (gateId: string, approved: boolean) => {
    const notes = prompt("Enter feedback notes for approval gate:") || "Approved via Control Plane Console";
    await decideApproval(gateId, approved, notes);
    loadApprovals();
  };

  return (
    <div style={{ padding: '24px' }}>
      <h2>Governance Checkpoints & Approval Gates</h2>
      {approvals.length === 0 ? (
        <div style={{ backgroundColor: '#1e293b', padding: '20px', borderRadius: '8px', color: '#94a3b8' }}>
          No pending approval gates currently requiring authorization. All checks clear.
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {approvals.map(g => (
            <div key={g.gate_id} style={{ backgroundColor: '#1e293b', padding: '20px', borderRadius: '8px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <h3 style={{ margin: '0 0 4px 0', color: '#f59e0b' }}>[{g.gate_type}] {g.title}</h3>
                <p style={{ margin: 0, color: '#cbd5e1' }}>{g.description}</p>
              </div>
              <div style={{ display: 'flex', gap: '8px' }}>
                <button onClick={() => handleDecision(g.gate_id, true)} style={{ ...btnStyle, backgroundColor: '#10b981' }}>Approve</button>
                <button onClick={() => handleDecision(g.gate_id, false)} style={{ ...btnStyle, backgroundColor: '#ef4444' }}>Reject</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

const btnStyle: React.CSSProperties = {
  color: '#fff',
  border: 'none',
  padding: '8px 16px',
  borderRadius: '6px',
  cursor: 'pointer',
  fontWeight: 'bold'
};
