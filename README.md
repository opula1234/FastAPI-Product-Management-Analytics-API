# 🖥️ Electronic Store API

A beginner-friendly **FastAPI + SQLAlchemy** project to learn real-world database queries — CRUD, filtering, pagination, aggregations, and JOINs — all in one place.

---

## ⚡ Quick Start

```bash
# 1. Initialize project with uv (if not already done)
uv init

# 2. Install dependencies
uv add fastapi sqlalchemy uvicorn pydantic

# 3. Run the server
uv run uvicorn main:app --reload

# OR using FastAPI CLI
uv run fastapi dev main.py
```

Open **http://127.0.0.1:8000/docs** → Interactive Swagger UI with all endpoints ready to test.

> 🌱 Sample data (categories + products) is **auto-seeded** on first run — no manual setup needed.

---

## 📁 Project Structure

```
electronic_store/
│
├── main.py          ← All FastAPI routes & SQLAlchemy queries
├── models.py        ← Database table definitions (Category, Product)
├── schemas.py       ← Pydantic request/response shapes
├── database.py      ← Engine, SessionLocal, get_db()
└── README.md
```

---

## 🗄️ Data Models

### Category
| Column | Type    | Description        |
|--------|---------|--------------------|
| id     | Integer | Primary key        |
| name   | String  | e.g. "Laptops"     |

### Product
| Column      | Type    | Description                    |
|-------------|---------|--------------------------------|
| id          | Integer | Primary key                    |
| name        | String  | Product name                   |
| brand       | String  | e.g. "Apple", "Samsung"        |
| price       | Float   | Price in INR                   |
| stock       | Integer | Available units                |
| is_active   | Boolean | Whether product is listed      |
| category_id | Integer | Foreign key → categories       |
| created_at  | DateTime| Auto-set on insert             |

---

## 🛣️ API Endpoints

### 🏷️ Categories

| Method | Endpoint        | Description            |
|--------|-----------------|------------------------|
| POST   | `/categories/`  | Create a new category  |
| GET    | `/categories/`  | List all categories    |

### 📦 Products

| Method | Endpoint               | Description                          |
|--------|------------------------|--------------------------------------|
| POST   | `/products/`           | Add a new product                    |
| GET    | `/products`            | List all products *(with pagination)*|
| GET    | `/products/{id}`       | Get a single product by ID           |
| GET    | `/products/search/`    | Filter products dynamically          |
| PATCH  | `/products/{id}`       | Partially update a product           |
| DELETE | `/products/{id}`       | Delete a product                     |

### 📊 Analytics

| Method | Endpoint                  | Description                        |
|--------|---------------------------|------------------------------------|
| GET    | `/analytics/summary`      | Total products, avg price, stock   |
| GET    | `/analytics/by-category`  | Stats grouped by category          |

---

## 🔍 Search & Filter

`GET /products/search/` supports multiple optional query parameters:

```
/products/search/?brand=Apple&min_price=50000&in_stock=true
```

| Param        | Type    | Description                     |
|--------------|---------|---------------------------------|
| `brand`      | string  | Case-insensitive brand search   |
| `category_id`| int     | Filter by category              |
| `min_price`  | float   | Price lower bound               |
| `max_price`  | float   | Price upper bound               |
| `in_stock`   | bool    | `true` = stock > 0             |

---

## 📖 SQLAlchemy Query Reference

Every route in `main.py` is commented with the exact SQLAlchemy operation it demonstrates:

| Operation          | SQLAlchemy Code                                               | Route                     |
|--------------------|---------------------------------------------------------------|---------------------------|
| **INSERT**         | `db.add(obj)` → `db.commit()` → `db.refresh(obj)`           | `POST /products/`         |
| **SELECT ALL**     | `db.query(Model).all()`                                      | `GET /categories/`        |
| **SELECT ONE**     | `.filter(Model.id == x).first()`                             | `GET /products/{id}`      |
| **ILIKE search**   | `Model.field.ilike(f"%{value}%")`                            | `GET /products/search/`   |
| **AND filters**    | `.filter(and_(cond1, cond2))`                                | `GET /products/search/`   |
| **PAGINATION**     | `.offset(skip).limit(limit).all()`                           | `GET /products`           |
| **UPDATE**         | `setattr(obj, field, value)` → `db.commit()`                 | `PATCH /products/{id}`    |
| **DELETE**         | `db.delete(obj)` → `db.commit()`                             | `DELETE /products/{id}`   |
| **COUNT / AVG / SUM** | `func.count()`, `func.avg()`, `func.sum()`              | `GET /analytics/summary`  |
| **JOIN + GROUP BY**| `.join(Model2, ...).group_by(...)`                           | `GET /analytics/by-category` |

---

## 🔄 Lifespan (Modern FastAPI Pattern)

This project uses the **`lifespan` context manager** instead of the deprecated `@app.on_event` decorator:

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Runs on STARTUP ──
    Base.metadata.create_all(bind=engine)
    seed_database()

    yield   # ← App is live and serving requests here

    # ── Runs on SHUTDOWN ──
    print("Shutting down...")

app = FastAPI(lifespan=lifespan)
```

> Recommended from **FastAPI v0.93+** — startup and shutdown logic live in one clean function.

---

## 🛠️ Tech Stack

| Tool         | Purpose                        |
|--------------|--------------------------------|
| FastAPI      | Web framework & API routing    |
| SQLAlchemy   | ORM & database queries         |
| SQLite       | Database (zero config needed)  |
| Pydantic     | Request/response validation    |
| Uvicorn      | ASGI server                    |
| uv           | Fast Python package manager    |

---

## 💡 Tips

- **Swagger UI** at `/docs` — test every endpoint directly in the browser
- **ReDoc** at `/redoc` — clean documentation view
- The database file `electronic_store.db` is auto-created in the project folder
- To reset data, just delete `electronic_store.db` and restart the server