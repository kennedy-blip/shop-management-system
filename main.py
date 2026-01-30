from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from tinydb import TinyDB, Query as TinyQuery
import os
import uuid

# --- Configuration ---
DB_FILE = "shop_db.json"
STATIC_DIR = "."

# Initialize DB
if not os.path.exists(DB_FILE):
    open(DB_FILE, 'w').close()

db = TinyDB(DB_FILE)
products_table = db.table('products')
transactions_table = db.table('transactions')

# Initialize FastAPI
app = FastAPI(title="QuickShop Pro API")

# Enable CORS for the frontend (allow all for local dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models ---

class ProductBase(BaseModel):
    name: str
    price: float
    stock: int
    category: str

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    id: int

class TransactionItem(BaseModel):
    product_id: int
    quantity: int
    price: float # Price at time of sale

class TransactionCreate(BaseModel):
    items: List[TransactionItem]
    total: float

class Transaction(TransactionCreate):
    id: str
    timestamp: str
    items_count: int

# --- Helper Functions ---

def get_next_product_id():
    """Simple ID generator"""
    if not products_table.all():
        return 1
    return max([p['id'] for p in products_table.all()]) + 1

# --- API Endpoints ---

@app.get("/api/products", response_model=List[Product])
def get_products(category: Optional[str] = None):
    """Get all products or filter by category"""
    if category:
        ProductQ = TinyQuery()
        return products_table.search(ProductQ.category == category)
    return products_table.all()

@app.get("/api/products/{product_id}")
def get_product(product_id: int):
    ProductQ = TinyQuery()
    result = products_table.search(ProductQ.id == product_id)
    if not result:
        raise HTTPException(status_code=404, detail="Product not found")
    return result[0]

@app.post("/api/products")
def create_product(product: ProductCreate):
    """Add a new product"""
    new_product = product.dict()
    new_product['id'] = get_next_product_id()
    products_table.insert(new_product)
    return new_product

@app.post("/api/products/update/{product_id}")
def update_product(product_id: int, product: ProductCreate):
    """Update an existing product"""
    ProductQ = TinyQuery()
    existing = products_table.search(ProductQ.id == product_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Product not found")
    
    updated_data = product.dict()
    updated_data['id'] = product_id
    products_table.update(updated_data, ProductQ.id == product_id)
    return updated_data

@app.delete("/api/products/{product_id}")
def delete_product(product_id: int):
    ProductQ = TinyQuery()
    if not products_table.search(ProductQ.id == product_id):
        raise HTTPException(status_code=404, detail="Product not found")
    products_table.remove(ProductQ.id == product_id)
    return {"message": "Product deleted successfully"}

@app.get("/api/dashboard")
def get_dashboard_stats():
    """Get stats for the dashboard"""
    all_products = products_table.all()
    all_transactions = transactions_table.all()
    
    total_sales = sum(t['total'] for t in all_transactions)
    total_orders = len(all_transactions)
    low_stock = len([p for p in all_products if p['stock'] < 10])
    
    # Calculate today's sales (simplified)
    today = datetime.now().strftime("%Y-%m-%d")
    today_sales = sum(t['total'] for t in all_transactions if t['timestamp'].startswith(today))
    
    return {
        "total_sales": today_sales,
        "total_orders": total_orders,
        "low_stock_count": low_stock,
        "total_products": len(all_products)
    }

@app.get("/api/transactions", response_model=List[Transaction])
def get_transactions():
    """Get all transactions ordered by time desc"""
    return sorted(transactions_table.all(), key=lambda x: x['timestamp'], reverse=True)

@app.post("/api/checkout")
def checkout(data: TransactionCreate):
    """Process a sale"""
    
    # 1. Validate Stock
    for item in data.items:
        ProductQ = TinyQuery()
        prod = products_table.search(ProductQ.id == item.product_id)
        if not prod:
            raise HTTPException(status_code=400, detail=f"Product ID {item.product_id} not found")
        if prod[0]['stock'] < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {prod[0]['name']}")
    
    # 2. Update Stock
    for item in data.items:
        ProductQ = TinyQuery()
        prod = products_table.search(ProductQ.id == item.product_id)[0]
        new_stock = prod['stock'] - item.quantity
        products_table.update({'stock': new_stock}, ProductQ.id == item.product_id)
    
    # 3. Record Transaction
    transaction_id = str(uuid.uuid4())[:8].upper()
    new_transaction = {
        "id": transaction_id,
        "items": [i.dict() for i in data.items],
        "total": data.total,
        "timestamp": datetime.now().isoformat(),
        "items_count": sum(i.quantity for i in data.items)
    }
    transactions_table.insert(new_transaction)
    
    return {"status": "success", "transaction_id": transaction_id}

# --- Static File Serving ---
# This serves the index.html and any other static files (CSS/JS if separated)
# Note: For production, use nginx or similar. This is for simplicity.

@app.get("/")
def serve_index():
    return FileResponse("index.html")

# Run server: uvicorn main:app --reload
if __name__ == "__main__":
    import uvicorn
    print("Starting QuickShop Pro Server...")
    print("Open browser at: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
