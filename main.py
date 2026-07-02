from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime, timezone

app = FastAPI(
    title = "Manager Students"
)
# Tạo cấu trúc dữ liệu cho dữ liệu trả về
class APIResponse(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any]
    error: Optional[Any]
    timestamp: str
    path: str

# Dữ liệu trả về thành công
def success_response(statusCode: int, message: str, data: Any, request: Request):
    return APIResponse(
        statusCode = statusCode,
        message = message,
        data = data,
        error = None,
        timestamp = datetime.now(timezone.utc).isoformat(),
        path = request.url.path
    )
# Dữ liệu trả về thất bại


# Định nghĩa dữ liệu client gửi lên.
class StudentRequestDTO(BaseModel):
    username: str
    email: str
    password: str

# Định nghĩa dữ liệu trả về cho client.
class StudentResponseDTO(BaseModel):
    username: str
    email: str

student_dtb = [
    {"id": 1, "username": "giahien", "email":"giahien@gmail.com", "password": "123"},
    {"id": 2, "username": "giakhanh", "email":"giakhanh@gmail.com", "password": "456"},
    {"id": 3, "username": "tuyetnhung", "email":"tuyetnhung@gmail.com", "password": "789"},
]

# Tạo API thêm sinh viên
@app.post("/students", tags=["Students"], status_code=status.HTTP_201_CREATED)
def create_students(student: StudentRequestDTO, request: Request):
    student_id = len(student_dtb) + 1
    new_student = {
        "id": student_id,
        "username": student.username, 
        "email": student.email, 
        "password": student.password
    }
    student_dtb.append(new_student)
    # return {
    #         "status_code": 201,
    #         "message": "Thêm thông tin thành công",
    #         "data": new_student
    #     }
    return success_response(201, "Thêm thành công", new_student, request)


# Tạo API để lấy sinh viên theo ID
@app.get("/students/{student_id}", tags=["Students"], response_model=APIResponse)
def get_student(student_id: int, request: Request):
    for s in student_dtb:
        if s.get("id") == student_id:
            # return {
            #     "status_code": 200,
            #     "message": "Lấy thông tin thành công",
            #     "data": s
            # }
            # return s 
            student_dto = StudentResponseDTO(**s)
            return success_response(201, "Thêm thành công", student_dto, request)
        
    raise HTTPException (
        status_code= 404,
        detail= "Không tìm thấy id"
    )