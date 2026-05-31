from sqlalchemy.orm import Session

from app.models import Product, User, Warehouse


USERS = [
    {"username": "risheel.sharma", "full_name": "Risheel Sharma", "role": "staff"},
    {"username": "vaibhav.iyer", "full_name": "Vaibhav Iyer", "role": "staff"},
    {"username": "priya.menon", "full_name": "Priya Menon", "role": "staff"},
    {"username": "anjali.reddy", "full_name": "Anjali Reddy", "role": "manager"},
    {"username": "karthik.nair", "full_name": "Karthik Nair", "role": "staff"},
    {"username": "meera.kapoor", "full_name": "Meera Kapoor", "role": "manager"},
]


WAREHOUSES = [
    {"code": "BHW-01", "name": "Bhiwandi Hub", "city": "Mumbai"},
    {"code": "WHF-02", "name": "Whitefield DC", "city": "Bangalore"},
    {"code": "GGN-03", "name": "Gurgaon FC", "city": "Delhi NCR"},
    {"code": "SPB-04", "name": "Sriperumbudur Hub", "city": "Chennai"},
]


PRODUCTS = [
    {"sku": "SAR-COT-001", "name": "Cotton Saree Cream", "unit": "pcs"},
    {"sku": "SAR-SLK-002", "name": "Silk Saree Maroon", "unit": "pcs"},
    {"sku": "MSL-GRM-100", "name": "Garam Masala 100g", "unit": "pack"},
    {"sku": "MSL-TUR-200", "name": "Turmeric Powder 200g", "unit": "pack"},
    {"sku": "AYU-CHY-050", "name": "Chyawanprash Jar 500g", "unit": "jar"},
    {"sku": "JWL-SET-010", "name": "Jewellery Gift Box", "unit": "box"},
    {"sku": "TEA-ASM-250", "name": "Assam Tea 250g", "unit": "pack"},
    {"sku": "COF-FLT-200", "name": "Filter Coffee 200g", "unit": "pack"},
]


def load_seed(db: Session) -> None:
    if db.query(User).count() > 0:
        return
    for u in USERS:
        db.add(User(**u))
    for w in WAREHOUSES:
        db.add(Warehouse(**w))
    for p in PRODUCTS:
        db.add(Product(**p))
    db.commit()
