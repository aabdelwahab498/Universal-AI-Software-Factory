// factory-console/src/components/ProjectsView.tsx
import React, { useEffect, useState } from 'react';
import { fetchProjects, createProject, executeProject } from '../api';

export const ProjectsView: React.FC = () => {
  const [projects, setProjects] = useState<any[]>([]);
  const [name, setName] = useState('');
  const [reqs, setReqs] = useState('');

  const loadProjects = () => fetchProjects().then(setProjects).catch(console.error);

  useEffect(() => { loadProjects(); }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name) return;
    const p_id = `proj-${Date.now().toString().slice(-6)}`;
    await createProject(p_id, name, name, reqs || "Standard software requirements");
    setName('');
    setReqs('');
    loadProjects();
  };

  const handleExecute = async (p_id: string) => {
    alert(`Triggering pipeline execution for project ${p_id}...`);
    await executeProject(p_id);
    alert(`Execution complete for ${p_id}!`);
  };

  return (
    <div style={{ padding: '24px' }}>
      <h2>Project Management & Pipeline Launcher</h2>
      <form onSubmit={handleCreate} style={{ backgroundColor: '#1e293b', padding: '20px', borderRadius: '8px', marginBottom: '24px' }}>
        <h3>Create New Project</h3>
        <div style={{ marginBottom: '12px' }}>
          <input
            type="text"
            placeholder="Project Name"
            value={name}
            onChange={e => setName(e.target.value)}
            style={inputStyle}
          />
        </div>
        <div style={{ marginBottom: '12px' }}>
          <textarea
            placeholder="Software Requirements"
            value={reqs}
            onChange={e => setReqs(e.target.value)}
            style={{ ...inputStyle, height: '80px' }}
          />
        </div>
        <button type="submit" style={btnStyle}>Create Project</button>
      </form>

      <h3>Managed Projects</h3>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {projects.map(p => (
          <div key={p.project_id} style={{ backgroundColor: '#1e293b', padding: '16px', borderRadius: '8px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <h4 style={{ margin: 0 }}>{p.name} <small style={{ color: '#94a3b8' }}>({p.project_id})</small></h4>
              <p style={{ margin: '4px 0 0 0', color: '#cbd5e1' }}>{p.description}</p>
            </div>
            <button onClick={() => handleExecute(p.project_id)} style={btnStyle}>Execute Pipeline</button>
          </div>
        ))}
      </div>
    </div>
  );
};

const inputStyle: React.CSSProperties = {
  width: '100%',
  padding: '10px',
  borderRadius: '4px',
  border: '1px solid #334155',
  backgroundColor: '#0f172a',
  color: '#f8fafc'
};

const btnStyle: React.CSSProperties = {
  backgroundColor: '#3b82f6',
  color: '#fff',
  border: 'none',
  padding: '10px 18px',
  borderRadius: '6px',
  cursor: 'pointer',
  fontWeight: 'bold'
};
