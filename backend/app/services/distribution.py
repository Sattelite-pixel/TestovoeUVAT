from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from app.schemas import TreeNodeOut


TWO_PLACES = Decimal("0.01")


def _round2(value: Decimal) -> Decimal:
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def _split_amount(total: Decimal, count: int) -> list[Decimal]:
    """Split total equally with remainder distributed to first items."""
    if count <= 0:
        return []
    base = _round2(total / Decimal(count))
    parts = [base] * count
    diff = _round2(total - sum(parts))
    cents = int(diff / TWO_PLACES)
    sign = 1 if cents >= 0 else -1
    for i in range(abs(cents)):
        parts[i % count] = _round2(parts[i % count] + Decimal(sign) * TWO_PLACES)
    return parts


def _collect_subtree_ids(node: TreeNodeOut) -> set[int]:
    ids = {node.id}
    for child in node.children:
        ids.update(_collect_subtree_ids(child))
    return ids


def _find_node(roots: list[TreeNodeOut], node_id: int) -> TreeNodeOut | None:
    for root in roots:
        if root.id == node_id:
            return root
        found = _find_in_children(root, node_id)
        if found:
            return found
    return None


def _find_in_children(node: TreeNodeOut, node_id: int) -> TreeNodeOut | None:
    for child in node.children:
        if child.id == node_id:
            return child
        found = _find_in_children(child, node_id)
        if found:
            return found
    return None


def _get_active_leaves(node: TreeNodeOut) -> list[TreeNodeOut]:
    if not node.children:
        return [node] if node.status == "active" else []
    leaves: list[TreeNodeOut] = []
    for child in node.children:
        leaves.extend(_get_active_leaves(child))
    return leaves


def _distribute_to_leaves(node: TreeNodeOut, amount: Decimal, amounts: dict[int, Decimal]) -> None:
    leaves = _get_active_leaves(node)
    if not leaves:
        return
    parts = _split_amount(amount, len(leaves))
    for leaf, part in zip(leaves, parts):
        amounts[leaf.id] = amounts.get(leaf.id, Decimal("0")) + part


def _aggregate_up(node: TreeNodeOut, amounts: dict[int, Decimal]) -> Decimal:
    if not node.children:
        return amounts.get(node.id, Decimal("0"))
    total = Decimal("0")
    for child in node.children:
        total += _aggregate_up(child, amounts)
    amounts[node.id] = _round2(total)
    return amounts[node.id]


def distribute(
    roots: list[TreeNodeOut],
    selected_ids: list[int],
    total_amount: Decimal,
) -> dict[int, Decimal]:
    """
    Divide total among selected branches equally, then recursively
    distribute each branch share to its active leaves.
    Parent nodes aggregate children sums.
    """
    if not selected_ids:
        return {}

    selected_nodes: list[TreeNodeOut] = []
    for sid in selected_ids:
        node = _find_node(roots, sid)
        if node is None:
            raise ValueError(f"SPP element {sid} not found in tree")
        if node.status != "active":
            raise ValueError(f"SPP element {sid} is inactive")
        selected_nodes.append(node)

    amounts: dict[int, Decimal] = {}
    branch_shares = _split_amount(total_amount, len(selected_nodes))

    for node, share in zip(selected_nodes, branch_shares):
        _distribute_to_leaves(node, share, amounts)

    for root in roots:
        _aggregate_up(root, amounts)

    return {k: _round2(v) for k, v in amounts.items() if v > 0}


def tree_to_snapshot(roots: list[TreeNodeOut]) -> list[dict[str, Any]]:
    def serialize(node: TreeNodeOut) -> dict[str, Any]:
        return {
            "id": node.id,
            "code": node.code,
            "name": node.name,
            "status": node.status,
            "parent_id": node.parent_id,
            "amount": float(node.amount) if node.amount is not None else None,
            "departments": [d.model_dump() for d in node.departments],
            "children": [serialize(c) for c in node.children],
        }

    return [serialize(r) for r in roots]
