from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

# ------------------ APP SETUP ------------------
app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------ DATABASE ------------------
DATABASE_URL = "sqlite:///./ecommerce.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# ------------------ MODEL ------------------
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True)  # prevent duplicates
    price = Column(Float)
    stock = Column(Integer)

Base.metadata.create_all(bind=engine)

# ------------------ ROUTES ------------------

@app.get("/")
def home():
    return {"message": "E-Commerce Backend Running 🚀"}


# ADD PRODUCT (with duplicate check)
@app.post("/add-product")
def add_product(name: str, price: float, stock: int):
    db = SessionLocal()

    existing = db.query(Product).filter(Product.name == name).first()
    if existing:
        db.close()
        return {"message": "Product already exists ❌"}

    new_product = Product(name=name, price=price, stock=stock)
    db.add(new_product)
    db.commit()
    db.close()

    return {"message": "Product added successfully ✅"}


# GET ALL PRODUCTS
@app.get("/products")
def get_products():
    db = SessionLocal()
    products = db.query(Product).all()
    db.close()
    return products


# UPDATE PRODUCT
@app.put("/update-product/{product_id}")
def update_product(product_id: int, price: float, stock: int):
    db = SessionLocal()
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        db.close()
        return {"message": "Product not found ❌"}

    product.price = price
    product.stock = stock
    db.commit()
    db.close()

    return {"message": "Product updated successfully ✏️"}


# DELETE ONE PRODUCT
@app.delete("/delete-product/{product_id}")
def delete_product(product_id: int):
    db = SessionLocal()
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        db.close()
        return {"message": "Product not found ❌"}

    db.delete(product)
    db.commit()
    db.close()

    return {"message": "Product deleted successfully 🗑️"}


# CLEAR ALL PRODUCTS
@app.delete("/clear-products")
def clear_products():
    db = SessionLocal()
    db.query(Product).delete()
    db.commit()
    db.close()

    return {"message": "All products deleted 🚮"}