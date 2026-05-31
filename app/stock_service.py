from datetime import datetime

from sqlalchemy.orm import Session

from app.audit import log_movement
from app.models import Product, Reservation, StockItem, User, Warehouse


def _get_or_create_stock(db: Session, warehouse_id: int, product_id: int) -> StockItem:
    item = (
        db.query(StockItem)
        .filter(StockItem.warehouse_id == warehouse_id, StockItem.product_id == product_id)
        .first()
    )
    if item is None:
        item = StockItem(warehouse_id=warehouse_id, product_id=product_id, on_hand_qty=0, reserved_qty=0)
        db.add(item)
        db.flush()
    return item


def receive_stock(db: Session, warehouse_id: int, product_id: int, qty: int, actor_id: int, reason: str | None) -> StockItem:
    if qty <= 0:
        raise ValueError("qty must be positive")
    item = _get_or_create_stock(db, warehouse_id, product_id)
    item.on_hand_qty += qty
    item.updated_at = datetime.utcnow()
    db.commit()
    log_movement(db, warehouse_id, product_id, "receive", qty, actor_id, reason=reason)
    db.commit()
    db.refresh(item)
    return item


def issue_stock(db: Session, warehouse_id: int, product_id: int, qty: int, actor_id: int, reason: str | None) -> StockItem:
    if qty <= 0:
        raise ValueError("qty must be positive")
    item = (
        db.query(StockItem)
        .filter(StockItem.warehouse_id == warehouse_id, StockItem.product_id == product_id)
        .first()
    )
    if item is None or item.on_hand_qty - item.reserved_qty < qty:
        raise ValueError("insufficient available stock")
    item.on_hand_qty -= qty
    item.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(item)
    return item


def reserve_stock(db: Session, warehouse_id: int, product_id: int, qty: int, actor_id: int, note: str | None) -> Reservation:
    if qty <= 0:
        raise ValueError("qty must be positive")
    item = _get_or_create_stock(db, warehouse_id, product_id)
    available = item.on_hand_qty - item.reserved_qty
    if available < qty:
        raise ValueError("insufficient available stock to reserve")
    item.reserved_qty += qty
    item.updated_at = datetime.utcnow()
    res = Reservation(
        warehouse_id=warehouse_id,
        product_id=product_id,
        qty=qty,
        status="active",
        actor_id=actor_id,
        note=note,
    )
    db.add(res)
    db.flush()
    log_movement(db, warehouse_id, product_id, "reserve", qty, actor_id, ref_type="reservation", ref_id=res.id)
    db.commit()
    db.refresh(res)
    return res


def cancel_reservation(db: Session, reservation_id: int, actor_id: int) -> Reservation:
    res = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if res is None:
        raise ValueError("reservation not found")
    if res.status != "active":
        raise ValueError("reservation is not active")
    res.status = "cancelled"
    res.resolved_at = datetime.utcnow()
    db.commit()
    db.refresh(res)
    return res


def confirm_reservation(db: Session, reservation_id: int, actor_id: int) -> Reservation:
    res = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if res is None:
        raise ValueError("reservation not found")
    if res.status != "active":
        raise ValueError("reservation is not active")
    item = (
        db.query(StockItem)
        .filter(StockItem.warehouse_id == res.warehouse_id, StockItem.product_id == res.product_id)
        .first()
    )
    item.on_hand_qty -= res.qty
    item.reserved_qty -= res.qty
    item.updated_at = datetime.utcnow()
    res.status = "confirmed"
    res.resolved_at = datetime.utcnow()
    db.flush()
    log_movement(db, res.warehouse_id, res.product_id, "issue", res.qty, actor_id, ref_type="reservation", ref_id=res.id)
    db.commit()
    db.refresh(res)
    return res
