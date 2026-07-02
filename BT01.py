from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Sample in-memory order database
orders_db = [
    {"id": 1, "customer_name": "Alice", "total_amount": 120.50},
    {"id": 2, "customer_name": "Bob", "total_amount": 75.00},
    {"id": 3, "customer_name": "Charlie", "total_amount": 200.00},
]

# Data model for public response (ẩn thông tin nhạy cảm)
class OrderPublic(BaseModel):
    id: int
    customer_name: str
    total_amount: float

@app.get("/orders/{order_id}")
def get_order_detail(order_id: int):
    for order in orders_db:
        if order["id"] == order_id:
            # Chỉ trả về các trường công khai
            return OrderPublic(
                id=order["id"],
                customer_name=order["customer_name"],
                total_amount=order["total_amount"]
            )
    # Ném lỗi 404 đúng chuẩn
    raise HTTPException(status_code=404, detail="Order not found")