// factory-console/src/api.ts
/** Factory Control Plane API Client */

export const API_BASE = "http://localhost:8000/api/v1";

export async function fetchSummary() {
  const res = await fetch(`${API_BASE}/dashboard/summary`);
  return res.json();
}

export async function fetchProjects() {
  const res = await fetch(`${API_BASE}/projects`);
  return res.json();
}

export async function createProject(project_id: str, name: str, description: str, requirements: str) {
  const res = await fetch(`${API_BASE}/projects`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ project_id, name, description, requirements })
  });
  return res.json();
}

export async function executeProject(project_id: str) {
  const res = await fetch(`${API_BASE}/projects/${project_id}/execute`, { method: 'POST' });
  return res.json();
}

export async function fetchAgents() {
  const res = await fetch(`${API_BASE}/agents`);
  return res.json();
}

export async function fetchApprovals() {
  const res = await fetch(`${API_BASE}/approvals`);
  return res.json();
}

export async function decideApproval(gate_id: str, approved: boolean, notes: string) {
  const res = await fetch(`${API_BASE}/approvals/${gate_id}/decide`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ approved, approver: "Founder Admin", feedback_notes: notes })
  });
  return res.json();
}

export async function fetchMemory(query: string = "") {
  const res = await fetch(`${API_BASE}/memory?q=${encodeURIComponent(query)}`);
  return res.json();
}

export async function fetchSecurityLogs() {
  const res = await fetch(`${API_BASE}/security/logs`);
  return res.json();
}
