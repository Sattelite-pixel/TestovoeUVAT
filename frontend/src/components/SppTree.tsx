"use client";

import { useState } from "react";
import { TreeNode } from "@/lib/api";
import { formatAmount } from "@/lib/utils";

interface Props {
  nodes: TreeNode[];
  checked: Set<number>;
  onToggle: (id: number) => void;
  level?: number;
}

export default function SppTree({ nodes, checked, onToggle, level = 1 }: Props) {
  return (
    <ul className="tree-list" role="tree">
      {nodes.map((node) => (
        <TreeNodeItem
          key={node.id}
          node={node}
          checked={checked}
          onToggle={onToggle}
          level={level}
        />
      ))}
    </ul>
  );
}

function TreeNodeItem({
  node,
  checked,
  onToggle,
  level,
}: {
  node: TreeNode;
  checked: Set<number>;
  onToggle: (id: number) => void;
  level: number;
}) {
  const hasChildren = node.children.length > 0;
  const [expanded, setExpanded] = useState(true);
  const isLeaf = !hasChildren;

  return (
    <li className="tree-item" role="treeitem" aria-expanded={hasChildren ? expanded : undefined}>
      <div
        className={[
          "tree-row",
          node.status === "inactive" ? "inactive" : "",
          isLeaf ? "tree-row--leaf" : "tree-row--branch",
        ].join(" ")}
        style={{ "--tree-level": level } as React.CSSProperties}
      >
        <div className="tree-row-main">
          <div className="tree-indent">
            {hasChildren ? (
              <button
                type="button"
                className="tree-toggle"
                onClick={() => setExpanded((v) => !v)}
                aria-label={expanded ? "Свернуть" : "Развернуть"}
              >
                {expanded ? "▾" : "▸"}
              </button>
            ) : (
              <span className="tree-toggle tree-toggle--placeholder" aria-hidden>
                •
              </span>
            )}
          </div>

          <label className="tree-label">
          <input
            type="checkbox"
            checked={checked.has(node.id)}
            onChange={() => onToggle(node.id)}
            disabled={node.status === "inactive"}
          />
          <span className="level-badge">Ур.{level}</span>
          <span className="node-type-badge">{isLeaf ? "Лист" : "Ветка"}</span>
          <span className="tree-code">{node.code}</span>
          <span className="tree-name">{node.name}</span>
          <span className={`badge ${node.status}`}>
            {node.status === "active" ? "Действующий" : "Недействующий"}
          </span>
          {node.amount != null && (
            <span className="tree-amount">{formatAmount(node.amount)} ₽</span>
          )}
        </label>
        </div>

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

      {hasChildren && expanded && (
        <div className="tree-children">
          <SppTree
            nodes={node.children}
            checked={checked}
            onToggle={onToggle}
            level={level + 1}
          />
        </div>
      )}
    </li>
  );
}
