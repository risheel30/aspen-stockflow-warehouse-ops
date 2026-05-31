from typing import Optional

from pydantic import BaseModel, ConfigDict


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    full_name: str
    role: str


class WarehouseIn(BaseModel):
    code: str
    name: str
    city: str


class WarehouseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    name: str
    city: str


class ProductIn(BaseModel):
    sku: str
    name: str
    unit: str = "pcs"


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sku: str
    name: str
    unit: str


class ReceiveStockIn(BaseModel):
    warehouse_id: int
    product_id: int
    qty: int
    actor_id: int
    reason: Optional[str] = None


class IssueStockIn(BaseModel):
    warehouse_id: int
    product_id: int
    qty: int
    actor_id: int
    reason: Optional[str] = None


class ReserveStockIn(BaseModel):
    warehouse_id: int
    product_id: int
    qty: int
    actor_id: int
    note: Optional[str] = None


class StockItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    warehouse_id: int
    product_id: int
    on_hand_qty: int
    reserved_qty: int


class StockMovementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    warehouse_id: int
    product_id: int
    movement_type: str
    qty: int
    actor_id: int
    reason: Optional[str]
    ref_type: Optional[str]
    ref_id: Optional[int]


class ReservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    warehouse_id: int
    product_id: int
    qty: int
    status: str
    actor_id: int
    note: Optional[str]
