from datetime import date
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, Field

DistributionMode = Literal["leaves", "recursive"]


class DepartmentOut(BaseModel):
    id: int
    code: str
    name: str


class TreeNodeOut(BaseModel):
    id: int
    code: str
    name: str
    status: str
    parent_id: int | None
    departments: list[DepartmentOut] = Field(default_factory=list)
    children: list["TreeNodeOut"] = Field(default_factory=list)
    amount: Decimal | None = None


class TreeResponse(BaseModel):
    as_of_date: date
    nodes: list[TreeNodeOut]


class DatesResponse(BaseModel):
    dates: list[date]


class DistributeRequest(BaseModel):
    selected_ids: list[int]
    total_amount: Decimal = Field(gt=0)
    as_of_date: date
    distribution_mode: DistributionMode = "leaves"


class DistributeResponse(BaseModel):
    redis_id: str
    as_of_date: date
    total_amount: Decimal
    selected_ids: list[int]
    distribution_mode: DistributionMode
    tree: list[TreeNodeOut]


class SaveRequest(BaseModel):
    redis_id: str
    session_id: str
    label: str | None = None


class SaveResponse(BaseModel):
    id: str
    session_id: str
    created_at: str
    status: str
    label: str | None


class CalculationSummary(BaseModel):
    id: str
    session_id: str
    created_at: str
    status: str
    spp_as_of_date: date
    total_amount: Decimal
    selected_spp_ids: list[int]
    distribution_mode: DistributionMode = "leaves"
    label: str | None


class CalculationDetail(CalculationSummary):
    snapshot: list[TreeNodeOut]


TreeNodeOut.model_rebuild()
