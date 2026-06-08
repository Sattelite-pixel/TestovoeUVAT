"use client";

import { TreeNode } from "@/lib/api";
import { formatAmount } from "@/lib/utils";

interface Props {
  nodes: TreeNode[];
  checked: Set<number>;
  onToggle: (id: number) => void;
  level?: number;
}

export default function SppTree({ nodes, checked, onToggle, level = 0 }: Props) {
  return (
    <ul className="tree-list" style={{ paddingLeft: level === 0 ? 0 : "1.25rem" }}>
      {nodes.map((node) => (
        <li key={node.id} className="tree-item">
          <div className={`tree-row ${node.status === "inactive" ? "inactive" : ""}`}>
            <label className="tree-label">
              <input
                type="checkbox"
                checked={checked.has(node.id)}
                onChange={() => onToggle(node.id)}
                disabled={node.status === "inactive"}
              />
              <span className="tree-code">{node.code}</span>
              <span className="tree-name">{node.name}</span>
              <span className={`badge ${node.status}`}>
                {node.status === "active" ? "Действующий" : "Недействующий"}
              </span>
              {node.amount != null && (
                <span className="tree-amount">{formatAmount(node.amount)}</span>
              )}
            </label>
            {node.departments.length > 0 && (
              <div className="tree-depts">
                {node.departments.map((d) => (
                  <span key={d.id} className="dept-tag">
                    {d.name}
                  </span>
                ))}
              </div>
            )}
          </div>
          {node.children.length > 0 && (
            <SppTree
              nodes={node.children}
              checked={checked}
              onToggle={onToggle}
              level={level + 1}
            />
          )}
        </li>
      ))}
    </ul>
  );
}
