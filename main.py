from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Online Shopping REST API")

# -------------------------------
# PRODUCT MODEL
# -------------------------------
class Product(BaseModel):
    product_id: int
    name: str
    price: float = Field(gt=0)
    stock: int = Field(ge=0)


# ORDER MODEL
class Order(BaseModel):
    order_id: int
    product_id: int
    quantity: int


# ADD PRODUCT MODEL
class ProductCreate(BaseModel):
    product_id: int
    name: str
    price: float = Field(gt=0)
    stock: int = Field(ge=0)


# PLACE ORDER MODEL
class OrderCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


# -------------------------------
# DATABASE (TEMPORARY LISTS)
# -------------------------------
products = [
    Product(product_id=501, name="Laptop", price=55000, stock=10),
    Product(product_id=502, name="Mouse", price=800, stock=20),
    Product(product_id=503, name="Keyboard", price=1500, stock=15)
]

orders = []


# -------------------------------
# HOME API
# -------------------------------
@app.get("/")
def home():
    return {"message": "Online Shopping API is working!"}


# -------------------------------
# 1. GET - VIEW PRODUCTS
# -------------------------------
@app.get("/products")
def view_products():
    return products


# -------------------------------
# 2. GET - SEARCH PRODUCTS
# -------------------------------
@app.get("/products/search")
def search_products(name: str):

    result = [
        p for p in products
        if name.lower() in p.name.lower()
    ]

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return result


# -------------------------------
# 3. POST - ADD NEW PRODUCT
# -------------------------------
@app.post("/products")
def add_product(product: ProductCreate):

    for p in products:
        if p.product_id == product.product_id:
            raise HTTPException(
                status_code=400,
                detail="Product already exists"
            )

    products.append(Product(**product.model_dump()))

    return {
        "message": "Product added successfully",
        "product": product
    }


# -------------------------------
# 4. POST - PLACE ORDER
# -------------------------------
@app.post("/orders")
def place_order(order: OrderCreate):

    for p in products:
        if p.product_id == order.product_id:

            if p.stock < order.quantity:
                raise HTTPException(
                    status_code=400,
                    detail="Insufficient stock"
                )

            new_order = Order(
                order_id=len(orders) + 101,
                product_id=order.product_id,
                quantity=order.quantity
            )

            orders.append(new_order)
            p.stock -= order.quantity

            return {
                "message": "Order placed successfully",
                "order": new_order,
                "total_amount": p.price * order.quantity
            }

    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )


# -------------------------------
# 5. GET - VIEW ORDERS
# -------------------------------
@app.get("/orders")
def view_orders():
    return orders


# -------------------------------
# 6. DELETE - CANCEL ORDER
# -------------------------------
@app.delete("/orders/{order_id}")
def cancel_order(order_id: int):

    for order in orders:
        if order.order_id == order_id:

            # Restore product stock
            for p in products:
                if p.product_id == order.product_id:
                    p.stock += order.quantity
                    break

            orders.remove(order)

            return {
                "message": "Order cancelled successfully",
                "cancelled_order": order
            }

    raise HTTPException(
        status_code=404,
        detail="Order not found"
    )

