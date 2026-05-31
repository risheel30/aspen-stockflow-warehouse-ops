from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from app.db import Base, engine, get_db
from app.models import Product, Reservation, StockItem, StockMovement, User, Warehouse
from app.schemas import (
    IssueStockIn,
    ProductIn,
    ProductOut,
    ReceiveStockIn,
    ReservationOut,
    ReserveStockIn,
    StockItemOut,
    StockMovementOut,
    UserOut,
    WarehouseIn,
    WarehouseOut,
)
from app.seed import load_seed
from app import stock_service


app = FastAPI(title="stockflow")


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    try:
        load_seed(db)
    finally:
        db.close()


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="user not found")
    return user


@app.post("/warehouses", response_model=WarehouseOut, status_code=201)
def create_warehouse(payload: WarehouseIn, db: Session = Depends(get_db)):
    w = Warehouse(**payload.model_dump())
    db.add(w)
    db.commit()
    db.refresh(w)
    return w


@app.get("/warehouses/{warehouse_id}", response_model=WarehouseOut)
def get_warehouse(warehouse_id: int, db: Session = Depends(get_db)):
    w = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not w:
        raise HTTPException(status_code=404, detail="warehouse not found")
    return w


@app.post("/products", response_model=ProductOut, status_code=201)
def create_product(payload: ProductIn, db: Session = Depends(get_db)):
    p = Product(**payload.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@app.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="product not found")
    return p


@app.post("/stock/receive", response_model=StockItemOut, status_code=201)
def receive_stock_route(payload: ReceiveStockIn, db: Session = Depends(get_db)):
    try:
        item = stock_service.receive_stock(
            db, payload.warehouse_id, payload.product_id, payload.qty, payload.actor_id, payload.reason
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return item


@app.post("/stock/issue", response_model=StockItemOut, status_code=201)
def issue_stock_route(payload: IssueStockIn, db: Session = Depends(get_db)):
    try:
        item = stock_service.issue_stock(
            db, payload.warehouse_id, payload.product_id, payload.qty, payload.actor_id, payload.reason
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return item


@app.get("/stock/{warehouse_id}/{product_id}", response_model=StockItemOut)
def get_stock(warehouse_id: int, product_id: int, db: Session = Depends(get_db)):
    item = (
        db.query(StockItem)
        .filter(StockItem.warehouse_id == warehouse_id, StockItem.product_id == product_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="stock item not found")
    return item


@app.post("/reservations", response_model=ReservationOut, status_code=201)
def create_reservation(payload: ReserveStockIn, db: Session = Depends(get_db)):
    try:
        res = stock_service.reserve_stock(
            db, payload.warehouse_id, payload.product_id, payload.qty, payload.actor_id, payload.note
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return res


@app.post("/reservations/{reservation_id}/cancel", response_model=ReservationOut)
def cancel_reservation_route(reservation_id: int, actor_id: int, db: Session = Depends(get_db)):
    try:
        res = stock_service.cancel_reservation(db, reservation_id, actor_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return res


@app.post("/reservations/{reservation_id}/confirm", response_model=ReservationOut)
def confirm_reservation_route(reservation_id: int, actor_id: int, db: Session = Depends(get_db)):
    try:
        res = stock_service.confirm_reservation(db, reservation_id, actor_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return res


@app.get("/audit/{product_id}", response_model=list[StockMovementOut])
def get_audit(product_id: int, db: Session = Depends(get_db)):
    rows = (
        db.query(StockMovement)
        .filter(StockMovement.product_id == product_id)
        .order_by(StockMovement.created_at.asc())
        .all()
    )
    return rows
