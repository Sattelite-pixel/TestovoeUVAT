from datetime import date
from decimal import Decimal
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.redis_client import get_calculation, save_calculation
from app.routes.sse import publish
from app.schemas import (
    CalculationDetail,
    CalculationSummary,
    DatesResponse,
    DistributeRequest,
    DistributeResponse,
    SaveRequest,
    SaveResponse,
    TreeResponse,
)
from app.services.calculations import get_calculation as get_db_calculation
from app.services.calculations import list_calculations, save_to_db
from app.services.distribution import distribute, tree_to_snapshot
from app.services.excel_export import generate_excel
from app.services.tree import apply_amounts_to_tree, get_available_dates, get_tree

router = APIRouter()


@router.get("/dates", response_model=DatesResponse)
async def api_dates():
    dates = await get_available_dates()
    return DatesResponse(dates=dates)


@router.get("/tree", response_model=TreeResponse)
async def api_tree(as_of_date: date = Query(...)):
    roots = await get_tree(as_of_date)
    return TreeResponse(as_of_date=as_of_date, nodes=roots)


@router.post("/distribute", response_model=DistributeResponse)
async def api_distribute(body: DistributeRequest):
    roots = await get_tree(body.as_of_date)
    try:
        amounts = distribute(roots, body.selected_ids, body.total_amount, body.distribution_mode)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    tree_with_amounts = apply_amounts_to_tree(roots, amounts)
    redis_id = str(uuid4())
    snapshot = tree_to_snapshot(tree_with_amounts)

    await save_calculation(
        redis_id,
        {
            "as_of_date": body.as_of_date.isoformat(),
            "total_amount": str(body.total_amount),
            "selected_ids": body.selected_ids,
            "distribution_mode": body.distribution_mode,
            "snapshot": snapshot,
        },
    )

    return DistributeResponse(
        redis_id=redis_id,
        as_of_date=body.as_of_date,
        total_amount=body.total_amount,
        selected_ids=body.selected_ids,
        distribution_mode=body.distribution_mode,
        tree=tree_with_amounts,
    )


@router.post("/save", response_model=SaveResponse)
async def api_save(body: SaveRequest):
    cached = await get_calculation(body.redis_id)
    if cached is None:
        raise HTTPException(status_code=404, detail="Calculation not found in Redis (expired or invalid ID)")

    calc_id = await save_to_db(
        session_id=body.session_id,
        as_of_date=date.fromisoformat(cached["as_of_date"]),
        total_amount=Decimal(cached["total_amount"]),
        selected_ids=cached["selected_ids"],
        snapshot=cached["snapshot"],
        distribution_mode=cached.get("distribution_mode", "leaves"),
        label=body.label,
    )

    saved = await get_db_calculation(calc_id)
    if saved is None:
        raise HTTPException(status_code=500, detail="Failed to retrieve saved calculation")

    await publish(
        body.session_id,
        "calculation_saved",
        {
            "id": calc_id,
            "label": body.label,
            "total_amount": str(saved.total_amount),
            "created_at": saved.created_at,
        },
    )

    return SaveResponse(
        id=calc_id,
        session_id=body.session_id,
        created_at=saved.created_at,
        status=saved.status,
        label=saved.label,
    )


@router.get("/calculations", response_model=list[CalculationSummary])
async def api_list_calculations(session_id: str | None = Query(None)):
    return await list_calculations(session_id)


@router.get("/calculations/{calc_id}", response_model=CalculationDetail)
async def api_get_calculation(calc_id: str):
    calc = await get_db_calculation(calc_id)
    if calc is None:
        cached = await get_calculation(calc_id)
        if cached is None:
            raise HTTPException(status_code=404, detail="Calculation not found")
        from app.schemas import TreeNodeOut

        return CalculationDetail(
            id=calc_id,
            session_id="",
            created_at="",
            status="draft",
            spp_as_of_date=date.fromisoformat(cached["as_of_date"]),
            total_amount=Decimal(cached["total_amount"]),
            selected_spp_ids=cached["selected_ids"],
            distribution_mode=cached.get("distribution_mode", "leaves"),
            label=None,
            snapshot=[TreeNodeOut.model_validate(n) for n in cached["snapshot"]],
        )
    return calc


@router.get("/calculations/{calc_id}/export")
async def api_export_excel(calc_id: str):
    calc = await get_db_calculation(calc_id)
    if calc is None:
        raise HTTPException(status_code=404, detail="Calculation not found")

    content = generate_excel(
        calc.snapshot,
        title=f"Расчёт {calc.label or calc_id[:8]} — {calc.total_amount}",
    )
    filename = f"spp_calculation_{calc_id[:8]}.xlsx"
    return StreamingResponse(
        iter([content]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
