import uuid
from typing import List, Optional
from fastapi import FastAPI, status
from pydantic import BaseModel

app = FastAPI(title="E-Commerce Backend API", version="1.0.0")

class ProductCreate(BaseModel):
    name: str
    price: float
    stock: int

class ProductResponse(BaseModel):
    id: str
    name: str
    price: float
    stock: int

class OrderCreate(BaseModel):
    product_id: str
    quantity: int

class OrderResponse(BaseModel):
    id: str
    product_id: str
    quantity: int
    total_price: float

products_db = []
orders_db = []

@app.get("/health")
def health():
    return {"status": "Healthy", "service": "E-Commerce System API"}

@app.get("/api/v1/products", response_model=List[ProductResponse])
def get_products():
    return products_db

@app.post("/api/v1/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(prod: ProductCreate):
    p = {"id": str(uuid.uuid4()), "name": prod.name, "price": prod.price, "stock": prod.stock}
    products_db.append(p)
    return p

@app.post("/api/v1/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(order: OrderCreate):
    o = {"id": str(uuid.uuid4()), "product_id": order.product_id, "quantity": order.quantity, "total_price": order.quantity * 99.99}
    orders_db.append(o)
    return o
