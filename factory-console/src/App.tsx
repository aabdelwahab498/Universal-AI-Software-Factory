// factory-console/src/App.tsx
import React, { useState } from 'react';
import { DashboardView } from './components/DashboardView';
import { ProjectsView } from './components/ProjectsView';
import { GenerationView } from './components/GenerationView';
import { ExecutionsView } from './components/ExecutionsView';
import { AgentsView } from './components/AgentsView';
import { ApprovalsView } from './components/ApprovalsView';
import { MemoryView } from './components/MemoryView';
import { QualityView } from './components/QualityView';
import { SecurityView } from './components/SecurityView';
import { FinOpsView } from './components/FinOpsView';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState('dashboard');

  const renderView = () => {
    switch (activeTab) {
      case 'dashboard': return <DashboardView />;
      case 'projects': return <ProjectsView />;
      case 'generation': return <GenerationView />;
      case 'executions': return <ExecutionsView />;
      case 'agents': return <AgentsView />;
      case 'approvals': return <ApprovalsView />;
      case 'memory': return <MemoryView />;
      case 'quality': return <QualityView />;
      case 'security': return <SecurityView />;
      case 'finops': return <FinOpsView />;
      default: return <DashboardView />;
    }
  };

  return (
    <div style={{ display: 'flex', minHeight: '100vh', backgroundColor: '#0f172a', color: '#f8fafc' }}>
      {/* Sidebar Navigation */}
      <div style={{ width: '260px', backgroundColor: '#1e293b', borderRight: '1px solid #334155', padding: '24px 16px' }}>
        <h2 style={{ fontSize: '18px', fontWeight: 'bold', color: '#38bdf8', marginBottom: '24px', paddingLeft: '8px' }}>
          Universal AI Factory
        </h2>
        <nav style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
          {navItems.map(item => (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              style={{
                textAlign: 'left',
                padding: '12px 16px',
                borderRadius: '6px',
                border: 'none',
                backgroundColor: activeTab === item.id ? '#3b82f6' : 'transparent',
                color: activeTab === item.id ? '#ffffff' : '#94a3b8',
                fontWeight: activeTab === item.id ? 'bold' : 'normal',
                cursor: 'pointer'
              }}
            >
              {item.label}
            </button>
          ))}
        </nav>
      </div>

      {/* Main Content View */}
      <div style={{ flex: 1, overflowY: 'auto' }}>
        {renderView()}
      </div>
    </div>
  );
};

const navItems = [
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'projects', label: 'Projects' },
  { id: 'generation', label: 'Generation Engine' },
  { id: 'executions', label: 'Executions & DAG' },
  { id: 'agents', label: 'Agent Observability' },
  { id: 'approvals', label: 'Approval Gates' },
  { id: 'memory', label: 'Memory Explorer' },
  { id: 'quality', label: 'Quality Scorecards' },
  { id: 'security', label: 'Security Logs' },
  { id: 'finops', label: 'FinOps & SLA' }
];

export default App;
