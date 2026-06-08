from datetime import date
from decimal import Decimal

from app.database import get_pool
from app.schemas import DepartmentOut, TreeNodeOut


async def get_available_dates() -> list[date]:
    pool = get_pool()
    rows = await pool.fetch(
        """
        SELECT DISTINCT valid_from AS d
        FROM spp_versions
        ORDER BY d DESC
        """
    )
    return [row["d"] for row in rows]


async def get_tree(as_of_date: date) -> list[TreeNodeOut]:
    pool = get_pool()

    version_rows = await pool.fetch(
        """
        SELECT sv.spp_id, s.code, sv.name, sv.parent_spp_id, sv.status::text
        FROM spp_versions sv
        JOIN spp s ON s.id = sv.spp_id
        WHERE sv.valid_from <= $1
          AND (sv.valid_to IS NULL OR sv.valid_to >= $1)
        ORDER BY s.code
        """,
        as_of_date,
    )

    dept_rows = await pool.fetch(
        """
        SELECT sdl.spp_id, d.id, d.code, d.name
        FROM spp_department_links sdl
        JOIN departments d ON d.id = sdl.department_id
        WHERE sdl.valid_from <= $1
          AND (sdl.valid_to IS NULL OR sdl.valid_to >= $1)
        """,
        as_of_date,
    )

    dept_map: dict[int, list[DepartmentOut]] = {}
    for row in dept_rows:
        dept_map.setdefault(row["spp_id"], []).append(
            DepartmentOut(id=row["id"], code=row["code"], name=row["name"])
        )

    nodes: dict[int, TreeNodeOut] = {}
    for row in version_rows:
        nodes[row["spp_id"]] = TreeNodeOut(
            id=row["spp_id"],
            code=row["code"],
            name=row["name"],
            status=row["status"],
            parent_id=row["parent_spp_id"],
            departments=dept_map.get(row["spp_id"], []),
            children=[],
            amount=None,
        )

    roots: list[TreeNodeOut] = []
    for node in nodes.values():
        if node.parent_id is None:
            roots.append(node)
        elif node.parent_id in nodes:
            nodes[node.parent_id].children.append(node)

    def sort_children(n: TreeNodeOut) -> None:
        n.children.sort(key=lambda x: x.code)
        for child in n.children:
            sort_children(child)

    for root in roots:
        sort_children(root)
    roots.sort(key=lambda x: x.code)
    return roots


def apply_amounts_to_tree(
    roots: list[TreeNodeOut], amounts: dict[int, Decimal]
) -> list[TreeNodeOut]:
    def walk(node: TreeNodeOut) -> TreeNodeOut:
        return TreeNodeOut(
            id=node.id,
            code=node.code,
            name=node.name,
            status=node.status,
            parent_id=node.parent_id,
            departments=node.departments,
            amount=amounts.get(node.id),
            children=[walk(c) for c in node.children],
        )

    return [walk(r) for r in roots]
