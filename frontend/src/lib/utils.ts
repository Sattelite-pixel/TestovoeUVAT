const SESSION_KEY = "spp_session_id";

export function getSessionId(): string {
  if (typeof window === "undefined") return "";
  let id = localStorage.getItem(SESSION_KEY);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

export function collectSelectedIds(
  nodes: { id: number; children: { id: number; children: unknown[] }[] }[],
  checked: Set<number>
): number[] {
  const result: number[] = [];
  function walk(
    node: { id: number; children: { id: number; children: unknown[] }[] }
  ) {
    if (checked.has(node.id)) {
      result.push(node.id);
      return;
    }
    for (const child of node.children) {
      walk(child as typeof node);
    }
  }
  for (const root of nodes) {
    walk(root);
  }
  return result;
}

export function formatAmount(value: number | null | undefined): string {
  if (value == null) return "—";
  return new Intl.NumberFormat("ru-RU", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(value);
}

export function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString("ru-RU", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
  });
}

export function formatDateTime(iso: string): string {
  return new Date(iso).toLocaleString("ru-RU");
}
