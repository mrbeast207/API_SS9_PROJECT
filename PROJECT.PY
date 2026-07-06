from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
from datetime import datetime

app = FastAPI()
tasks_db = [
    {
        "id": 1, 
        "title": "Thiet ke database Shop AI", 
        "description": "Xay dung bang va toi uu index", 
        "assignee": "QuyDev", 
        "priority": 1, 
        "status": "todo",
        "created_at": "2026-07-01T09:00:00Z"
    }
]

def tra_ve_json(status_code, message, data, error, path):
    """Hàm này giúp bọc mọi dữ liệu vào 6 trường bắt buộc"""
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "path": path
    }

class TaskCreateSchema(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=1)
    assignee: str = Field(min_length=1)
    priority: int = Field(ge=1, le=5) 

class TaskStatusUpdateSchema(BaseModel):
    status: str = Field(min_length=1)

@app.exception_handler(RequestValidationError)
async def loi_nhap_sai_du_lieu(request: Request, exc: RequestValidationError):
    loi = tra_ve_json(422, "Lỗi: Dữ liệu đầu vào không hợp lệ!", None, "ERR-VAL-422", request.url.path)
    return JSONResponse(status_code=422, content=loi)

# Bắt lỗi nếu code Python bên trong bị lỗi ngầm (ẩn lỗi đi để bảo mật)
@app.exception_handler(Exception)
async def loi_he_thong_noi_bo(request: Request, exc: Exception):
    loi = tra_ve_json(500, "Lỗi hệ thống nội bộ!", None, "ERR-SYS-500", request.url.path)
    return JSONResponse(status_code=500, content=loi)

@app.get("/tasks")
def get_all_tasks(request: Request, status: str = None):
    ket_qua = []
    
    if status == None:
        ket_qua = tasks_db 
    else:
        for task in tasks_db: 
            if task["status"] == status:
                ket_qua.append(task)
                
    hop_com = tra_ve_json(200, "Lấy danh sách thành công!", ket_qua, None, request.url.path)
    return JSONResponse(status_code=200, content=hop_com)

@app.post("/tasks")
def create_task(request: Request, task_in: TaskCreateSchema):
    for task in tasks_db:
        if task["title"] == task_in.title:
            loi = tra_ve_json(400, "Lỗi: Tiêu đề đã tồn tại!", None, "ERR-TASK-01", request.url.path)
            return JSONResponse(status_code=400, content=loi)
 
    new_id = len(tasks_db) + 1
    
    new_task = {
        "id": new_id,
        "title": task_in.title,
        "description": task_in.description,
        "assignee": task_in.assignee,
        "priority": task_in.priority,
        "status": "todo",
        "created_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    }
    
    tasks_db.append(new_task) 
    hop_com = tra_ve_json(201, "Tạo thành công!", new_task, None, request.url.path)
    return JSONResponse(status_code=201, content=hop_com)

@app.put("/tasks/{task_id}")
def update_task_status(request: Request, task_id: int, status_in: TaskStatusUpdateSchema):
    for task in tasks_db:
    
        if task["id"] == task_id:
            
            if task["status"] == "done":
                loi = tra_ve_json(400, "Không thể sửa việc đã hoàn thành!", None, "ERR-TASK-04", request.url.path)
                return JSONResponse(status_code=400, content=loi)
            
            task["status"] = status_in.status
            hop_com = tra_ve_json(200, "Cập nhật thành công!", task, None, request.url.path)
            return JSONResponse(status_code=200, content=hop_com)
            
    loi = tra_ve_json(404, "Không tìm thấy công việc!", None, "ERR-TASK-03", request.url.path)
    return JSONResponse(status_code=404, content=loi)

def tinh_toan_thong_ke():
    tong_so = len(tasks_db)
    so_hoan_thanh = 0
    
    for task in tasks_db:
        if task["status"] == "done":
            so_hoan_thanh = so_hoan_thanh + 1
            
    if tong_so == 0:
        ty_le = 0.0
    else:
        ty_le = (so_hoan_thanh / tong_so) * 100
        
    return (tong_so, so_hoan_thanh, ty_le) 

@app.get("/tasks/analytics/dashboard")
def get_dashboard_analytics(request: Request):
    (tong_so, so_hoan_thanh, ty_le) = tinh_toan_thong_ke() 
    
    du_lieu = {
        "total_tasks": tong_so,
        "completed_tasks": so_hoan_thanh,
        "completion_rate_percentage": ty_le
    }
    
    hop_com = tra_ve_json(200, "Thống kê thành công!", du_lieu, None, request.url.path)
    return JSONResponse(status_code=200, content=hop_com)