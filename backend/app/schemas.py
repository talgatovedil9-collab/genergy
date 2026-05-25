from datetime import datetime
from pydantic import BaseModel, Field


class WarehouseIn(BaseModel):
    name: str


class VolumeIn(BaseModel):
    name: str


class OperationIn(BaseModel):
    op_type: str = Field(pattern="^(incoming|writeoff|transfer)$")
    warehouse_id: int | None = None
    target_warehouse_id: int | None = None
    volume_id: int
    quantity: int = Field(gt=0)
    actor: str = "system"


class OperationUpdate(BaseModel):
    quantity: int = Field(gt=0)


class ProductRow(BaseModel):
    product_name: str
    volume: str
    quantity: int


class DocumentGenerateRequest(BaseModel):
    rows: list[ProductRow]


class BalanceOut(BaseModel):
    warehouse_id: int
    volume_id: int
    quantity: int


class OperationOut(BaseModel):
    id: int
    op_type: str
    warehouse_id: int | None
    target_warehouse_id: int | None
    volume_id: int
    quantity: int
    deleted: bool
    created_by: str
    created_at: datetime

    class Config:
        from_attributes = True
