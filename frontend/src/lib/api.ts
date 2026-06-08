export interface Department {
  id: number;
  code: string;
  name: string;
}

export interface TreeNode {
  id: number;
  code: string;
  name: string;
  status: "active" | "inactive";
  parent_id: number | null;
  departments: Department[];
  children: TreeNode[];
  amount: number | null;
}

export type DistributionMode = "leaves" | "recursive";

export interface CalculationSummary {
  id: string;
  session_id: string;
  created_at: string;
  status: string;
  spp_as_of_date: string;
  total_amount: number;
  selected_spp_ids: number[];
  distribution_mode: DistributionMode;
  label: string | null;
}

export interface CalculationDetail extends CalculationSummary {
  snapshot: TreeNode[];
}

export interface DistributeResult {
  redis_id: string;
  as_of_date: string;
  total_amount: number;
  selected_ids: number[];
  distribution_mode: DistributionMode;
  tree: TreeNode[];
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

export async function getDates(): Promise<string[]> {
  const data = await fetchJson<{ dates: string[] }>("/api/dates");
  return data.dates;
}

export async function getTree(asOfDate: string): Promise<TreeNode[]> {
  const data = await fetchJson<{ nodes: TreeNode[] }>(
    `/api/tree?as_of_date=${asOfDate}`
  );
  return data.nodes;
}

export async function distribute(
  selectedIds: number[],
  totalAmount: number,
  asOfDate: string,
  distributionMode: DistributionMode = "leaves"
): Promise<DistributeResult> {
  return fetchJson<DistributeResult>("/api/distribute", {
    method: "POST",
    body: JSON.stringify({
      selected_ids: selectedIds,
      total_amount: totalAmount,
      as_of_date: asOfDate,
      distribution_mode: distributionMode,
    }),
  });
}

export async function saveCalculation(
  redisId: string,
  sessionId: string,
  label?: string
): Promise<{ id: string }> {
  return fetchJson("/api/save", {
    method: "POST",
    body: JSON.stringify({
      redis_id: redisId,
      session_id: sessionId,
      label,
    }),
  });
}

export async function listCalculations(
  sessionId: string
): Promise<CalculationSummary[]> {
  return fetchJson(`/api/calculations?session_id=${sessionId}`);
}

export async function getCalculation(id: string): Promise<CalculationDetail> {
  return fetchJson(`/api/calculations/${id}`);
}

export function getExportUrl(id: string): string {
  return `${API_URL}/api/calculations/${id}/export`;
}

export function getSseUrl(sessionId: string): string {
  return `${API_URL}/api/events?session_id=${sessionId}`;
}
