// factory-console/src/components/MemoryView.tsx
import React, { useEffect, useState } from 'react';
import { fetchMemory } from '../api';

export const MemoryView: React.FC = () => {
  const [records, setRecords] = useState<any[]>([]);
  const [query, setQuery] = useState('');

  const loadMemory = (q: string = "") => fetchMemory(q).then(setRecords).catch(console.error);

  useEffect(() => { loadMemory(); }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    loadMemory(query);
  };

  return (
    <div style={{ padding: '24px' }}>
      <h2>Knowledge Graph & ADR Memory Explorer</h2>
      <form onSubmit={handleSearch} style={{ display: 'flex', gap: '12px', marginBottom: '24px' }}>
        <input
          type="text"
          placeholder="Search engineering memories, ADRs, patterns..."
          value={query}
          onChange={e => setQuery(e.target.value)}
          style={{ flex: 1, padding: '10px', borderRadius: '4px', border: '1px solid #334155', backgroundColor: '#1e293b', color: '#fff' }}
        />
        <button type="submit" style={{ backgroundColor: '#3b82f6', color: '#fff', border: 'none', padding: '10px 20px', borderRadius: '6px', cursor: 'pointer', fontWeight: 'bold' }}>Search</button>
      </form>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {records.map((r, idx) => (
          <div key={idx} style={{ backgroundColor: '#1e293b', padding: '16px', borderRadius: '8px' }}>
            <pre style={{ margin: 0, color: '#38bdf8', whiteSpace: 'pre-wrap' }}>{JSON.stringify(r, null, 2)}</pre>
          </div>
        ))}
      </div>
    </div>
  );
};
