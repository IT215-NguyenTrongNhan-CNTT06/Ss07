from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI(title="Order Management API")

# Dữ liệu giả lập ban đầu
products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0}
]

orders_db = []
order_counter = 1  # Biến đếm để tạo order_id tự động tăng

# ---------- Định nghĩa Pydantic Models ----------
class OrderCreateRequest(BaseModel):
    product_id: int = Field(..., description="ID của sản phẩm cần đặt")
    quantity: int = Field(..., ge=1, description="Số lượng đặt mua, phải lớn hơn 0")
    
    # Pydantic tự động validate quantity >= 1 nhờ Field(ge=1)
    # Tuy nhiên vẫn cần kiểm tra thủ công để có message lỗi tùy chỉnh

class OrderResponse(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    total_price: float
    status: str

# ---------- API Endpoint ----------
@app.post(
    "/orders",
    status_code=status.HTTP_201_CREATED,
    response_model=OrderResponse,
    responses={
        400: {"description": "Bad Request - Lỗi dữ liệu đầu vào"},
        404: {"description": "Not Found - Sản phẩm không tồn tại"},
        201: {"description": "Created - Tạo đơn hàng thành công"}
    }
)
def create_order(order_data: OrderCreateRequest):
    global order_counter
    
    # Bước 1: Kiểm tra sản phẩm tồn tại
    product = next((p for p in products_db if p["id"] == order_data.product_id), None)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sản phẩm không tồn tại trong hệ thống"
        )
    
    # Bước 2: Kiểm tra số lượng hợp lệ (dự phòng, dù Pydantic đã check)
    if order_data.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng mua phải lớn hơn 0"
        )
    
    # Bước 3: Kiểm tra số lượng vượt quá tồn kho
    if order_data.quantity > product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sản phẩm không đủ số lượng trong kho"
        )
    
    # Bước 4: Cập nhật tồn kho (trừ số lượng)
    product["stock"] -= order_data.quantity
    
    # Bước 5: Tạo đơn hàng mới
    new_order = {
        "id": order_counter,
        "product_id": order_data.product_id,
        "quantity": order_data.quantity,
        "total_price": order_data.quantity * product["price"],
        "status": "PENDING"
    }
    orders_db.append(new_order)
    order_counter += 1
    
    # Bước 6: Trả về response thành công
    return OrderResponse(
        order_id=new_order["id"],
        product_id=new_order["product_id"],
        quantity=new_order["quantity"],
        total_price=new_order["total_price"],
        status=new_order["status"]
    )

# ---------- API hỗ trợ kiểm tra ----------
@app.get("/products", status_code=status.HTTP_200_OK)
def get_products():
    """API xem danh sách sản phẩm và tồn kho (hỗ trợ kiểm tra)"""
    return products_db

@app.get("/orders", status_code=status.HTTP_200_OK)
def get_orders():
    """API xem danh sách đơn hàng (hỗ trợ kiểm tra)"""
    return orders_db

@app.get("/orders/{order_id}", status_code=status.HTTP_200_OK)
def get_order_detail(order_id: int):
    """API xem chi tiết đơn hàng (hỗ trợ kiểm tra)"""
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy đơn hàng"
        )
    return order