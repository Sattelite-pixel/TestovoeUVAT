import json
import uuid
from datetime import date
from decimal import Decimal
from typing import Any

from app.database import get_pool
from app.schemas import CalculationDetail, CalculationSummary, TreeNodeOut


def _parse_snapshot(raw: Any) -> list[TreeNodeOut]:
    if isinstance(raw, str):
        raw = json.loads(raw)
    return [TreeNodeOut.model_validate(node) for node in raw]


async def save_to_db(
    session_id: str,
    as_of_date: date,
    total_amount: Decimal,
    selected_ids: list[int],
    snapshot: list[dict[str, Any]],
    distribution_mode: str = "leaves",
    label: str | None = None,
) -> str:
    pool = get_pool()
    calc_id = str(uuid.uuid4())
    await pool.execute(
        """
        INSERT INTO calculation_snapshots
            (id, session_id, status, spp_as_of_date, total_amount,
             selected_spp_ids, distribution_mode, snapshot, label)
        VALUES ($1, $2, 'saved', $3, $4, $5, $6, $7::jsonb, $8)
        """,
        uuid.UUID(calc_id),
        session_id,
        as_of_date,
        total_amount,
        selected_ids,
        distribution_mode,
        json.dumps(snapshot, ensure_ascii=False),
        label,
    )
    return calc_id


async def list_calculations(session_id: str | None = None) -> list[CalculationSummary]:
    pool = get_pool()
    if session_id:
        rows = await pool.fetch(
            """
            SELECT id, session_id, created_at, status::text, spp_as_of_date,
                   total_amount, selected_spp_ids, distribution_mode, label
            FROM calculation_snapshots
            WHERE session_id = $1 AND status = 'saved'
            ORDER BY created_at DESC
            """,
            session_id,
        )
    else:
        rows = await pool.fetch(
            """
            SELECT id, session_id, created_at, status::text, spp_as_of_date,
                   total_amount, selected_spp_ids, distribution_mode, label
            FROM calculation_snapshots
            WHERE status = 'saved'
            ORDER BY created_at DESC
            LIMIT 100
            """
        )

    return [
        CalculationSummary(
            id=str(row["id"]),
            session_id=row["session_id"],
            created_at=row["created_at"].isoformat(),
            status=row["status"],
            spp_as_of_date=row["spp_as_of_date"],
            total_amount=row["total_amount"],
            selected_spp_ids=list(row["selected_spp_ids"]),
            distribution_mode=row["distribution_mode"] or "leaves",
            label=row["label"],
        )
        for row in rows
    ]


async def get_calculation(calc_id: str) -> CalculationDetail | None:
    pool = get_pool()
    row = await pool.fetchrow(
        """
        SELECT id, session_id, created_at, status::text, spp_as_of_date,
               total_amount, selected_spp_ids, distribution_mode, snapshot, label
        FROM calculation_snapshots
        WHERE id = $1
        """,
        uuid.UUID(calc_id),
    )
    if row is None:
        return None

    return CalculationDetail(
        id=str(row["id"]),
        session_id=row["session_id"],
        created_at=row["created_at"].isoformat(),
        status=row["status"],
        spp_as_of_date=row["spp_as_of_date"],
        total_amount=row["total_amount"],
        selected_spp_ids=list(row["selected_spp_ids"]),
        distribution_mode=row["distribution_mode"] or "leaves",
        label=row["label"],
        snapshot=_parse_snapshot(row["snapshot"]),
    )
