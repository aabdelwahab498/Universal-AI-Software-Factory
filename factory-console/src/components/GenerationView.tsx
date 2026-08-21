// factory-console/src/components/GenerationView.tsx
import React, { useState } from 'react';
import { generateProjectFromBrief } from '../api';

export const GenerationView: React.FC = () => {
  const [prompt, setPrompt] = useState(
    "Build an enterprise CRM application named EnterpriseCRM with React TypeScript frontend, Python FastAPI backend, PostgreSQL database, JWT authentication, and Gemini AI assistant."
  );
  const [projectName, setProjectName] = useState("EnterpriseCRM");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim()) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const res = await generateProjectFromBrief(prompt, projectName || undefined);
      setResult(res);
    } catch (err: any) {
      setError(err.message || 'Generation failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '24px' }}>
      <h2>Real-time AI Software Generation Engine</h2>

      <form onSubmit={handleGenerate} style={{ backgroundColor: '#1e293b', padding: '24px', borderRadius: '8px', marginBottom: '24px' }}>
        <div style={{ marginBottom: '16px' }}>
          <label style={{ display: 'block', marginBottom: '8px', color: '#94a3b8', fontWeight: 'bold' }}>Project Name</label>
          <input
            type="text"
            placeholder="e.g. AxiomCRM"
            value={projectName}
            onChange={e => setProjectName(e.target.value)}
            style={inputStyle}
          />
        </div>

        <div style={{ marginBottom: '16px' }}>
          <label style={{ display: 'block', marginBottom: '8px', color: '#94a3b8', fontWeight: 'bold' }}>Natural-Language Project Brief</label>
          <textarea
            placeholder="Describe the software application to generate..."
            value={prompt}
            onChange={e => setPrompt(e.target.value)}
            style={{ ...inputStyle, height: '120px', fontFamily: 'sans-serif' }}
          />
        </div>

        <button type="submit" disabled={loading} style={{ ...btnStyle, backgroundColor: loading ? '#64748b' : '#3b82f6' }}>
          {loading ? 'Generating Software Application...' : 'Generate Project'}
        </button>
      </form>

      {error && (
        <div style={{ backgroundColor: '#451a1a', border: '1px solid #f87171', color: '#fca5a5', padding: '16px', borderRadius: '8px', marginBottom: '24px' }}>
          <strong>Generation Error:</strong> {error}
        </div>
      )}

      {result && (
        <div style={{ backgroundColor: '#1e293b', padding: '24px', borderRadius: '8px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
            <h3 style={{ margin: 0, color: '#38bdf8' }}>{result.project_name} ({result.project_id})</h3>
            <span style={{ backgroundColor: result.status === 'COMPLETED' ? '#065f46' : '#991b1b', color: result.status === 'COMPLETED' ? '#34d399' : '#f87171', padding: '6px 12px', borderRadius: '4px', fontWeight: 'bold' }}>
              {result.status}
            </span>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px', marginBottom: '20px' }}>
            <div style={statBoxStyle}>
              <span style={statLabelStyle}>Request ID</span>
              <strong style={statValStyle}>{result.request_id}</strong>
            </div>
            <div style={statBoxStyle}>
              <span style={statLabelStyle}>Written Files</span>
              <strong style={statValStyle}>{result.written_files?.length || 0} files</strong>
            </div>
            <div style={statBoxStyle}>
              <span style={statLabelStyle}>Security Scan</span>
              <strong style={{ ...statValStyle, color: result.security_results?.secret_scan === 'PASSED' ? '#34d399' : '#f87171' }}>
                {result.security_results?.secret_scan || 'UNKNOWN'}
              </strong>
            </div>
          </div>

          {result.output_directory && (
            <div style={{ marginBottom: '16px' }}>
              <span style={{ color: '#94a3b8' }}>Output Directory:</span> <code style={codeStyle}>{result.output_directory}</code>
            </div>
          )}

          {result.artifacts && result.artifacts.length > 0 && (
            <div>
              <h4 style={{ color: '#cbd5e1', marginBottom: '12px' }}>Generated Artifacts Registry ({result.artifacts.length})</h4>
              <div style={{ maxHeight: '240px', overflowY: 'auto', backgroundColor: '#0f172a', borderRadius: '6px', padding: '12px' }}>
                {result.artifacts.map((art: any, idx: number) => (
                  <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 8px', borderBottom: '1px solid #1e293b' }}>
                    <span style={{ fontFamily: 'monospace', color: '#e2e8f0' }}>{art.path}</span>
                    <span style={{ color: '#94a3b8', fontSize: '13px' }}>{art.lines} lines | {art.type}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

const inputStyle: React.CSSProperties = {
  width: '100%',
  padding: '12px',
  borderRadius: '6px',
  border: '1px solid #334155',
  backgroundColor: '#0f172a',
  color: '#f8fafc',
  fontSize: '14px'
};

const btnStyle: React.CSSProperties = {
  color: '#fff',
  border: 'none',
  padding: '12px 24px',
  borderRadius: '6px',
  cursor: 'pointer',
  fontWeight: 'bold',
  fontSize: '15px'
};

const statBoxStyle: React.CSSProperties = {
  backgroundColor: '#0f172a',
  padding: '12px 16px',
  borderRadius: '6px'
};

const statLabelStyle: React.CSSProperties = {
  display: 'block',
  fontSize: '12px',
  color: '#94a3b8',
  marginBottom: '4px'
};

const statValStyle: React.CSSProperties = {
  fontSize: '15px',
  color: '#f8fafc'
};

const codeStyle: React.CSSProperties = {
  backgroundColor: '#0f172a',
  padding: '4px 8px',
  borderRadius: '4px',
  color: '#38bdf8',
  fontFamily: 'monospace'
};
