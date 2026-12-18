import time
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Query, Request, Response
from sqlalchemy.orm import Session

import repository as repo
from database import Base, engine, get_db
from models import Order, Product, User
from schemas import (
    OrderCreate, OrderResponse, OrderUpdate,
    ProductCreate, ProductResponse, ProductUpdate,
    UserCreate, UserResponse, UserUpdate,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Интернет-магазин", lifespan=lifespan)
DB = Annotated[Session, Depends(get_db)]


@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time"] = str(time.perf_counter() - start)
    return response


@app.post("/users", response_model=UserResponse, status_code=201, tags=["Users"])
def create_user(data: UserCreate, db: DB):
    return repo.save(db, User(**data.model_dump()))


@app.get("/users", response_model=list[UserResponse], tags=["Users"])
def list_users(db: DB):
    return repo.get_all(db, User)


@app.get("/users/{id}", response_model=UserResponse, tags=["Users"])
def read_user(id: int, db: DB):
    return repo.get_or_404(db, User, id)


@app.patch("/users/{id}", response_model=UserResponse, tags=["Users"])
def patch_user(id: int, data: UserUpdate, db: DB):
    user = repo.get_or_404(db, User, id)
    return repo.update_fields(db, user, data.model_dump(exclude_unset=True))


@app.delete("/users/{id}", status_code=204, tags=["Users"])
def delete_user(id: int, db: DB):
    repo.delete(db, repo.get_or_404(db, User, id))
    return Response(status_code=204)


@app.post("/products", response_model=ProductResponse, status_code=201, tags=["Products"])
def create_product(data: ProductCreate, db: DB):
    return repo.save(db, Product(**data.model_dump()))


@app.get("/products", response_model=list[ProductResponse], tags=["Products"])
def list_products(db: DB, min_price: Annotated[float | None, Query(ge=0, allow_inf_nan=False)] = None):
    return repo.list_products(db, min_price)


@app.get("/products/{id}", response_model=ProductResponse, tags=["Products"])
def read_product(id: int, db: DB):
    return repo.get_or_404(db, Product, id)


@app.patch("/products/{id}", response_model=ProductResponse, tags=["Products"])
def patch_product(id: int, data: ProductUpdate, db: DB):
    product = repo.get_or_404(db, Product, id)
    return repo.update_fields(db, product, data.model_dump(exclude_unset=True))


@app.delete("/products/{id}", status_code=204, tags=["Products"])
def delete_product(id: int, db: DB):
    repo.delete(db, repo.get_or_404(db, Product, id))
    return Response(status_code=204)


@app.post("/orders", response_model=OrderResponse, status_code=201, tags=["Orders"])
def create_order(data: OrderCreate, db: DB):
    return repo.create_order(db, data)


@app.get("/orders", response_model=list[OrderResponse], tags=["Orders"])
def list_orders(db: DB):
    return repo.get_all(db, Order)


@app.get("/orders/{id}", response_model=OrderResponse, tags=["Orders"])
def read_order(id: int, db: DB):
    return repo.get_or_404(db, Order, id)


@app.patch("/orders/{id}", response_model=OrderResponse, tags=["Orders"])
def patch_order(id: int, data: OrderUpdate, db: DB):
    return repo.update_order(db, repo.get_or_404(db, Order, id), data)


@app.delete("/orders/{id}", status_code=204, tags=["Orders"])
def delete_order(id: int, db: DB):
    repo.delete(db, repo.get_or_404(db, Order, id))
    return Response(status_code=204)
