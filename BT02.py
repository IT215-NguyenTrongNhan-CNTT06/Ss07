from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from enum import Enum

app = FastAPI()

# Định nghĩa Enum thay vì Magic String
class OrderStatus(str, Enum):
    PENDING = "PENDING"
    SHIPPING = "SHIPPING"
    DELIVERED = "DELIVERED"

orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": OrderStatus.PENDING.value},
    {"id": 2, "customer_name": "Tran Thi B", "status": OrderStatus.SHIPPING.value}
]

class StatusUpdate(BaseModel):
    status: OrderStatus  # Pydantic tự động validate với Enum

@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: StatusUpdate):
    # Kiểm tra và dừng luồng ngay nếu order không tồn tại
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Cập nhật status (Pydantic đã validate)
    order["status"] = data.status.value
    
    return {
        "statusCode": 200, 
        "message": "Cập nhật thành công", 
        "data": order
    }