from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import Order, OrderItem, Product, User
from schemas import OrderCreate, OrderUpdate


def get_or_404(db: Session, model, object_id: int):
    obj = db.get(model, object_id) if 0 < object_id < 2**63 else None
    if obj is None:
        raise HTTPException(404, f"{model.__name__} с id={object_id} не найден")
    return obj


def get_all(db: Session, model):
    return db.scalars(select(model).order_by(model.id)).all()


def list_products(db: Session, min_price: float | None):
    query = select(Product).order_by(Product.id)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    return db.scalars(query).all()


def commit(db: Session):
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(409, "Операция нарушает связи между записями") from error


def save(db: Session, obj):
    db.add(obj)
    commit(db)
    db.refresh(obj)
    return obj


def update_fields(db: Session, obj, changes: dict):
    for field, value in changes.items():
        setattr(obj, field, value)
    return save(db, obj)


def delete(db: Session, obj):
    db.delete(obj)
    commit(db)


def build_items(db: Session, items: list[dict]) -> list[OrderItem]:
    positions = []
    for item in items:
        get_or_404(db, Product, item["product_id"])
        positions.append(OrderItem(**item))
    return positions


def create_order(db: Session, data: OrderCreate):
    get_or_404(db, User, data.user_id)
    items = build_items(db, data.model_dump()["items"])
    return save(db, Order(user_id=data.user_id, items=items))


def update_order(db: Session, order: Order, data: OrderUpdate):
    changes = data.model_dump(exclude_unset=True)
    if "user_id" in changes:
        get_or_404(db, User, changes["user_id"])
    if "items" in changes:
        changes["items"] = build_items(db, changes["items"])
    return update_fields(db, order, changes)
