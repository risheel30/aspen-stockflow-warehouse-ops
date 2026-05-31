from sqlalchemy.orm import Session

from app.models import StockMovement


def log_movement(
    db: Session,
    warehouse_id: int,
    product_id: int,
    movement_type: str,
    qty: int,
    actor_id: int,
    reason: str | None = None,
    ref_type: str | None = None,
    ref_id: int | None = None,
) -> StockMovement:
    row = StockMovement(
        warehouse_id=warehouse_id,
        product_id=product_id,
        movement_type=movement_type,
        qty=qty,
        actor_id=actor_id,
        reason=reason,
        ref_type=ref_type,
        ref_id=ref_id,
    )
    db.add(row)
    db.flush()
    return row
