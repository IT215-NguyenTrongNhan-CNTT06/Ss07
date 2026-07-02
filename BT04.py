from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Any
import logging
import json

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Order Management API")

# ---------- Dữ liệu giả lập ----------
orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"}
]

# ---------- Định nghĩa Response Envelope ----------
class UnifiedResponse(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any] = None
    error: Optional[dict] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    path: str

# ---------- Global Exception Handlers ----------

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Xử lý lỗi validation từ FastAPI"""
    logger.error(f"Validation error: {exc.errors()}")
    
    # Format error detail từ Pydantic
    error_detail = {}
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"])
        error_detail[field] = error["msg"]
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=UnifiedResponse(
            statusCode=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Validation Error",
            error={
                "code": "VALIDATION_ERROR",
                "detail": error_detail
            },
            path=request.url.path
        ).model_dump()
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Xử lý lỗi HTTPException do developer raise"""
    logger.error(f"HTTP Exception: {exc.detail}")
    
    # Xác định error code dựa trên status code
    error_code = "HTTP_ERROR"
    if exc.status_code == 404:
        error_code = "NOT_FOUND"
    elif exc.status_code == 400:
        error_code = "BAD_REQUEST"
    elif exc.status_code == 403:
        error_code = "FORBIDDEN"
    elif exc.status_code == 409:
        error_code = "CONFLICT"
    
    return JSONResponse(
        status_code=exc.status_code,
        content=UnifiedResponse(
            statusCode=exc.status_code,
            message=exc.detail if isinstance(exc.detail, str) else "Error",
            error={
                "code": error_code,
                "detail": exc.detail
            },
            path=request.url.path
        ).model_dump()
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Xử lý tất cả lỗi runtime không mong đợi"""
    logger.error(f"Unhandled Exception: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=UnifiedResponse(
            statusCode=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Internal Server Error",
            error={
                "code": "INTERNAL_SERVER_ERROR",
                "detail": "Đã xảy ra lỗi hệ thống. Vui lòng thử lại sau."
            },
            path=request.url.path
        ).model_dump()
    )

# ---------- Response Helper ----------
def create_success_response(
    status_code: int,
    message: str,
    data: Any,
    path: str
) -> JSONResponse:
    """Tạo response thành công với unified format"""
    response = UnifiedResponse(
        statusCode=status_code,
        message=message,
        data=data,
        path=path
    )
    return JSONResponse(
        status_code=status_code,
        content=response.model_dump()
    )

# ---------- API DELETE /orders/{order_id} ----------
@app.delete("/orders/{order_id}")
async def cancel_order(order_id: int, request: Request):
    """
    API hủy đơn hàng
    
    Chỉ hủy được đơn hàng có status = "PENDING"
    Không hủy được đơn hàng đã "DELIVERED"
    """
    # Bước 1: Tìm đơn hàng theo ID
    order = next((o for o in orders_db if o["id"] == order_id), None)
    
    # Bước 2: Kiểm tra order tồn tại
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy đơn hàng với ID: {order_id}"
        )
    
    # Bước 3: Kiểm tra status hiện tại
    if order["status"] == "DELIVERED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Đơn hàng đã giao không thể hủy"
        )
    
    # Bước 4: Cập nhật status thành CANCELLED
    if order["status"] == "CANCELLED":
        # Nếu đã hủy rồi, vẫn trả về thành công (idempotent)
        message = "Đơn hàng đã được hủy trước đó"
    else:
        order["status"] = "CANCELLED"
        message = "Hủy đơn hàng thành công"
    
    # Bước 5: Trả về response thành công
    return create_success_response(
        status_code=status.HTTP_200_OK,
        message=message,
        data={
            "id": order["id"],
            "code": order["code"],
            "status": order["status"]
        },
        path=request.url.path
    )

# ---------- API hỗ trợ kiểm tra ----------
@app.get("/orders", status_code=status.HTTP_200_OK)
async def get_all_orders(request: Request):
    """API lấy danh sách tất cả đơn hàng"""
    return create_success_response(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách đơn hàng thành công",
        data=orders_db,
        path=request.url.path
    )

@app.get("/orders/{order_id}")
async def get_order_detail(order_id: int, request: Request):
    """API lấy chi tiết một đơn hàng"""
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy đơn hàng với ID: {order_id}"
        )
    
    return create_success_response(
        status_code=status.HTTP_200_OK,
        message="Lấy chi tiết đơn hàng thành công",
        data=order,
        path=request.url.path
    )