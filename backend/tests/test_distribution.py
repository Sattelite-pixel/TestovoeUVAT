from decimal import Decimal

import pytest

from app.schemas import TreeNodeOut
from app.services.distribution import distribute


def _node(
    id_: int,
    code: str,
    children: list[TreeNodeOut] | None = None,
    status: str = "active",
) -> TreeNodeOut:
    return TreeNodeOut(
        id=id_,
        code=code,
        name=code,
        status=status,
        parent_id=None,
        departments=[],
        children=children or [],
        amount=None,
    )


@pytest.fixture
def sample_tree() -> list[TreeNodeOut]:
    return [
        _node(
            1,
            "root",
            [
                _node(2, "branch-a", [_node(4, "leaf-a1"), _node(5, "leaf-a2")]),
                _node(3, "branch-b", [_node(6, "leaf-b1"), _node(7, "leaf-b2"), _node(8, "leaf-b3")]),
            ],
        )
    ]


def _leaf_amounts(amounts: dict[int, Decimal], tree: list[TreeNodeOut]) -> Decimal:
    def walk(node: TreeNodeOut) -> Decimal:
        if not node.children:
            return amounts.get(node.id, Decimal("0"))
        return sum(walk(c) for c in node.children)

    return sum(walk(r) for r in tree)


def test_split_preserves_total(sample_tree: list[TreeNodeOut]) -> None:
    amounts = distribute(sample_tree, [1], Decimal("100"), mode="leaves")
    assert amounts[1] == Decimal("100.00")
    assert _leaf_amounts(amounts, sample_tree) == Decimal("100.00")


def test_leaves_mode_equal_split(sample_tree: list[TreeNodeOut]) -> None:
    amounts = distribute(sample_tree, [1], Decimal("100"), mode="leaves")
    for leaf_id in (4, 5, 6, 7, 8):
        assert amounts[leaf_id] == Decimal("20.00")


def test_recursive_mode_differs_from_leaves(sample_tree: list[TreeNodeOut]) -> None:
    leaves = distribute(sample_tree, [1], Decimal("100"), mode="leaves")
    recursive = distribute(sample_tree, [1], Decimal("100"), mode="recursive")
    assert leaves != recursive
    assert recursive[1] == Decimal("100.00")
    assert _leaf_amounts(recursive, sample_tree) == Decimal("100.00")
    assert recursive[4] == Decimal("25.00")
    assert recursive[5] == Decimal("25.00")


def test_inactive_node_rejected(sample_tree: list[TreeNodeOut]) -> None:
    inactive = _node(9, "inactive", status="inactive")
    tree = [_node(1, "root", [inactive])]
    with pytest.raises(ValueError, match="inactive"):
        distribute(tree, [9], Decimal("100"))


def test_parent_aggregates_children(sample_tree: list[TreeNodeOut]) -> None:
    amounts = distribute(sample_tree, [2, 3], Decimal("100"), mode="leaves")
    assert amounts[2] == Decimal("50.00")
    assert amounts[3] == Decimal("50.00")
    assert amounts[1] == Decimal("100.00")
