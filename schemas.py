from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# Category schema


class CategoryCreate(BaseModel):
    name: str


class CategoryResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True  # allows converting SQLAlchemy obt -> pydantic

# Product schema


class ProductCreate(BaseModel):
    name: str
    brand: str
    price: float
    stock: int = 0
    category_id: int


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    brand: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    is_active: Optional[bool] = None


class ProductResponse(BaseModel):
    id: int
    name: str
    brand: str
    price: float
    stock: int
    is_active: bool
    category_id: int
    created_at: datetime

    class Config:
        from_attributes = True  # allows converting SQLAlchemy obt -> pydantic
