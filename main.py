from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from contextlib import asynccontextmanager
from database import engine, SessionLocal, Base, get_db
import models
import schemas
import uvicorn
from fastapi.responses import JSONResponse


# ══════════════════════════════════════════════════════════════════════════════
# LIFESPAN — replaces deprecated @app.on_event("startup") / ("shutdown")
# Everything BEFORE yield  → runs on startup
# Everything AFTER  yield  → runs on shutdown
# ══════════════════════════════════════════════════════════════════════════════

@asynccontextmanager
async def lifespan(app: FastAPI):
    # STARTUP
    # Create all tables
    Base.metadata.create_all(bind=engine)

    # Seed sample data
    db = SessionLocal()
    try:
        if db.query(models.Category).count() == 0:
            categories = [
                models.Category(name="Laptops"),
                models.Category(name="Phones"),
                models.Category(name="Headphones"),
                models.Category(name="Tablets")
            ]
            db.add_all(categories)
            db.commit()

            products = [
                models.Product(name="MacBook Air M2", brand="Apple",
                               price=89999, stock=10, category_id=1),
                models.Product(name="ThinkPad X1 Carbon", brand="Lenovo",
                               price=69999, stock=20, category_id=1),
                models.Product(name="Iphone 15 Pro", brand="Apple",
                               price=12999, stock=10, category_id=2),
                models.Product(name="Samsung Galaxy S26", brand="Samsung",
                               price=136547, stock=24, category_id=2),
                models.Product(name="Sony WH-1000XMS", brand="Sony",
                               price=1245, stock=50, category_id=3),
                models.Product(name="iPad Pro M2", brand="Apple",
                               price=136987, stock=20, category_id=4),
                models.Product(name="Nothing Phone (2)", brand="Nothing",
                               price=123654, stock=0, category_id=2, is_active=False)
            ]
            db.add_all(products)
            db.commit()
    finally:
        db.close()

    yield  # <- App is running and serving requests here
    # SHUTDOWN
    print("Electronic Store API shutting down...")


app = FastAPI(
    title="🖥️ Electronic Store API",
    description="Learn SQLAlchemy queries with a real FastAPI project",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def health():
    """
    Health check endpoint.

    Verifies that the API service is running and able to
    accept incoming requests.

    HTTP Method:
        GET

    Endpoint:
        /

    Returns:
        dict:
            A simple success message indicating that the
            application is operational.

    Example Response:
        {
            "message": "API is running"
        }

    Use Cases:
        - Load balancer health checks
        - Docker container health checks
        - Monitoring and observability tools
        - Quick API availability verification
    """
    return {"message": "API is running"}


@app.post("/categories/", response_model=schemas.CategoryResponse, tags=["Categories"])
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    """
    Create a new category.

    Inserts a category into the database after validating
    that another category with the same name does not already exist.

    SQLAlchemy Operations:
        - SELECT
        - INSERT

    Args:
        category (CategoryCreate):
            Request payload containing category information.

        db (Session):
            Active SQLAlchemy database session.

    Returns:
        CategoryResponse:
            Newly created category.

    Raises:
        HTTP 400:
            Raised when the category already exists.

    Example Request:
        {
            "name": "Laptops"
        }

    Example Response:
        {
            "id": 1,
            "name": "Laptops"
        }
    """
    existing = db.query(models.Category).filter(
        models.Category.name == category.name).first()
    if existing:
        return JSONResponse(status_code=400, content={"message": "Category already exists"})
    else:
        new_category = models.Category(name=category.name)
        db.add(new_category)
        db.commit()
        db.refresh(new_category)
        return new_category


@app.get("/categories/", response_model=List[schemas.CategoryResponse], tags=["Categories"])
def get_all_categories(db: Session = Depends(get_db)):
    """
    Retrieve all categories.

    Fetches every category record from the database.

    SQLAlchemy Operations:
        - SELECT

    Args:
        db (Session):
            Active SQLAlchemy database session.

    Returns:
        List[CategoryResponse]:
            Collection of categories.

    Example Response:
        [
            {
                "id": 1,
                "name": "Laptops"
            }
        ]
    """
    return db.query(models.Category).all()

# Product Routes


@app.post("/products/", response_model=schemas.ProductResponse, tags=["Products"])
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """
    Create a new product.

    Validates that the referenced category exists and then
    inserts a new product record into the database.

    SQLAlchemy Operations:
        - SELECT
        - INSERT

    Args:
        product (ProductCreate):
            Product information received from the request body.

        db (Session):
            Active SQLAlchemy database session.

    Returns:
        ProductResponse:
            Newly created product.

    Raises:
        HTTP 404:
            Raised when the provided category does not exist.

    Example Request:
        {
            "name": "MacBook Air M2",
            "brand": "Apple",
            "price": 89999,
            "stock": 10,
            "category_id": 1
        }
    """

    # Validate category exists
    existing = db.query(models.Category).filter(
        models.Category.id == product.category_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="Category not found")

    new_product = models.Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


@app.get("/products", response_model=List[schemas.ProductResponse], tags=["Products"])
def get_all_products(skip: int = Query(0, description="Number of records to skip (pagination)"),
                     limit: int = Query(
                         10, description="Max records to return"),
                     db: Session = Depends(get_db)):
    """
    Retrieve products with pagination.

    Returns a subset of products using offset-based pagination.

    SQLAlchemy Operations:
        - SELECT
        - OFFSET
        - LIMIT

    Args:
        skip (int):
            Number of records to skip.

        limit (int):
            Maximum number of records to return.

        db (Session):
            Active SQLAlchemy database session.

    Returns:
        List[ProductResponse]:
            Paginated list of products.

    Example:
        GET /products?skip=0&limit=10
    """

    return db.query(models.Product).offset(skip).limit(limit).all()


@app.get("/products/{product_id}", response_model=schemas.ProductResponse, tags=["Products"])
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a product by its identifier.

    Searches the database for a specific product using
    the provided product ID.

    SQLAlchemy Operations:
        - SELECT
        - WHERE

    Args:
        product_id (int):
            Unique product identifier.

        db (Session):
            Active SQLAlchemy database session.

    Returns:
        ProductResponse:
            Matching product record.

    Raises:
        HTTP 404:
            Raised when the product cannot be found.

    Example:
        GET /products/1
    """

    product = db.query(models.Product).filter(
        models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.get("/products/search/", response_model=List[schemas.ProductResponse], tags=["Products"])
def search_products(
    brand: Optional[str] = None,
    category_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    in_stock: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """
    Search products using dynamic filters.

    Supports multiple optional filters that are combined
    using SQLAlchemy AND conditions.

    SQLAlchemy Operations:
        - SELECT
        - WHERE
        - AND
        - ILIKE

    Args:
        brand (str, optional):
            Brand name filter.

        category_id (int, optional):
            Category identifier filter.

        min_price (float, optional):
            Minimum allowed price.

        max_price (float, optional):
            Maximum allowed price.

        in_stock (bool, optional):
            Product stock availability filter.

        db (Session):
            Active SQLAlchemy database session.

    Returns:
        List[ProductResponse]:
            Products matching the specified criteria.

    Example:
        GET /products/search/?brand=Apple&min_price=50000

    Example SQL:
        SELECT *
        FROM products
        WHERE brand ILIKE '%Apple%'
        AND price >= 50000;
    """

    query = db.query(models.Product)

    filters = []

    if brand:
        # LIKE query - case insensitive search
        filters.append(models.Product.brand.ilike(f"%{brand}%"))

    if category_id:
        filters.append(models.Product.category_id == category_id)

    if min_price is not None:
        filters.append(models.Product.price >= min_price)

    if max_price is not None:
        filters.append(models.Product.price <= max_price)

    if in_stock is not None:
        if in_stock:
            filters.append(models.Product.stock > 0)
        else:
            filters.append(models.Product.stock == 0)

    if filters:
        query = query.filter(and_(*filters))

    return query.all()


@app.patch("/products/{product_id}", response_model=schemas.ProductResponse, tags=["Products"])
def update_product(product_id: int, updates: schemas.ProductUpdate, db: Session = Depends(get_db)):
    """
    Update an existing product.

    Performs a partial update by modifying only the fields
    supplied in the request payload.

    SQLAlchemy Operations:
        - SELECT
        - UPDATE
        - COMMIT

    Args:
        product_id (int):
            Unique product identifier.

        updates (ProductUpdate):
            Fields to be updated.

        db (Session):
            Active SQLAlchemy database session.

    Returns:
        ProductResponse:
            Updated product information.

    Raises:
        HTTP 404:
            Raised when the product does not exist.

    Example Request:
        {
            "price": 95000,
            "stock": 20
        }
    """
    product = db.query(models.Product).filter(
        models.Product.id == product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Only update fields that were actually sent
    update_data = updates.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)

    db.commit()
    db.refresh(product)

    return product


@app.delete("/products/{product_id}", tags=["Products"])
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """
    Delete a product.

    Removes a product record from the database permanently.

    SQLAlchemy Operations:
        - SELECT
        - DELETE

    Args:
        product_id (int):
            Unique product identifier.

        db (Session):
            Active SQLAlchemy database session.

    Returns:
        dict:
            Success message containing the deleted product name.

    Raises:
        HTTP 404:
            Raised when the product does not exist.

    Example:
        DELETE /products/5
    """

    product = db.query(models.Product).filter(
        models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()

    return {"message": f"Product {product.name} deleted successfully "}

# Analytics routes <- aggregate SQLAlchemy queries


@app.get("/analytics/summary", tags=["Analytics"])
def get_store_summary(db: Session = Depends(get_db)):
    """
    Generate store summary analytics.

    Calculates aggregate statistics across all products.

    SQLAlchemy Operations:
        - COUNT
        - SUM
        - AVG
        - FILTER

    Args:
        db (Session):
            Active SQLAlchemy database session.

    Returns:
        dict:
            Store-wide analytics information.

    Example Response:
        {
            "total_products": 50,
            "total_stocks": 1200,
            "avg_price": 75999.45,
            "active_products": 47
        }
    """

    total_products = db.query(func.count(models.Product.id)).scalar()
    total_stock = db.query(func.sum(models.Product.stock)).scalar() or 0
    avg_price = db.query(func.avg(models.Product.price)).scalar() or 0
    active_products = db.query(func.count(models.Product.id)).filter(
        models.Product.is_active == True).scalar()

    return {
        "total_products": total_products,
        "total_stocks": total_stock,
        "avg_price": avg_price,
        "active_products": active_products
    }


@app.get("/analytics/by-category", tags=["Analytics"])
def products_by_category(db: Session = Depends(get_db)):
    """
    Generate category-wise product analytics.

    Performs JOIN and GROUP BY operations to calculate
    product statistics for each category.

    SQLAlchemy Operations:
        - JOIN
        - GROUP BY
        - COUNT
        - SUM
        - AVG

    Args:
        db (Session):
            Active SQLAlchemy database session.

    Returns:
        List[dict]:
            Aggregated statistics grouped by category.

    Example Response:
        [
            {
                "category": "Laptops",
                "product_count": 10,
                "total_stock": 250,
                "avg_price": 85000.50
            }
        ]

    Example SQL:
        SELECT
            c.name,
            COUNT(p.id),
            SUM(p.stock),
            AVG(p.price)
        FROM categories c
        JOIN products p
            ON p.category_id = c.id
        GROUP BY c.id;
    """

    results = (
        db.query(models.Category.name,
                 func.count(models.Product.id).label("product_count"),
                 func.sum(models.Product.stock).label("total_stock"),
                 func.avg(models.Product.price).label("avg_price"))

        .join(models.Product, models.Product.category_id == models.Category.id)
        .group_by(models.Category.id, models.Category.name)
        .all()

    )

    return [{
        "category": row.name,
        "product_count": row.product_count,
        "total_stock": row.total_stock,
        "avg_price": round(row.avg_price, 2)
    } for row in results]


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
