// factory-console/src/api.ts
/** Factory Control Plane API Client for Universal AI Software Factory */

export const API_BASE = (process.env.REACT_APP_FACTORY_API_URL || "http://localhost:8000").replace(/\/$/, "") + "/api/v1";

export async function fetchSummary() {
  const res = await fetch(`${API_BASE}/dashboard/summary`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchProjects() {
  const res = await fetch(`${API_BASE}/projects`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchProject(projectId: string) {
  const res = await fetch(`${API_BASE}/projects/${projectId}`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function createProject(project_id: string, name: string, description: string, requirements: string) {
  const res = await fetch(`${API_BASE}/projects`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ project_id, name, description, requirements })
  });
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function generateProjectFromBrief(prompt: string, project_name?: string, output_dir?: string) {
  const res = await fetch(`${API_BASE}/projects/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, project_name, output_dir })
  });
  const data = await res.json();
  if (!res.ok) {
    const errorMsg = Array.isArray(data.detail) ? data.detail.join(', ') : (data.detail || JSON.stringify(data));
    throw new Error(errorMsg);
  }
  return data;
}

export async function executeProject(project_id: string) {
  const res = await fetch(`${API_BASE}/projects/${project_id}/execute`, { method: 'POST' });
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchExecutions() {
  const res = await fetch(`${API_BASE}/executions`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchExecution(executionId: string) {
  const res = await fetch(`${API_BASE}/executions/${executionId}`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchAgents() {
  const res = await fetch(`${API_BASE}/agents`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchApprovals(projectId: string = "global") {
  const res = await fetch(`${API_BASE}/approvals?project_id=${projectId}`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function decideApproval(gate_id: string, approved: boolean, notes: string) {
  const res = await fetch(`${API_BASE}/approvals/${gate_id}/decide`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ approved, approver: "Founder Admin", feedback_notes: notes })
  });
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchMemory(query: string = "") {
  const res = await fetch(`${API_BASE}/memory?q=${encodeURIComponent(query)}`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchQualityReports(projectId: string = "global") {
  const res = await fetch(`${API_BASE}/quality?project_id=${projectId}`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchSecurityLogs(limit: number = 100) {
  const res = await fetch(`${API_BASE}/security/logs?limit=${limit}`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchTenantFinOps(tenantId: string = "TNT-DEFAULT") {
  const res = await fetch(`${API_BASE}/tenant/finops?tenant_id=${tenantId}`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}

export async function fetchTenantSLA(tenantId: string = "TNT-DEFAULT") {
  const res = await fetch(`${API_BASE}/tenant/sla?tenant_id=${tenantId}`);
  if (!res.ok) throw new Error(`HTTP Error ${res.status}`);
  return res.json();
}
