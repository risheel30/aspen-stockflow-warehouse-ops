def test_healthz(client):
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_seed_loaded(client, db):
    from app.models import Product, User, Warehouse
    assert db.query(User).count() == 6
    assert db.query(Warehouse).count() == 4
    assert db.query(Product).count() == 8


def test_create_warehouse(client):
    r = client.post(
        "/warehouses",
        json={"code": "JPR-99", "name": "Jaipur Pilot", "city": "Jaipur"},
    )
    assert r.status_code == 201
    assert r.json()["code"] == "JPR-99"


def test_receive_stock_increases_on_hand(client):
    r = client.post(
        "/stock/receive",
        json={"warehouse_id": 1, "product_id": 1, "qty": 20, "actor_id": 1, "reason": "PO-1001"},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["on_hand_qty"] == 20


def test_receive_then_get_stock(client):
    client.post(
        "/stock/receive",
        json={"warehouse_id": 1, "product_id": 2, "qty": 50, "actor_id": 1, "reason": "PO-1002"},
    )
    g = client.get("/stock/1/2")
    assert g.status_code == 200
    assert g.json()["on_hand_qty"] == 50


def test_reserve_then_confirm(client):
    client.post(
        "/stock/receive",
        json={"warehouse_id": 2, "product_id": 3, "qty": 100, "actor_id": 1, "reason": "PO-1003"},
    )
    r = client.post(
        "/reservations",
        json={"warehouse_id": 2, "product_id": 3, "qty": 30, "actor_id": 1, "note": "SO-2001"},
    )
    assert r.status_code == 201
    rid = r.json()["id"]
    c = client.post(f"/reservations/{rid}/confirm?actor_id=1")
    assert c.status_code == 200
    assert c.json()["status"] == "confirmed"
    g = client.get("/stock/2/3")
    assert g.json()["on_hand_qty"] == 70
    assert g.json()["reserved_qty"] == 0
