from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

app = FastAPI()

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Product(BaseModel):
    id: str
    name: str
    description: str
    price: float
    image: str
    category: str
    rating: float
    reviews: int
    stock: int

class CartItem(BaseModel):
    product_id: str
    quantity: int

class Cart(BaseModel):
    id: str
    items: List[CartItem]

class OrderItem(BaseModel):
    product_id: str
    product_name: str
    quantity: int
    price: float

class Order(BaseModel):
    id: str
    items: List[OrderItem]
    total: float
    status: str
    created_at: str
    shipping_address: dict

class CreateOrderRequest(BaseModel):
    cart_id: str
    shipping_address: dict

products_db = [
    {
        "id": "1",
        "name": "Wireless Bluetooth Headphones",
        "description": "Premium noise-cancelling wireless headphones with 30-hour battery life",
        "price": 79.99,
        "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500",
        "category": "Electronics",
        "rating": 4.5,
        "reviews": 1234,
        "stock": 50
    },
    {
        "id": "2",
        "name": "Smart Watch Series 5",
        "description": "Advanced fitness tracking with heart rate monitor and GPS",
        "price": 299.99,
        "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500",
        "category": "Electronics",
        "rating": 4.7,
        "reviews": 892,
        "stock": 30
    },
    {
        "id": "3",
        "name": "Laptop Stand Aluminum",
        "description": "Ergonomic laptop stand with adjustable height and angle",
        "price": 39.99,
        "image": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=500",
        "category": "Accessories",
        "rating": 4.3,
        "reviews": 567,
        "stock": 100
    },
    {
        "id": "4",
        "name": "Mechanical Keyboard RGB",
        "description": "Gaming mechanical keyboard with customizable RGB lighting",
        "price": 129.99,
        "image": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=500",
        "category": "Electronics",
        "rating": 4.6,
        "reviews": 2341,
        "stock": 45
    },
    {
        "id": "5",
        "name": "Wireless Mouse",
        "description": "Ergonomic wireless mouse with precision tracking",
        "price": 29.99,
        "image": "https://images.unsplash.com/photo-1527814050087-3793815479db?w=500",
        "category": "Electronics",
        "rating": 4.4,
        "reviews": 789,
        "stock": 80
    },
    {
        "id": "6",
        "name": "USB-C Hub 7-in-1",
        "description": "Multi-port USB-C hub with HDMI, USB 3.0, and SD card reader",
        "price": 49.99,
        "image": "https://images.unsplash.com/photo-1625948515291-69613efd103f?w=500",
        "category": "Accessories",
        "rating": 4.2,
        "reviews": 456,
        "stock": 60
    },
    {
        "id": "7",
        "name": "Portable SSD 1TB",
        "description": "High-speed portable solid state drive with USB-C connectivity",
        "price": 149.99,
        "image": "https://images.unsplash.com/photo-1597872200969-2b65d56bd16b?w=500",
        "category": "Storage",
        "rating": 4.8,
        "reviews": 1567,
        "stock": 25
    },
    {
        "id": "8",
        "name": "Webcam 1080p HD",
        "description": "Full HD webcam with auto-focus and built-in microphone",
        "price": 69.99,
        "image": "https://images.unsplash.com/photo-1587825140708-dfaf72ae4b04?w=500",
        "category": "Electronics",
        "rating": 4.1,
        "reviews": 678,
        "stock": 40
    }
]

carts_db = {}
orders_db = {}

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.get("/api/products")
async def get_products(category: Optional[str] = None):
    if category:
        filtered = [p for p in products_db if p["category"] == category]
        return filtered
    return products_db

@app.get("/api/products/{product_id}")
async def get_product(product_id: str):
    product = next((p for p in products_db if p["id"] == product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.get("/api/categories")
async def get_categories():
    categories = list(set(p["category"] for p in products_db))
    return categories

@app.post("/api/cart")
async def create_cart():
    cart_id = str(uuid.uuid4())
    carts_db[cart_id] = {"id": cart_id, "items": []}
    return {"cart_id": cart_id}

@app.get("/api/cart/{cart_id}")
async def get_cart(cart_id: str):
    if cart_id not in carts_db:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    cart = carts_db[cart_id]
    cart_with_details = {
        "id": cart["id"],
        "items": []
    }
    
    for item in cart["items"]:
        product = next((p for p in products_db if p["id"] == item["product_id"]), None)
        if product:
            cart_with_details["items"].append({
                "product": product,
                "quantity": item["quantity"]
            })
    
    return cart_with_details

@app.post("/api/cart/{cart_id}/items")
async def add_to_cart(cart_id: str, item: CartItem):
    if cart_id not in carts_db:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    product = next((p for p in products_db if p["id"] == item.product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    cart = carts_db[cart_id]
    existing_item = next((i for i in cart["items"] if i["product_id"] == item.product_id), None)
    
    if existing_item:
        existing_item["quantity"] += item.quantity
    else:
        cart["items"].append({"product_id": item.product_id, "quantity": item.quantity})
    
    return {"message": "Item added to cart"}

@app.put("/api/cart/{cart_id}/items/{product_id}")
async def update_cart_item(cart_id: str, product_id: str, item: CartItem):
    if cart_id not in carts_db:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    cart = carts_db[cart_id]
    existing_item = next((i for i in cart["items"] if i["product_id"] == product_id), None)
    
    if not existing_item:
        raise HTTPException(status_code=404, detail="Item not found in cart")
    
    if item.quantity <= 0:
        cart["items"].remove(existing_item)
    else:
        existing_item["quantity"] = item.quantity
    
    return {"message": "Cart updated"}

@app.delete("/api/cart/{cart_id}/items/{product_id}")
async def remove_from_cart(cart_id: str, product_id: str):
    if cart_id not in carts_db:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    cart = carts_db[cart_id]
    existing_item = next((i for i in cart["items"] if i["product_id"] == product_id), None)
    
    if not existing_item:
        raise HTTPException(status_code=404, detail="Item not found in cart")
    
    cart["items"].remove(existing_item)
    return {"message": "Item removed from cart"}

@app.post("/api/orders")
async def create_order(order_request: CreateOrderRequest):
    if order_request.cart_id not in carts_db:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    cart = carts_db[order_request.cart_id]
    
    if not cart["items"]:
        raise HTTPException(status_code=400, detail="Cart is empty")
    
    order_items = []
    total = 0.0
    
    for item in cart["items"]:
        product = next((p for p in products_db if p["id"] == item["product_id"]), None)
        if product:
            order_items.append({
                "product_id": product["id"],
                "product_name": product["name"],
                "quantity": item["quantity"],
                "price": product["price"]
            })
            total += product["price"] * item["quantity"]
    
    order_id = str(uuid.uuid4())
    order = {
        "id": order_id,
        "items": order_items,
        "total": total,
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "shipping_address": order_request.shipping_address
    }
    
    orders_db[order_id] = order
    carts_db[order_request.cart_id]["items"] = []
    
    return order

@app.get("/api/orders/{order_id}")
async def get_order(order_id: str):
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    return orders_db[order_id]
